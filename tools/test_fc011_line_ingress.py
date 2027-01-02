import unittest
from fc011_line_ingress import admit

class IngressTests(unittest.TestCase):
    def test_authenticated_manifest(self):
        actor = "LINE-2"
        row = dict(id="r1", requester=actor, repository="gattomarcomix/FloppyC",
                   branch="line/2-bytecode", sha="a"*40, service="DEV_TEST",
                   test="smoke", state="PENDING")
        registry = dict(schema_version=1, reserved=[], associations=[dict(actor=actor, repository=row["repository"],
                                         authorized_branches=[row["branch"]])])
        self.assertEqual(admit(row, actor, registry, {"smoke"}), row)
        self.assertEqual(admit(dict(row, run_id=123), actor, registry, {"smoke"}), row)
        for changes in (dict(requester="LINE-1"), dict(branch="main"),
                        dict(sha="a"), dict(service="CERT"), dict(state="PASS"),
                        dict(patch_exec={}), dict(source_policy="historical_commit"),
                        dict(request_id="other"), dict(test="unknown")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                admit(dict(row, **changes), actor, registry, {"smoke"})
        with self.assertRaises(ValueError):
            admit(row, "LINE-1", registry, {"smoke"})
        for invalid in (dict(registry, reserved=[row["branch"]]),
                        dict(registry, associations=registry["associations"] * 2)):
            with self.assertRaises(ValueError):
                admit(row, actor, invalid, {"smoke"})

    def test_cas_idempotence(self):
        from fc011_line_ingress import enqueue
        actor = "LINE-2"
        row = dict(id="r1", requester=actor, repository="gattomarcomix/FloppyC",
                   branch="line/2-bytecode", sha="a"*40, service="DEV_TEST",
                   test="smoke", state="PENDING")
        registry = dict(schema_version=1, reserved=[], associations=[dict(actor=actor, repository=row["repository"],
                                         authorized_branches=[row["branch"]])])
        snapshot = [dict(requests=[]), "v1"]
        writes = []
        def write(data, version):
            self.assertEqual(version, snapshot[1])
            writes.append(version)
            snapshot[:] = [data, "v2"]
        def submit(value):
            return enqueue(value, actor, registry, {"smoke"}, lambda: tuple(snapshot), write)
        self.assertEqual(submit(row), "INSERTED")
        snapshot[0]["requests"][0]["state"] = "PASS"
        self.assertEqual(submit(row), "ALREADY_PRESENT")
        with self.assertRaises(ValueError):
            submit(dict(row, sha="b"*40))
        self.assertEqual(writes, ["v1"])

    def test_public_owner_push_accepts_only_opaque_pointer(self):
        from fc011_line_ingress import owner_push_actor
        rid = "opaque-req-01"
        pointer = {"schema_version": 1, "request_id": rid,
                   "private_ref": "opaque_ref_12345678901234567890"}
        event = {"sender": {"login": "gattomarcomix", "id": 94183109},
                 "repository": {"full_name": "gattomarcomix/FloppyCert",
                                "owner": {"id": 94183109}, "fork": False, "private": False},
                 "ref": "refs/heads/main", "forced": False,
                 "after": "a"*40}
        env = {"GITHUB_ACTOR": "gattomarcomix", "GITHUB_REPOSITORY": "gattomarcomix/FloppyCert",
               "GITHUB_EVENT_NAME": "push", "GITHUB_RUN_ATTEMPT": "1",
               "GITHUB_SHA": "a"*40, "GITHUB_WORKFLOW_SHA": "a"*40}
        self.assertEqual(owner_push_actor(pointer, event, env,
                         ["registry/fc011-line-requests/"+rid+".json"]), "OWNER_DELEGATED")
        for sensitive in ({"branch": "line/2-bytecode"}, {"sha": "a"*40},
                          {"test": "smoke"}, {"patch_base64": "private"}):
            with self.subTest(sensitive=sensitive), self.assertRaises(ValueError):
                owner_push_actor(dict(pointer, **sensitive), event, env,
                                 ["registry/fc011-line-requests/"+rid+".json"])

    def test_synthetic_receipt_requires_exact_terminal_evidence(self):
        from fc011_line_ingress import build_synthetic_receipt
        row = dict(id="r1", requester="LINE-2", repository="gattomarcomix/FloppyC",
                   branch="line/2-bytecode", sha="a"*40, service="DEV_TEST",
                   test="smoke", state="PASS")
        run = dict(request_id="r1", run_id=1234, head_sha="a"*40,
                   status="completed", conclusion="success")
        receipt = build_synthetic_receipt(row, run)
        self.assertEqual(receipt["state"], "PASS")
        self.assertEqual(receipt["sha"], "a"*40)
        for changes in (dict(head_sha="b"*40), dict(request_id="r2"),
                        dict(status="in_progress"), dict(conclusion="failure")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                build_synthetic_receipt(row, dict(run, **changes))

    def test_synthetic_ingress_cas_to_receipt(self):
        from fc011_line_ingress import enqueue, build_synthetic_receipt
        actor = "PLAN-001.A"
        row = dict(id="synthetic-plan001a-01", requester=actor,
                   repository="gattomarcomix/FloppyC", branch="plan/001-a-linear",
                   sha="c"*40, service="DEV_TEST", test="smoke", state="PENDING")
        registry = dict(schema_version=1, reserved=[], associations=[dict(actor=actor, repository=row["repository"],
                                         authorized_branches=[row["branch"]])])
        snapshot = [dict(requests=[]), "cas-0"]
        def cas_write(updated, version):
            self.assertEqual(version, "cas-0")
            snapshot[:] = [updated, "cas-1"]
        self.assertEqual(enqueue(row, actor, registry, {"smoke"},
                                 lambda: tuple(snapshot), cas_write), "INSERTED")
        admitted = snapshot[0]["requests"][0]
        self.assertEqual(admitted["sha"], "c"*40)
        admitted["state"] = "PASS"
        receipt = build_synthetic_receipt(admitted, dict(
            request_id=admitted["id"], run_id=98765, head_sha="c"*40,
            status="completed", conclusion="success"))
        self.assertEqual(receipt["request_id"], row["id"])
        self.assertEqual(receipt["evidence"][0]["head_sha"], row["sha"])
        self.assertEqual(len(snapshot[0]["requests"]), 1)
