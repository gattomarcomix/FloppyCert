import hashlib
import base64
import copy
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, Mock

from fc_r5_leader import HUB, FLEET, TTL, Leader, Hold, initial


class DB:
    def __init__(self):
        self.rev, self.data, self.now = 0, initial(), 100
        self.finished = False
        self.lock = threading.Lock()

    def read(self):
        with self.lock:
            return self.rev, copy.deepcopy(self.data), self.now

    def cas(self, rev, data):
        with self.lock:
            if rev != self.rev:
                raise Hold("stale")
            self.rev += 1
            self.data = copy.deepcopy(data)

    def stopped(self, owner, run):
        return self.finished


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = DB()
        self.a, self.b, self.c, self.d = [
            Leader(self.db, node, f"{i+1}:1") for i, node in enumerate(FLEET)]

    def test_race(self):
        barrier = threading.Barrier(4)
        read = self.db.read
        def snapshot():
            r = read()
            barrier.wait(timeout=5)
            return r
        def compete(candidate):
            try:
                return candidate.tick()
            except Hold:
                return False
        with patch.object(self.db, "read", snapshot), ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(compete, (self.a,self.b,self.c,self.d))), 1)
        self.assertEqual(self.db.rev, 1)

    def test_no_reentry(self):
        self.assertTrue(self.a.tick())
        self.db.now += TTL
        self.assertTrue(self.b.tick())
        self.db.now += TTL
        self.assertFalse(self.a.tick())
        self.assertTrue(self.c.tick())

    def test_fc010_replay_and_fencing(self):
        import fc010_failure_reporting as report
        import re
        self.assertTrue(self.a.tick())
        runs = [dict(id=11, run_attempt=1, status="completed", conclusion="failure",
                     display_title="a"*40)]
        with patch.object(report, "WORKFLOWS", {"R3": ("wf", re.compile("(.+)"))}), \
                patch.object(report, "notified_keys", return_value=set()), \
                patch.object(report, "pages", return_value=runs), \
                patch.object(report, "classify_failure", return_value=("error", {})), \
                patch.object(report, "format_notification", return_value="notice"), \
                patch.object(report, "api") as post, patch("builtins.print"):
            def scan(leader):
                return report.scan_and_report("test", [], target=HUB+"-C", leader=leader)
            self.assertEqual(scan(self.a), 1)
            self.db.now += TTL
            self.assertTrue(self.b.tick())
            runs.append(dict(runs[0], id=12))
            with self.assertRaises(RuntimeError) as err:
                scan(self.a)
            self.assertIsInstance(err.exception.__cause__, Hold)
            self.assertEqual(scan(self.b), 1)
            self.assertEqual(scan(self.b), 0)
            self.assertEqual(post.call_count, 2)

    def test_renew(self):
        self.assertTrue(self.a.tick())
        self.db.now += TTL - 1
        self.assertTrue(self.a.tick())
        self.db.now += 2
        self.assertFalse(self.b.tick())
        self.assertEqual(self.a.epoch, 1)

    def test_api_loss(self):
        self.a.tick()
        with patch.object(self.a, "load", side_effect=OSError):
            with self.assertRaises(OSError):
                self.a.tick()
        self.db.now += TTL
        self.assertTrue(self.b.tick())
        self.assertEqual(self.b.epoch, 2)
        with self.assertRaises(Hold):
            self.a.dispatch("old", self.fail)

    def test_ambiguous(self):
        self.a.tick()
        with self.assertRaises(TimeoutError):
            self.a.dispatch("R3", Mock(side_effect=TimeoutError))
        self.db.now += TTL
        self.assertFalse(self.b.tick())
        self.db.finished = True
        self.assertTrue(self.b.tick())
        with self.assertRaises(Hold):
            self.b.dispatch("R3", self.fail)
        self.b.dispatch("SAN", lambda: True)

    def test_old_attempt(self):
        self.a.tick()
        self.db.finished = True
        newer = Leader(self.db, HUB, "1:2")
        self.assertTrue(newer.tick())
        with self.assertRaises(Hold):
            self.a.dispatch("old", self.fail)

    def test_corrupt(self):
        self.db.data["epoch"] = True
        with self.assertRaises(Hold):
            self.a.tick()

    def test_dispatch_after_failover(self):
        import federated_poller as p
        self.a.tick()
        self.db.now += TTL
        self.assertTrue(self.b.tick())
        calls = []
        def api(method, url, token, body=None):
            if method == "POST":
                calls.append((url, body))
                return {}
            return {"content": base64.b64encode(b'{"requests":[]}').decode()}
        branches = [{"name":"plan/001-c-abi", "commit":{"sha":"a"*40}}]
        with patch.object(p, "pages", return_value=[]), patch.object(p, "api", api), \
                patch.object(p.time, "sleep"), patch("builtins.print"):
            def schedule(leader):
                p.schedule_target(HUB+"-C", "mock", branches, {}, {}, "mock", leader, {})
            schedule(self.b)
            for leader in (self.a, self.b):
                with self.assertRaises(Hold):
                    schedule(leader)
        self.assertEqual(calls, [("/repos/"+HUB+"-C/actions/workflows/"+p.WORKFLOW_R3+"/dispatches",
                                  {"ref":"main","inputs":{"source_sha":"a"*40}})])

    def test_tick_to_post(self):
        import federated_poller as p
        branches = [{"name":"ci/group-a-core-executors","commit":{"sha":"a"*40}}]
        sent = []
        def api(method, url, token, body=None):
            if method == "POST":
                sent.append((url,token,body))
                return {}
            raw = b'{"mode":"active","version":1}' if "control.json" in url else b'{"requests":[]}'
            if "qualified_baselines.json" in url or "blocks.json" in url:
                raw = b'{"plans":{},"blocks":[],"generation":1}'
                return {"content":base64.b64encode(raw).decode(),
                        "sha":hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()}
            return {"content":base64.b64encode(raw).decode()}
        def pages(url,*args):
            return branches if url.endswith("/branches") else []
        env = dict(GITHUB_TOKEN="local", FLOPPYC_REPO_TOKEN="source",
                   FC_R5_CONTROL="1", FLOPPYCERT_DISPATCH_TOKEN="authority",
                   GITHUB_REF="refs/heads/main", GITHUB_RUN_ID="101", GITHUB_RUN_ATTEMPT="1",
                   GITHUB_REPOSITORY=p.DEST, GITHUB_ACTIONS="false",
                   GITHUB_WORKFLOW_REF=p.DEST+"/.github/workflows/floppycert-federated-poller.yml@refs/heads/main")
        with patch.dict(os.environ,env), patch("fc_r5_leader.GitHub",return_value=self.db), \
                patch.object(p,"load_registry",return_value={"plans":{}}), \
                patch.object(p,"load_blocks",side_effect=OSError), patch.object(p,"api",api), \
                patch.object(p,"pages",pages), patch.object(p,"fc010_scan"), \
                patch.object(p.time,"sleep"), patch("builtins.print"):
            p.main()
        self.assertEqual(len(sent),1)
        self.assertEqual(sent[0],("/repos/"+HUB+"-A/actions/workflows/"+p.WORKFLOW_R3+"/dispatches",
                                  "authority",{"ref":"main","inputs":{"source_sha":"a"*40}}))
        self.assertEqual(list(self.db.data["receipts"].values()), ["accepted"])

    def test_missing_authority(self):
        from fc_r5_leader import GitHub
        with self.assertRaises(Hold):
            GitHub("")

    def test_preempt_during_send(self):
        self.a.tick()
        def send():
            self.db.now += TTL
            self.assertFalse(self.b.tick())
        self.a.dispatch("work", send)
        self.assertTrue(self.b.tick())
