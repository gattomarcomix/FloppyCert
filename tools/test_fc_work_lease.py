import unittest
from fc_work_lease import validate_work, work_id, validate_lease
from fc_federated_identity import FLEET


class WorkLeaseTests(unittest.TestCase):
    def setUp(self):
        self.work = dict(schema_version=1, source="gattomarcomix/FloppyC",
                         source_sha="a"*40, gate="R3", config_digest="b"*64)
        self.lease = dict(schema_version=1, work_id=work_id(self.work),
                          worker=FLEET[0], epoch=1, attempt=1,
                          expires_at=100, state="CLAIMED", run_id=None)

    def test_identity(self):
        self.assertEqual(work_id(self.work), work_id(dict(reversed(list(self.work.items())))))
        self.assertEqual(len(work_id(self.work)), 64)
        for key, value in (("source_sha", "c"*40), ("gate", "SAN"),
                           ("gate", "PERF"), ("config_digest", "d"*64)):
            with self.subTest(key=key, value=value):
                self.assertNotEqual(work_id(self.work), work_id(dict(self.work, **{key:value})))
        self.assertIsNot(validate_work(self.work), self.work)

    def test_invalid_work(self):
        for key, values in {
            "schema_version": [True, 1.0, 2, "1"],
            "source": ["other/FloppyC", None, "gattomarcomix/floppyc"],
            "source_sha": ["a"*39, "A"*40, "g"*40, None],
            "gate": ["r3", "OTHER", None],
            "config_digest": ["b"*63, "B"*64, "g"*64, None],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    work_id(dict(self.work, **{key:value}))
        for key in self.work:
            bad = dict(self.work)
            del bad[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                validate_work(bad)
        with self.assertRaises(ValueError):
            validate_work(dict(self.work, extra=True))

    def test_valid_leases(self):
        for worker in FLEET:
            for state, run in (("CLAIMED", None), ("DISPATCH_UNKNOWN", None),
                               ("RUN_BOUND", 42), ("TERMINAL", 42)):
                lease = dict(self.lease, worker=worker, state=state, run_id=run)
                with self.subTest(worker=worker, state=state):
                    self.assertEqual(validate_lease(lease, self.work), lease)
                    self.assertIsNot(validate_lease(lease, self.work), lease)

    def test_invalid_lease(self):
        for key, values in {
            "schema_version": [True, 1.0, 2],
            "work_id": ["0"*64, None],
            "worker": ["unknown", None, "FloppyCert"],
            "epoch": [0, -1, True, 1.0, "1"],
            "attempt": [0, -1, True, 1.0, "1"],
            "expires_at": [0, -1, True, 1.0, "1"],
            "state": ["UNKNOWN", None, []],
            "run_id": [1, True, 0],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    validate_lease(dict(self.lease, **{key:value}), self.work)
        for key in self.lease:
            bad = dict(self.lease)
            del bad[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                validate_lease(bad, self.work)
        with self.assertRaises(ValueError):
            validate_lease(dict(self.lease, extra=True), self.work)

    def test_run_binding(self):
        for state in ("RUN_BOUND", "TERMINAL"):
            for run in (None, True, 0, -1, 1.0, "1"):
                with self.subTest(state=state, run=run), self.assertRaises(ValueError):
                    validate_lease(dict(self.lease, state=state, run_id=run), self.work)
        with self.assertRaises(ValueError):
            validate_lease(dict(self.lease, state="DISPATCH_UNKNOWN", run_id=42), self.work)
        with self.assertRaises(ValueError):
            validate_lease(self.lease, dict(self.work, gate="SAN"))



class TransitionTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp
    def propose(self, lease, target, **overrides):
        from fc_work_lease import transition_lease
        args = dict(worker=lease["worker"], epoch=lease["epoch"],
                    attempt=lease["attempt"], now=99, target=target,
                    run_id=None, evidence_verified=False)
        args.update(overrides)
        return transition_lease(lease, self.work, **args)

    def test_transition_matrix(self):
        from fc_work_lease import STATES
        allowed = {("CLAIMED", "DISPATCH_UNKNOWN"),
                   ("DISPATCH_UNKNOWN", "RUN_BOUND"),
                   ("RUN_BOUND", "TERMINAL")}
        for state in STATES:
            for target in STATES:
                lease = dict(self.lease, state=state,
                             run_id=42 if state in ("RUN_BOUND", "TERMINAL") else None)
                before = dict(lease)
                args = dict(run_id=42 if target in ("RUN_BOUND", "TERMINAL") else None,
                            evidence_verified=True)
                with self.subTest(state=state, target=target):
                    if (state, target) in allowed:
                        result = self.propose(lease, target, **args)
                        self.assertEqual(result, dict(before, state=target, run_id=args["run_id"]))
                        self.assertIsNot(result, lease)
                    else:
                        with self.assertRaises(ValueError):
                            self.propose(lease, target, **args)
                    self.assertEqual(lease, before)

    def test_expiry(self):
        for now in (100, 101):
            with self.subTest(now=now), self.assertRaises(ValueError):
                self.propose(self.lease, "DISPATCH_UNKNOWN", now=now)
        unknown = self.propose(self.lease, "DISPATCH_UNKNOWN")
        bound = self.propose(unknown, "RUN_BOUND", now=101, run_id=42,
                             evidence_verified=True)
        self.assertEqual(self.propose(bound, "TERMINAL", now=102, run_id=42,
                                     evidence_verified=True)["state"], "TERMINAL")

    def test_stale_and_invalid_inputs(self):
        for key, values in {
            "worker": [FLEET[1], None],
            "epoch": [0, 2, True, 1.0],
            "attempt": [0, 2, True, 1.0],
            "now": [0, -1, True, 99.0, None],
            "target": [None, [], "OTHER"],
            "run_id": [42, True],
        }.items():
            for value in values:
                args = dict(target="DISPATCH_UNKNOWN")
                args[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.propose(self.lease, **args)

    def test_evidence(self):
        unknown = self.propose(self.lease, "DISPATCH_UNKNOWN")
        bound = self.propose(unknown, "RUN_BOUND", run_id=42, evidence_verified=True)
        for lease, target in ((unknown, "RUN_BOUND"), (bound, "TERMINAL")):
            for evidence in (False, None, 1, "true"):
                with self.subTest(target=target, evidence=evidence), self.assertRaises(ValueError):
                    self.propose(lease, target, run_id=42, evidence_verified=evidence)
            for run in (None, True, 0, -1, 42.0, "42"):
                with self.subTest(target=target, run=run), self.assertRaises(ValueError):
                    self.propose(lease, target, run_id=run, evidence_verified=True)
        with self.assertRaises(ValueError):
            self.propose(bound, "TERMINAL", run_id=43, evidence_verified=True)



class AcquisitionTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_initial(self):
        from fc_work_lease import initial_lease
        self.assertEqual(initial_lease(self.work, FLEET[0], now=90, ttl=10), self.lease)
        for now, ttl in ((0, 10), (True, 10), (90, 0), (90, -1), (90, True), (90, 1.0)):
            with self.subTest(now=now, ttl=ttl), self.assertRaises(ValueError):
                initial_lease(self.work, FLEET[0], now=now, ttl=ttl)

    def test_acquisition_outcomes(self):
        from unittest.mock import patch, Mock
        from fc_work_lease import acquire_initial_lease
        from fc_blob_identity import git_blob_sha
        import json
        old, new, other = "a"*40, "b"*40, "c"*40
        raw = (json.dumps(self.lease, sort_keys=True, separators=(",", ":"))+"\n").encode("ascii")
        blob = git_blob_sha(raw)
        cases = [
            (("COMMITTED", new), (new, blob), "ACQUIRED"),
            (("COMMITTED", new), (other, blob), "HOLD_ACQUISITION_POSTFLIGHT"),
            (("COMMITTED", new), (new, other), "HOLD_ACQUISITION_POSTFLIGHT"),
            (("COMMITTED", old), None, "HOLD_COMMIT_IDENTITY"),
            (("COMMITTED", None), None, "HOLD_COMMIT_IDENTITY"),
            (("CONTENT_CONVERGED", None), None, "CONTENT_CONVERGED"),
            (("CONFLICT", None), None, "CONFLICT"),
            (("HOLD_PRECONDITION", None), None, "HOLD_PRECONDITION"),
            (("HOLD_POSTFLIGHT_UNVERIFIED", new), None, "HOLD_POSTFLIGHT_UNVERIFIED"),
        ]
        for outcome, observation, expected in cases:
            with self.subTest(expected=expected), patch("fc_remote_cas.remote_file_transaction", return_value=outcome) as cas, patch("fc_remote_cas.observe_remote_file", return_value=observation) as observe:
                read, execute = Mock(), Mock()
                result = acquire_initial_lease(self.work, worker=FLEET[0], now=90, ttl=10,
                                               expected_head=old, read=read, execute=execute,
                                               authority_verified=True)
                self.assertEqual(result, (expected, new if expected=="ACQUIRED" else None))
                cas.assert_called_once_with(FLEET[0], "main", "registry/work_leases/"+work_id(self.work)+".json",
                                            old, None, raw, "Acquire work lease "+work_id(self.work), read, execute)
                self.assertEqual(observe.call_count, int(observation is not None))

    def test_authority_and_transport(self):
        from unittest.mock import patch, Mock
        from fc_work_lease import acquire_initial_lease
        args = dict(worker=FLEET[0], now=90, ttl=10, expected_head="a"*40,
                    read=Mock(), execute=Mock())
        with patch("fc_remote_cas.remote_file_transaction") as cas:
            for authority in (False, None, 1, "true"):
                self.assertEqual(acquire_initial_lease(self.work, **args, authority_verified=authority),
                                 ("HOLD_AUTHORITY", None))
            cas.assert_not_called()
        with patch("fc_remote_cas.remote_file_transaction", side_effect=OSError):
            self.assertEqual(acquire_initial_lease(self.work, **args, authority_verified=True),
                             ("HOLD_ACQUISITION_UNVERIFIED", None))



class LeaseRepository:
    """Pinned immutable snapshots; only the transport is simulated."""
    def __init__(self):
        self.head = "1"*40
        self.snapshots = {self.head: None}
        self.calls = 0
        self.writes = 0
        self.before_commit = None
        self.lose_response = False

    def read(self, repo, suffix):
        from fc_blob_identity import git_blob_sha
        if repo != FLEET[0]:
            raise AssertionError(repo)
        if suffix == "/git/ref/heads/main":
            return dict(ref="refs/heads/main", object=dict(type="commit", sha=self.head))
        if suffix.startswith("/git/commits/"):
            head = suffix.rsplit("/", 1)[1]
            if head not in self.snapshots:
                raise AssertionError(head)
            return dict(sha=head, tree=dict(sha=head))
        if suffix.startswith("/git/trees/"):
            oid = suffix.rsplit("/", 1)[1]
            entries = []
            for head, item in self.snapshots.items():
                if oid == head:
                    if item is not None:
                        entries = [dict(path="registry", type="tree", mode="040000", sha="a"+head[1:])]
                    break
                if item is not None and oid == "a"+head[1:]:
                    entries = [dict(path="work_leases", type="tree", mode="040000", sha="b"+head[1:])]
                    break
                if item is not None and oid == "b"+head[1:]:
                    entries = [dict(path=item[0].rsplit("/",1)[1], type="blob",
                                    mode="100644", sha=git_blob_sha(item[1]))]
                    break
            else:
                raise AssertionError(oid)
            return dict(sha=oid, truncated=False, tree=entries)
        raise AssertionError(suffix)

    def execute(self, query, variables):
        import base64
        self.calls += 1
        hook, self.before_commit = self.before_commit, None
        if hook is not None:
            hook()
        request = variables["input"]
        if request["expectedHeadOid"] != self.head:
            return dict(errors=[dict(type="STALE_DATA", path=["createCommitOnBranch"])])
        if request["branch"] != dict(repositoryNameWithOwner=FLEET[0], branchName="main"):
            raise AssertionError(request["branch"])
        entry, = request["fileChanges"]["additions"]
        self.writes += 1
        self.head = format(self.writes+1, "040x")
        self.snapshots[self.head] = (entry["path"], base64.b64decode(entry["contents"]))
        if self.lose_response:
            raise OSError("lost response")
        return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid=self.head))))


class AcquisitionIntegrationTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def acquire(self, repo, worker, head="1"*40):
        from fc_work_lease import acquire_initial_lease
        return acquire_initial_lease(self.work, worker=worker, now=90, ttl=10,
                                     expected_head=head, read=repo.read, execute=repo.execute,
                                     authority_verified=True)

    def test_interleaved_contenders(self):
        import json
        for first, second in ((FLEET[1], FLEET[2]), (FLEET[2], FLEET[1])):
            repo = LeaseRepository()
            winner = []
            repo.before_commit = lambda: winner.append(self.acquire(repo, second))
            self.assertEqual(self.acquire(repo, first), ("CONFLICT", None))
            self.assertEqual(winner, [("ACQUIRED", repo.head)])
            self.assertEqual((repo.calls, repo.writes), (2, 1))
            self.assertEqual(json.loads(repo.snapshots[repo.head][1])["worker"], second)
            self.assertEqual(self.acquire(repo, first, repo.head), ("HOLD_PRECONDITION", None))
            self.assertEqual((repo.calls, repo.writes), (2, 1))

    def test_lost_response(self):
        repo = LeaseRepository()
        repo.lose_response = True
        self.assertEqual(self.acquire(repo, FLEET[1]), ("CONTENT_CONVERGED", None))
        self.assertEqual(self.acquire(repo, FLEET[2], repo.head), ("HOLD_PRECONDITION", None))
        self.assertEqual((repo.calls, repo.writes), (1, 1))



class PersistenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def prepare(self):
        from fc_work_lease import acquire_initial_lease
        repo = LeaseRepository()
        result = acquire_initial_lease(self.work, worker=FLEET[0], now=90, ttl=10,
                                       expected_head=repo.head, read=repo.read,
                                       execute=repo.execute, authority_verified=True)
        self.assertEqual(result, ("ACQUIRED", repo.head))
        return repo

    def persist(self, repo, lease, target, **overrides):
        from fc_work_lease import persist_lease_transition
        from fc_blob_identity import git_blob_sha
        def read_blob(repository, oid):
            for item in repo.snapshots.values():
                if item is not None and git_blob_sha(item[1]) == oid:
                    return item[1]
            raise ValueError("missing blob")
        args = dict(worker=lease["worker"], epoch=lease["epoch"],
                    attempt=lease["attempt"], now=99, target=target,
                    expected_head=repo.head, read=repo.read, read_blob=read_blob,
                    execute=repo.execute, authority_verified=True)
        args.update(overrides)
        return persist_lease_transition(self.work, lease, **args)

    def test_full_lifecycle(self):
        import json
        repo = self.prepare()
        lease = self.lease
        for target, run in (("DISPATCH_UNKNOWN", None), ("RUN_BOUND", 42),
                            ("TERMINAL", 42)):
            self.assertEqual(self.persist(repo, lease, target, run_id=run,
                                          evidence_verified=True), ("TRANSITIONED", repo.head))
            lease = dict(lease, state=target, run_id=run)
            self.assertEqual(json.loads(repo.snapshots[repo.head][1]), lease)
        self.assertEqual((repo.calls, repo.writes), (4, 4))

    def test_lost_dispatch_transition_response(self):
        import json
        repo = self.prepare()
        repo.lose_response = True
        self.assertEqual(self.persist(repo, self.lease, "DISPATCH_UNKNOWN"),
                         ("CONTENT_CONVERGED", None))
        self.assertEqual(json.loads(repo.snapshots[repo.head][1])["state"], "DISPATCH_UNKNOWN")
        self.assertEqual(self.persist(repo, self.lease, "DISPATCH_UNKNOWN"),
                         ("HOLD_LEASE_PREIMAGE", None))
        self.assertEqual((repo.calls, repo.writes), (2, 2))

    def test_interleaved_transition(self):
        repo = self.prepare()
        winner = []
        repo.before_commit = lambda: winner.append(self.persist(repo, self.lease, "DISPATCH_UNKNOWN"))
        self.assertEqual(self.persist(repo, self.lease, "DISPATCH_UNKNOWN"), ("CONFLICT", None))
        self.assertEqual(winner, [("TRANSITIONED", repo.head)])
        self.assertEqual((repo.calls, repo.writes), (3, 2))

    def test_rejected_preimages(self):
        repo = self.prepare()
        for overrides, expected in (
            (dict(authority_verified=False), "HOLD_AUTHORITY"),
            (dict(epoch=2), "HOLD_TRANSITION_UNVERIFIED"),
            (dict(worker=FLEET[1]), "HOLD_TRANSITION_UNVERIFIED"),
            (dict(expected_head="1"*40), "HOLD_LEASE_PRECONDITION"),
            (dict(read_blob=lambda *args: b"tampered"), "HOLD_LEASE_PREIMAGE"),
        ):
            with self.subTest(expected=expected):
                self.assertEqual(self.persist(repo, self.lease, "DISPATCH_UNKNOWN", **overrides),
                                 (expected, None))
        self.assertEqual((repo.calls, repo.writes), (1, 1))



class RenewalTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def renew(self, lease, **overrides):
        from fc_work_lease import renew_claim
        args = dict(worker=lease["worker"], epoch=lease["epoch"],
                    attempt=lease["attempt"], now=99, ttl=20)
        args.update(overrides)
        return renew_claim(lease, self.work, **args)

    def reclaim(self, lease, **overrides):
        from fc_work_lease import reclaim_expired_claim
        args = dict(worker=FLEET[1], now=100, ttl=20)
        args.update(overrides)
        return reclaim_expired_claim(lease, self.work, **args)

    def test_renewal(self):
        before = dict(self.lease)
        renewed = self.renew(self.lease)
        self.assertEqual(renewed, dict(before, expires_at=119))
        self.assertEqual(self.lease, before)
        for args in (dict(now=100), dict(now=101), dict(ttl=1),
                     dict(epoch=2), dict(epoch=True), dict(attempt=2),
                     dict(attempt=True), dict(worker=FLEET[1])):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.renew(self.lease, **args)

    def test_reclaim_and_fence(self):
        from fc_work_lease import transition_lease
        before = dict(self.lease)
        for worker in FLEET:
            with self.subTest(worker=worker):
                reclaimed = self.reclaim(self.lease, worker=worker)
                self.assertEqual(reclaimed, dict(before, worker=worker,
                                                 epoch=2, expires_at=120))
                self.assertEqual(self.lease, before)
                with self.assertRaises(ValueError):
                    transition_lease(reclaimed, self.work, worker=before["worker"],
                                     epoch=1, attempt=1, now=101,
                                     target="DISPATCH_UNKNOWN")
                self.assertEqual(transition_lease(reclaimed, self.work, worker=worker,
                                 epoch=2, attempt=1, now=101,
                                 target="DISPATCH_UNKNOWN")["state"], "DISPATCH_UNKNOWN")
                again = self.reclaim(reclaimed, worker=worker, now=120)
                self.assertEqual(again["epoch"], 3)
                self.assertEqual(again["attempt"], 1)
        with self.assertRaises(ValueError):
            self.reclaim(self.lease, now=99)

    def test_no_recovery_after_dispatch(self):
        for state, run in (("DISPATCH_UNKNOWN", None), ("RUN_BOUND", 42),
                           ("TERMINAL", 42)):
            lease = dict(self.lease, state=state, run_id=run)
            for now in (99, 100, 101):
                with self.subTest(state=state, now=now):
                    with self.assertRaises(ValueError):
                        self.renew(lease, now=now)
                    with self.assertRaises(ValueError):
                        self.reclaim(lease, now=now)

    def test_invalid_time_and_worker(self):
        for key in ("now", "ttl"):
            for value in (0, -1, True, 1.0, "100", None):
                with self.subTest(key=key, value=value):
                    with self.assertRaises(ValueError):
                        self.renew(self.lease, **{key:value})
                    with self.assertRaises(ValueError):
                        self.reclaim(self.lease, **{key:value})
        for worker in (None, "FloppyCert", FLEET[0].lower()):
            with self.subTest(worker=worker), self.assertRaises(ValueError):
                self.reclaim(self.lease, worker=worker)



class LifecyclePersistenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp
    prepare = PersistenceTests.prepare
    persist = PersistenceTests.persist

    def lifecycle(self, repo, operation, **overrides):
        from fc_work_lease import persist_claim_lifecycle
        from fc_blob_identity import git_blob_sha
        def read_blob(repository, oid):
            for item in repo.snapshots.values():
                if item is not None and git_blob_sha(item[1]) == oid:
                    return item[1]
            raise ValueError("missing blob")
        args = dict(operation=operation, worker=FLEET[0] if operation=="RENEW" else FLEET[1],
                    now=99 if operation=="RENEW" else 100, ttl=20,
                    expected_head=repo.head, read=repo.read, read_blob=read_blob,
                    execute=repo.execute, authority_verified=True)
        if operation == "RENEW":
            args.update(epoch=1, attempt=1)
        args.update(overrides)
        return persist_claim_lifecycle(self.work, self.lease, **args)

    def test_interleaved_lifecycle(self):
        import json
        for first, second in (("RENEW","RENEW"), ("RECLAIM","RECLAIM"),
                              ("RENEW","RECLAIM"), ("RECLAIM","RENEW")):
            with self.subTest(first=first, second=second):
                repo = self.prepare()
                winner = []
                repo.before_commit = lambda: winner.append(self.lifecycle(repo, second))
                self.assertEqual(self.lifecycle(repo, first), ("CONFLICT", None))
                expected = "RENEWED" if second=="RENEW" else "RECLAIMED"
                self.assertEqual(winner, [(expected, repo.head)])
                lease = json.loads(repo.snapshots[repo.head][1])
                self.assertEqual(lease, dict(self.lease, epoch=1 if second=="RENEW" else 2,
                    worker=FLEET[0] if second=="RENEW" else FLEET[1],
                    expires_at=119 if second=="RENEW" else 120))
                self.assertEqual((repo.calls, repo.writes), (3, 2))

    def test_reclaim_vs_dispatch(self):
        for dispatch_wins in (True, False):
            with self.subTest(dispatch_wins=dispatch_wins):
                repo = self.prepare()
                winner = []
                dispatch = lambda: self.persist(repo, self.lease, "DISPATCH_UNKNOWN")
                reclaim = lambda: self.lifecycle(repo, "RECLAIM")
                first, second = (reclaim, dispatch) if dispatch_wins else (dispatch, reclaim)
                repo.before_commit = lambda: winner.append(second())
                self.assertEqual(first(), ("CONFLICT", None))
                self.assertEqual(winner, [("TRANSITIONED" if dispatch_wins else "RECLAIMED", repo.head)])
                self.assertEqual((repo.calls, repo.writes), (3, 2))

    def test_lost_lifecycle_response(self):
        for operation in ("RENEW", "RECLAIM"):
            with self.subTest(operation=operation):
                repo = self.prepare()
                repo.lose_response = True
                self.assertEqual(self.lifecycle(repo, operation), ("CONTENT_CONVERGED", None))
                self.assertEqual(self.lifecycle(repo, operation), ("HOLD_LEASE_PREIMAGE", None))
                self.assertEqual((repo.calls, repo.writes), (2, 2))



class DispatchEvidenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def evidence(self, **overrides):
        result = dict(schema_version=1, work_id=self.lease["work_id"],
                      worker=self.lease["worker"], epoch=1, attempt=1,
                      run_id=42, status="queued")
        result.update(overrides)
        return result

    def reconcile(self, lease, evidence, authenticated=True):
        from fc_work_lease import reconcile_dispatch_evidence
        return reconcile_dispatch_evidence(self.work, lease, evidence, now=200,
                                           evidence_authenticated=authenticated)

    def test_bind_and_complete_after_expiry(self):
        unknown = dict(self.lease, state="DISPATCH_UNKNOWN")
        for status in ("queued", "in_progress", "completed", "requested", "waiting", "pending"):
            with self.subTest(status=status):
                bound = self.reconcile(unknown, self.evidence(status=status))
                self.assertEqual(bound, dict(unknown, state="RUN_BOUND", run_id=42))
                terminal = self.reconcile(bound, self.evidence(status="completed"))
                self.assertEqual(terminal, dict(bound, state="TERMINAL"))
                self.assertEqual(unknown, dict(self.lease, state="DISPATCH_UNKNOWN"))

    def test_invalid_evidence(self):
        unknown = dict(self.lease, state="DISPATCH_UNKNOWN")
        for changes in (dict(schema_version=True), dict(schema_version=2),
                        dict(work_id="0"*64), dict(worker=FLEET[1]),
                        dict(epoch=2), dict(epoch=True), dict(attempt=2),
                        dict(attempt=True), dict(run_id=0), dict(run_id=True),
                        dict(run_id="42"), dict(status="success"),
                        dict(status=None), dict(extra=True)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.reconcile(unknown, self.evidence(**changes))
        for key in self.evidence():
            evidence = self.evidence()
            del evidence[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                self.reconcile(unknown, evidence)
        for authenticated in (False, None, 1, "true"):
            with self.subTest(authenticated=authenticated), self.assertRaises(ValueError):
                self.reconcile(unknown, self.evidence(), authenticated)
        with self.assertRaises(ValueError):
            self.reconcile(unknown, None)

    def test_no_invalid_completion_or_rebinding(self):
        bound = dict(self.lease, state="RUN_BOUND", run_id=42)
        for evidence in (self.evidence(status="completed", run_id=43),
                         self.evidence(status="in_progress"), self.evidence()):
            with self.subTest(evidence=evidence), self.assertRaises(ValueError):
                self.reconcile(bound, evidence)
        for lease in (self.lease, dict(bound, state="TERMINAL")):
            with self.subTest(state=lease["state"]), self.assertRaises(ValueError):
                self.reconcile(lease, self.evidence(status="completed"))



class DispatchAdapterTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def row(self, **changes):
        from fc_dispatch_evidence import correlation_title
        row = dict(id=42, repository=dict(full_name=FLEET[0]),
                   display_title=correlation_title(self.work, self.lease),
                   event="workflow_dispatch", head_branch="main",
                   run_attempt=1, status="queued")
        row.update(changes)
        return row

    def scan(self, pages, lease=None, authority=True):
        from fc_dispatch_evidence import correlate_runs
        visited = []
        def read(worker, workflow, cursor):
            self.assertEqual(worker, FLEET[0])
            self.assertEqual(workflow, "floppyc-private-pilot.yml")
            visited.append(cursor)
            return pages[cursor]
        result = correlate_runs(self.work, lease or dict(self.lease, state="DISPATCH_UNKNOWN"),
                                read_page=read, authority_verified=authority)
        return result, visited

    def test_complete_scan(self):
        result, visited = self.scan({
            None: ([self.row(id=41, display_title="other")], "p2"),
            "p2": ([self.row()], "p3"), "p3": ([], None)})
        self.assertEqual(visited, [None, "p2", "p3"])
        self.assertEqual(result, dict(schema_version=1, work_id=self.lease["work_id"],
                         worker=FLEET[0], epoch=1, attempt=1, run_id=42, status="queued"))
        self.assertEqual(self.scan({None: ([], None)})[0], None)

    def test_ambiguity_and_pagination(self):
        for pages in (
            {None: ([self.row()], "p2"), "p2": ([self.row(id=43)], None)},
            {None: ([self.row()], "p2"), "p2": ([self.row()], None)},
            {None: ([], "p2"), "p2": ([], "p2")},
            {None: ([], "")}, {None: ([], 2)}, {None: ({}, None)},
            {None: ([None], None)},
        ):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                self.scan(pages)

    def test_invalid_identity(self):
        for changes in (dict(id=True), dict(id=0), dict(repository=None),
                        dict(repository=dict(full_name=FLEET[1])),
                        dict(display_title=None), dict(event="push"),
                        dict(head_branch="other"), dict(run_attempt=True),
                        dict(run_attempt=2), dict(status="success")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.scan({None: ([self.row(**changes)], None)})
        with self.assertRaises(ValueError):
            self.scan({None: ([self.row()], None)}, authority=False)
        with self.assertRaises(ValueError):
            self.scan({None: ([self.row()], None)}, lease=self.lease)
        with self.assertRaises(ValueError):
            self.scan({None: ([self.row()], None)},
                      lease=dict(self.lease, state="RUN_BOUND", run_id=43))



class DispatchTransportTests(unittest.TestCase):
    def reader(self, replies):
        import io
        import json
        from email.message import Message
        from unittest.mock import patch
        from fc_dispatch_transport import workflow_page_reader
        requests = []
        class Response(io.BytesIO):
            status = 200
            def geturl(self):
                return self.url
        class Opener:
            def open(self, request, timeout):
                requests.append(request)
                if timeout != 30:
                    raise AssertionError(timeout)
                reply = replies.pop(0)
                if isinstance(reply, Exception):
                    raise reply
                body, link, redirect = reply
                response = Response(json.dumps(body).encode("utf-8"))
                response.url = redirect or request.full_url
                response.headers = Message()
                if link:
                    response.headers["Link"] = link
                return response
        with patch("urllib.request.build_opener", return_value=Opener()) as factory:
            read = workflow_page_reader("test-token")
            handler = factory.call_args.args[0]
            self.assertIsNone(handler.redirect_request(None, None, 302, "", {}, "https://example.org"))
        return read, requests

    def test_pagination_and_authentication(self):
        rows = [{} for _ in range(100)]
        read, requests = self.reader([
            (dict(total_count=101, workflow_runs=rows), '<https://example.org/>; rel="next"', None),
            (dict(total_count=101, workflow_runs=[{}]), None, None)])
        workflow = "floppyc-private-pilot.yml"
        self.assertEqual(read(FLEET[0], workflow, None), (rows, "2"))
        self.assertEqual(read(FLEET[0], workflow, "2"), ([{}], None))
        for page, request in enumerate(requests, 1):
            self.assertEqual(request.full_url, "https://api.github.com/repos/"+FLEET[0]+
                             "/actions/workflows/"+workflow+"/runs?per_page=100&page="+str(page))
            self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
            self.assertEqual(request.get_method(), "GET")

    def test_incomplete_or_invalid_pages(self):
        for body, link in ((dict(total_count=1, workflow_runs=[]), None),
                           (dict(total_count=True, workflow_runs=[]), None),
                           (dict(total_count=0, workflow_runs=[]), '<x>; rel="next"'),
                           (dict(total_count=101, workflow_runs=[{}]*100), None),
                           ([], None)):
            read, _ = self.reader([(body, link, None)])
            with self.subTest(body=body), self.assertRaises(ValueError):
                read(FLEET[0], "floppyc-private-pilot.yml", None)

    def test_drift(self):
        read, _ = self.reader([
            (dict(total_count=101, workflow_runs=[{}]*100), '<x>; rel="next"', None),
            (dict(total_count=102, workflow_runs=[{}, {}]), None, None)])
        read(FLEET[0], "floppyc-private-pilot.yml", None)
        with self.assertRaises(ValueError):
            read(FLEET[0], "floppyc-private-pilot.yml", "2")

    def test_transport_failure_and_target(self):
        from urllib.error import HTTPError
        from fc_dispatch_transport import workflow_page_reader
        for reply in (TimeoutError(), HTTPError("https://api.github.com", 403, "", {}, None),
                      (dict(total_count=0, workflow_runs=[]), None, "https://example.org")):
            read, _ = self.reader([reply])
            with self.assertRaises(RuntimeError):
                read(FLEET[0], "floppyc-private-pilot.yml", None)
        read, requests = self.reader([])
        for worker, workflow, cursor in (("other/repo", "floppyc-private-pilot.yml", None),
                                         (FLEET[0], "other.yml", None),
                                         (FLEET[0], "floppyc-private-pilot.yml", "02")):
            with self.assertRaises(ValueError):
                read(worker, workflow, cursor)
        self.assertEqual(requests, [])
        for token in ("", None, "a b", "a\n"):
            with self.assertRaises(ValueError):
                workflow_page_reader(token)



class StableDispatchScanTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp
    row = DispatchAdapterTests.row

    def scan(self, first, second, authority=True):
        from fc_dispatch_evidence import correlate_stable_runs
        scans = iter((first, second))
        pages = None
        def read(worker, workflow, cursor):
            nonlocal pages
            self.assertEqual(worker, FLEET[0])
            self.assertEqual(workflow, "floppyc-private-pilot.yml")
            if cursor is None:
                pages = next(scans)
            return pages[cursor]
        return correlate_stable_runs(self.work, dict(self.lease, state="DISPATCH_UNKNOWN"),
                                     read_page=read, authority_verified=authority)

    def pages(self, rows):
        return {None: (rows[:1], "2"), "2": (rows[1:], None)}

    def test_stable_and_status_progress(self):
        other = self.row(id=41, display_title="other")
        first = self.pages([other, self.row()])
        second = self.pages([other, self.row(status="completed")])
        result = self.scan(first, second)
        self.assertEqual(result["run_id"], 42)
        self.assertEqual(result["status"], "completed")
        empty = self.pages([other])
        self.assertIsNone(self.scan(empty, empty))

    def test_same_count_identity_drift(self):
        other = self.row(id=41, display_title="other")
        match = self.row()
        first = self.pages([other, match])
        for rows in ([self.row(id=40, display_title="other"), match],
                     [match, other],
                     [dict(other, display_title="changed"), match],
                     [dict(other, event="push"), match],
                     [dict(other, head_branch="other"), match],
                     [dict(other, run_attempt=2), match],
                     [other, self.row(id=43)],
                     [other, dict(match, display_title="lost")]):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "DISPATCH_SCAN_UNSTABLE"):
                self.scan(first, self.pages(rows))

    def test_status_regression_and_second_scan_failure(self):
        first = self.pages([self.row(status="completed")])
        with self.assertRaisesRegex(ValueError, "DISPATCH_SCAN_STATUS_REGRESSION"):
            self.scan(first, self.pages([self.row(status="in_progress")]))
        with self.assertRaises(ValueError):
            self.scan(first, {None: ([], "2"), "2": ([], "2")})
        with self.assertRaises(ValueError):
            self.scan(first, first, authority=False)



class ReconciliationPersistenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp
    prepare = PersistenceTests.prepare
    persist = PersistenceTests.persist
    row = DispatchAdapterTests.row

    def unknown(self):
        repo = self.prepare()
        self.assertEqual(self.persist(repo, self.lease, "DISPATCH_UNKNOWN"),
                         ("TRANSITIONED", repo.head))
        return repo, dict(self.lease, state="DISPATCH_UNKNOWN")

    def reconcile(self, repo, lease, rows, **overrides):
        from fc_work_lease import persist_dispatch_reconciliation
        from fc_blob_identity import git_blob_sha
        def read_blob(repository, oid):
            self.assertEqual(repository, FLEET[0])
            for item in repo.snapshots.values():
                if item is not None and git_blob_sha(item[1]) == oid:
                    return item[1]
            raise ValueError("missing blob")
        def read_page(worker, workflow, cursor):
            self.assertEqual(worker, FLEET[0])
            self.assertEqual(workflow, "floppyc-private-pilot.yml")
            self.assertIsNone(cursor)
            return rows, None
        args = dict(now=200, expected_head=repo.head, read=repo.read,
                    read_blob=read_blob, execute=repo.execute, read_page=read_page,
                    authority_verified=True)
        args.update(overrides)
        return persist_dispatch_reconciliation(self.work, lease, **args)

    def test_bind_pending_complete(self):
        import json
        repo, lease = self.unknown()
        self.assertEqual(self.reconcile(repo, lease, [self.row()]), ("RECONCILED", repo.head))
        bound = dict(lease, state="RUN_BOUND", run_id=42)
        self.assertEqual(json.loads(repo.snapshots[repo.head][1]), bound)
        self.assertEqual(self.reconcile(repo, bound, [self.row()]), ("HOLD_RUN_PENDING", None))
        self.assertEqual(self.reconcile(repo, bound, [self.row(status="completed")]),
                         ("RECONCILED", repo.head))
        self.assertEqual(json.loads(repo.snapshots[repo.head][1]), dict(bound, state="TERMINAL"))
        self.assertEqual((repo.calls, repo.writes), (4, 4))

    def test_concurrent_reconcilers(self):
        repo, lease = self.unknown()
        winner = []
        repo.before_commit = lambda: winner.append(self.reconcile(repo, lease, [self.row()]))
        self.assertEqual(self.reconcile(repo, lease, [self.row()]), ("CONFLICT", None))
        self.assertEqual(winner, [("RECONCILED", repo.head)])
        self.assertEqual((repo.calls, repo.writes), (4, 3))

    def test_lost_response(self):
        repo, lease = self.unknown()
        repo.lose_response = True
        self.assertEqual(self.reconcile(repo, lease, [self.row()]), ("CONTENT_CONVERGED", None))
        self.assertEqual(self.reconcile(repo, lease, [self.row()]), ("HOLD_LEASE_PREIMAGE", None))
        self.assertEqual((repo.calls, repo.writes), (3, 3))

    def test_fail_closed(self):
        repo, lease = self.unknown()
        for rows, overrides, expected in (
            ([], {}, "HOLD_DISPATCH_EVIDENCE_ABSENT"),
            ([self.row(), self.row(id=43)], {}, "HOLD_RECONCILIATION_UNVERIFIED"),
            ([self.row()], dict(authority_verified=False), "HOLD_AUTHORITY"),
            ([self.row()], dict(expected_head="1"*40), "HOLD_LEASE_PRECONDITION"),
            ([self.row()], dict(read_blob=lambda *args: b"bad"), "HOLD_LEASE_PREIMAGE"),
        ):
            with self.subTest(expected=expected):
                self.assertEqual(self.reconcile(repo, lease, rows, **overrides), (expected, None))
        self.assertEqual((repo.calls, repo.writes), (2, 2))



class DispatchIdentityTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def arguments(self, gate="R3"):
        from fc_work_lease import work_id
        from fc_dispatch_evidence import correlation_title
        work = dict(self.work, gate=gate)
        lease = dict(self.lease, work_id=work_id(work), state="DISPATCH_UNKNOWN")
        return dict(source_sha=work["source_sha"], gate=gate,
                    config_digest=work["config_digest"],
                    authorized_config_digest=work["config_digest"],
                    worker=lease["worker"], lease=lease,
                    correlation=correlation_title(work, lease),
                    authority_verified=True)

    def test_all_gates(self):
        from fc_dispatch_identity import validate_dispatch_identity
        for gate in ("R3", "SAN", "PERF"):
            with self.subTest(gate=gate):
                args = self.arguments(gate)
                work, lease = validate_dispatch_identity(**args)
                self.assertEqual(work, dict(self.work, gate=gate))
                self.assertEqual(lease, args["lease"])

    def test_input_substitution(self):
        from fc_dispatch_identity import validate_dispatch_identity
        args = self.arguments()
        for delta in (dict(source_sha="c"*40), dict(gate="SAN"),
                      dict(config_digest="c"*64),
                      dict(authorized_config_digest="c"*64),
                      dict(config_digest="c"*64, authorized_config_digest="c"*64),
                      dict(worker=FLEET[1]), dict(authority_verified=False),
                      dict(authority_verified=1), dict(correlation=None),
                      dict(correlation=args["correlation"]+":extra")):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                validate_dispatch_identity(**dict(args, **delta))

    def test_lease_substitution(self):
        from fc_dispatch_identity import validate_dispatch_identity
        from fc_dispatch_evidence import correlation_title
        args = self.arguments()
        for delta in (dict(epoch=2), dict(attempt=2), dict(worker=FLEET[1]),
                      dict(work_id="0"*64), dict(epoch=True), dict(attempt=0)):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                validate_dispatch_identity(**dict(args, lease=dict(args["lease"], **delta)))
        for state, run in (("CLAIMED", None), ("RUN_BOUND", 42), ("TERMINAL", 42)):
            lease = dict(args["lease"], state=state, run_id=run)
            with self.subTest(state=state), self.assertRaisesRegex(ValueError, "DISPATCH_IDENTITY_STATE"):
                validate_dispatch_identity(**dict(args, lease=lease,
                    correlation=correlation_title(self.work, lease)))



class DispatchPolicyTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp
    arguments = DispatchIdentityTests.arguments

    def observe(self, *, policy=None, lease=None, missing=False,
                corrupt=False, drift_at=None, **overrides):
        import json
        from fc_blob_identity import git_blob_sha
        from fc_dispatch_policy import read_dispatch_identity
        args = self.arguments()
        head, root, registry, leases = (c*40 for c in "1234")
        if policy is None:
            policy = dict(schema_version=1, gates={
                gate: dict(config_digest="b"*64, workers=list(FLEET))
                for gate in ("R3", "SAN", "PERF")})
        if lease is None:
            lease = args["lease"]
        def encode(value):
            return value if type(value) is bytes else json.dumps(value).encode("ascii")
        policy_raw, lease_raw = encode(policy), encode(lease)
        blobs = {git_blob_sha(policy_raw): policy_raw, git_blob_sha(lease_raw): lease_raw}
        def entry(path, oid, tree=False):
            return dict(path=path, sha=oid, type="tree" if tree else "blob",
                        mode="040000" if tree else "100644")
        trees = {root: [entry("registry", registry, True)],
                 registry: [entry("work_leases", leases, True)],
                 leases: [entry(work_id(self.work)+".json", git_blob_sha(lease_raw))]}
        if not missing:
            trees[registry].append(entry("fce_dispatch_policy.json", git_blob_sha(policy_raw)))
        refs = 0
        def read(repository, suffix):
            nonlocal refs
            self.assertEqual(repository, FLEET[0])
            if suffix == "/git/ref/heads/main":
                refs += 1
                return dict(ref="refs/heads/main", object=dict(type="commit",
                    sha="9"*40 if drift_at is not None and refs >= drift_at else head))
            if suffix == "/git/commits/"+head:
                return dict(sha=head, tree=dict(sha=root))
            oid = suffix.rsplit("/", 1)[1]
            return dict(sha=oid, truncated=False, tree=trees[oid])
        def read_blob(repository, oid):
            self.assertEqual(repository, FLEET[0])
            return b"corrupt" if corrupt else blobs[oid]
        del args["lease"], args["authority_verified"], args["authorized_config_digest"]
        args.update(expected_head=head, read=read, read_blob=read_blob)
        args.update(overrides)
        return read_dispatch_identity(**args)

    def test_coherent_policy(self):
        self.assertEqual(self.observe(), (self.work, self.arguments()["lease"]))

    def test_missing_corrupt_and_drift(self):
        for delta in (dict(missing=True), dict(corrupt=True),
                      dict(drift_at=2), dict(drift_at=3),
                      dict(expected_head="8"*40)):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.observe(**delta)

    def test_policy_schema_and_grants(self):
        for policy in ({}, dict(schema_version=True, gates={}),
                       b'{"schema_version":1,"schema_version":1,"gates":{}}',
                       dict(schema_version=1, gates={"R3": {}})):
            with self.subTest(policy=policy), self.assertRaises(ValueError):
                self.observe(policy=policy)
        for digest, workers in (("c"*64, list(FLEET)), ("b"*64, [FLEET[1]]),
                                ("b"*64, [FLEET[0]]*2), ("b"*64, ["other/repo"])):
            policy = dict(schema_version=1, gates={
                gate: dict(config_digest=digest, workers=workers)
                for gate in ("R3", "SAN", "PERF")})
            with self.subTest(digest=digest, workers=workers), self.assertRaises(ValueError):
                self.observe(policy=policy)

    def test_lease_and_input_mismatch(self):
        for delta in (dict(epoch=2), dict(attempt=2), dict(worker=FLEET[1]),
                      dict(state="CLAIMED"), dict(work_id="0"*64)):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.observe(lease=dict(self.arguments()["lease"], **delta))



class DispatchGitReaderTests(unittest.TestCase):
    def readers(self, replies):
        import io
        from unittest.mock import patch
        from fc_dispatch_git_reader import dispatch_git_readers
        requests = []
        class Response(io.BytesIO):
            status = 200
            def geturl(self):
                return self.url
        class Opener:
            def open(self, request, timeout):
                requests.append(request)
                if timeout != 30:
                    raise AssertionError(timeout)
                reply = replies.pop(0)
                if isinstance(reply, Exception):
                    raise reply
                raw, redirect = reply
                response = Response(raw)
                response.url = redirect or request.full_url
                return response
        with patch("urllib.request.build_opener", return_value=Opener()) as factory:
            read, blob = dispatch_git_readers("test-token")
            self.assertIsNone(factory.call_args.args[0].redirect_request(
                None, None, 302, "", {}, "https://example.org"))
        return read, blob, requests

    def test_verified_blob(self):
        import json
        import base64
        from fc_blob_identity import git_blob_sha
        raw = b"lease evidence"
        oid = git_blob_sha(raw)
        body = dict(sha=oid, size=len(raw), encoding="base64",
                    content=base64.b64encode(raw).decode("ascii"))
        _, blob, requests = self.readers([(json.dumps(body).encode(), None)])
        self.assertEqual(blob(FLEET[0], oid), raw)
        self.assertEqual(requests[0].get_method(), "GET")
        self.assertEqual(requests[0].get_header("Authorization"), "Bearer test-token")
        self.assertEqual(requests[0].full_url, "https://api.github.com/repos/"+FLEET[0]+"/git/blobs/"+oid)

    def test_blob_mismatch(self):
        import json
        from fc_blob_identity import git_blob_sha
        oid = git_blob_sha(b"a")
        body = dict(sha=oid, size=1, encoding="base64", content="YQ==")
        for delta in (dict(sha="0"*40), dict(size=2), dict(size=True),
                      dict(content="Yg=="), dict(content="!"), dict(encoding="utf-8")):
            _, blob, _ = self.readers([(json.dumps(dict(body, **delta)).encode(), None)])
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                blob(FLEET[0], oid)

    def test_transport_failures(self):
        from urllib.error import HTTPError
        from unittest.mock import patch
        for reply in (TimeoutError(), HTTPError("https://api.github.com", 403, "", {}, None),
                      (b"{}", "https://example.org"), (b"{", None),
                      (b'{"sha":1,"sha":2}', None), (b'{"x":NaN}', None)):
            read, _, _ = self.readers([reply])
            with self.assertRaises(RuntimeError):
                read(FLEET[0], "/git/ref/heads/main")
        read, _, _ = self.readers([(b"{}   ", None)])
        with patch("fc_dispatch_git_reader.MAX_RESPONSE", 4), self.assertRaises(RuntimeError):
            read(FLEET[0], "/git/ref/heads/main")

    def test_targets(self):
        from fc_dispatch_git_reader import dispatch_git_readers
        read, blob, requests = self.readers([])
        for repo, suffix in ((FLEET[1], "/git/ref/heads/main"),
                             (FLEET[0], "/git/ref/heads/other"),
                             (FLEET[0], "/git/trees/"+"a"*40+"?recursive=1"),
                             (FLEET[0], "https://example.org")):
            with self.assertRaises(ValueError):
                read(repo, suffix)
        with self.assertRaises(ValueError):
            blob(FLEET[0], "bad")
        for token in ("", None, "a b"):
            with self.assertRaises(ValueError):
                dispatch_git_readers(token)
        self.assertEqual(requests, [])



class DispatchPreflightTests(unittest.TestCase):
    def environment(self):
        return dict(FCE_CORRELATION="FCE1:"+"a"*64+":1:1",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    GITHUB_REF="refs/heads/main", GITHUB_RUN_ATTEMPT="1",
                    GITHUB_REPOSITORY=FLEET[1], FCE_HUB_READ_TOKEN="test-token",
                    FCE_SOURCE_SHA="a"*40, FCE_CONFIG_DIGEST="b"*64)

    def test_legacy_and_invalid_context(self):
        from unittest.mock import patch
        from fc_dispatch_preflight import preflight
        with patch("fc_dispatch_preflight.dispatch_git_readers") as transport:
            self.assertEqual(preflight("R3", {}), "LEGACY")
            for delta in (dict(GITHUB_EVENT_NAME="push"),
                          dict(GITHUB_REF="refs/heads/other"),
                          dict(GITHUB_RUN_ATTEMPT="2"),
                          dict(GITHUB_RUN_ATTEMPT=None)):
                with self.subTest(delta=delta), self.assertRaises(ValueError):
                    preflight("R3", dict(self.environment(), **delta))
            transport.assert_not_called()

    def test_forward_actual_inputs(self):
        from unittest.mock import patch, Mock
        from fc_dispatch_preflight import preflight
        env = self.environment()
        read = Mock(return_value=dict(ref="refs/heads/main",
                    object=dict(type="commit", sha="1"*40)))
        blob = Mock()
        with patch("fc_dispatch_preflight.dispatch_git_readers", return_value=(read, blob)) as transport, patch("fc_dispatch_preflight.read_dispatch_identity") as identity:
            for gate in ("R3", "SAN", "PERF"):
                self.assertEqual(preflight(gate, env), "IDENTITY_VERIFIED")
                transport.assert_called_with("test-token")
                read.assert_called_with(FLEET[0], "/git/ref/heads/main")
                identity.assert_called_with(expected_head="1"*40,
                    source_sha=env["FCE_SOURCE_SHA"], gate=gate,
                    config_digest=env["FCE_CONFIG_DIGEST"], worker=FLEET[1],
                    correlation=env["FCE_CORRELATION"], read=read, read_blob=blob)

    def test_cli_failure_is_sanitized(self):
        import io
        from contextlib import redirect_stdout, redirect_stderr
        from unittest.mock import patch
        from fc_dispatch_preflight import main
        for error in (ValueError("secret-token"), OSError("secret-token"),
                      KeyError("secret-token"), RuntimeError("secret-token")):
            out, err = io.StringIO(), io.StringIO()
            with patch("sys.argv", ["preflight", "--gate", "R3"]), patch("fc_dispatch_preflight.preflight", side_effect=error), redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(main(), 1)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(err.getvalue(), "BLOCKED_FCE_DISPATCH_PREFLIGHT\n")

    def test_cli_success(self):
        import io
        from contextlib import redirect_stdout
        from unittest.mock import patch
        from fc_dispatch_preflight import main
        for result in ("LEGACY", "IDENTITY_VERIFIED"):
            out = io.StringIO()
            with patch("sys.argv", ["preflight", "--gate", "SAN"]), patch("fc_dispatch_preflight.preflight", return_value=result), redirect_stdout(out):
                self.assertEqual(main(), 0)
            self.assertEqual(out.getvalue(), "FCE_PREFLIGHT_"+result+"\n")



class DispatchJobEvidenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def verify(self, *, change=None, mode=None, count=101):
        import io
        import json
        from unittest.mock import patch
        from fc_dispatch_job_reader import dispatch_job_reader
        from fc_dispatch_job_evidence import verify_preflight_job
        from fc_dispatch_evidence import WORKFLOWS
        lease = dict(self.lease, state="DISPATCH_UNKNOWN")
        run = dict(id=42, repository=dict(full_name=lease["worker"]),
                   path=".github/workflows/"+WORKFLOWS["R3"],
                   event="workflow_dispatch", head_branch="main",
                   run_attempt=1, workflow_id=7, head_sha="a"*40)
        rows = [dict(id=i+1, run_id=42, run_attempt=1, name="other")
                for i in range(count)]
        rows[-1].update(name="private-pilot", steps=[
            dict(name="Validate federated dispatch identity",
                 status="completed", conclusion="success")])
        if change:
            change(run, rows)
        calls = []
        class Response(io.BytesIO):
            status = 200
            def geturl(self):
                return self.url
        class Opener:
            def open(self, request, timeout):
                url = request.full_url
                calls.append(url)
                if "/jobs?" not in url:
                    data = dict(run)
                    if mode == "drift" and len(calls)>1:
                        data["head_sha"] = "b"*40
                else:
                    page = int(url.rsplit("=", 1)[1])
                    data = dict(total_count=count, jobs=rows[(page-1)*100:page*100])
                    if mode == "count_drift" and page == 2:
                        data["total_count"] += 1
                    if mode == "short_page" and page == 1:
                        data["jobs"] = data["jobs"][:-1]
                response = Response(json.dumps(data).encode("ascii"))
                response.url = url
                return response
        with patch("urllib.request.build_opener", return_value=Opener()):
            reader = dispatch_job_reader("test-token")
            evidence = verify_preflight_job(self.work, lease, 42,
                read_jobs=reader, authority_verified=True)
        return evidence, calls

    def test_paginated_success(self):
        evidence, calls = self.verify()
        self.assertEqual(evidence, dict(run_id=42, job_id=101, run_attempt=1))
        self.assertEqual(len(calls), 4)
        self.assertIn("page=2", calls[2])
        self.assertEqual(calls[0], calls[-1])

    def test_page_and_run_drift(self):
        for mode in ("drift", "count_drift", "short_page"):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.verify(mode=mode)

    def test_wrong_run_identity(self):
        for delta in (dict(id=43), dict(path=".github/workflows/other.yml"),
                      dict(run_attempt=2), dict(head_branch="other"),
                      dict(event="push"), dict(repository=dict(full_name=FLEET[1]))):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.verify(change=lambda run, rows: run.update(delta))

    def test_job_identity_and_duplicates(self):
        for delta in (dict(id=1), dict(run_id=43), dict(run_attempt=2),
                      dict(name="other")):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.verify(change=lambda run, rows: rows[-1].update(delta))
        with self.assertRaises(ValueError):
            self.verify(change=lambda run, rows: rows[0].update(name="private-pilot"))

    def test_preflight_step_rejected(self):
        for status, conclusion in (("completed", "failure"), ("completed", "skipped"),
                                   ("in_progress", None), ("completed", "cancelled")):
            with self.subTest(status=status, conclusion=conclusion), self.assertRaises(ValueError):
                self.verify(change=lambda run, rows: rows[-1]["steps"][0].update(
                    status=status, conclusion=conclusion))
        for duplicate in (False, True):
            with self.subTest(duplicate=duplicate), self.assertRaises(ValueError):
                self.verify(change=lambda run, rows: rows[-1].update(
                    steps=rows[-1]["steps"]*2 if duplicate else []))



class DispatchAttestationTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def prepare(self, gate="R3"):
        from fc_work_lease import work_id
        from fc_dispatch_attestation import preflight_attestation
        work = dict(self.work, gate=gate)
        lease = dict(self.lease, work_id=work_id(work), state="DISPATCH_UNKNOWN")
        evidence = preflight_attestation(work, lease, run_id=42, workflow_sha="c"*40)
        return work, lease, evidence

    def verify(self, work, lease, evidence, **overrides):
        from fc_dispatch_attestation import verify_preflight_attestation
        args = dict(run_id=42, authorized_workflow_sha="c"*40,
                    evidence_authenticated=True)
        args.update(overrides)
        return verify_preflight_attestation(work, lease, evidence, **args)

    def test_all_gates(self):
        for gate in ("R3", "SAN", "PERF"):
            with self.subTest(gate=gate):
                work, lease, evidence = self.prepare(gate)
                self.assertEqual(len(evidence), 13)
                self.assertEqual(self.verify(work, lease, evidence), evidence)

    def test_every_field_substitution_and_removal(self):
        work, lease, evidence = self.prepare()
        for key, value in evidence.items():
            replacement = value+1 if type(value) is int else value+"x"
            for altered in (dict(evidence, **{key: replacement}),
                            dict(evidence, **{key: None}),
                            {k:v for k,v in evidence.items() if k != key}):
                with self.subTest(key=key, altered=altered), self.assertRaises(ValueError):
                    self.verify(work, lease, altered)
            if type(value) is int:
                with self.subTest(key=key, wrong_type=True), self.assertRaises(ValueError):
                    self.verify(work, lease, dict(evidence, **{key: float(value)}))
        with self.assertRaises(ValueError):
            self.verify(work, lease, dict(evidence, extra=True))

    def test_independent_authority_and_revision(self):
        work, lease, evidence = self.prepare()
        for overrides in (dict(evidence_authenticated=False),
                          dict(evidence_authenticated=1),
                          dict(run_id=43), dict(run_id=True),
                          dict(authorized_workflow_sha="d"*40),
                          dict(authorized_workflow_sha="C"*40)):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.verify(work, lease, evidence, **overrides)

    def test_lease_fencing(self):
        work, lease, evidence = self.prepare()
        for delta in (dict(epoch=lease["epoch"]+1),
                      dict(attempt=lease["attempt"]+1),
                      dict(worker=FLEET[1] if lease["worker"] != FLEET[1] else FLEET[0]),
                      dict(state="CLAIMED"),
                      dict(state="RUN_BOUND", run_id=43),
                      dict(state="TERMINAL", run_id=42)):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.verify(work, dict(lease, **delta), evidence)
        self.assertEqual(self.verify(work, dict(lease, state="RUN_BOUND", run_id=42),
                                     evidence), evidence)



class DispatchAttestationEmissionTests(unittest.TestCase):
    def invoke(self, gate="R3", delta=None, failure=False):
        from unittest.mock import patch, Mock
        from fc_dispatch_preflight import preflight
        from fc_dispatch_attestation import preflight_attestation
        work, lease, _ = DispatchAttestationTests.prepare(self, gate)
        env = DispatchPreflightTests.environment(self)
        env.update(FCE_CORRELATION=preflight_attestation(work, lease,
                   run_id=42, workflow_sha="c"*40)["correlation"],
                   GITHUB_REPOSITORY=lease["worker"],
                   GITHUB_RUN_ID="42", GITHUB_SHA="c"*40)
        env.update(delta or {})
        emit = Mock()
        read = Mock(return_value=dict(ref="refs/heads/main",
                    object=dict(type="commit", sha="1"*40)))
        with patch("fc_dispatch_preflight.dispatch_git_readers", return_value=(read, Mock())), patch("fc_dispatch_preflight.read_dispatch_identity", return_value=(work, lease), side_effect=ValueError("blocked") if failure else None):
            try:
                result = preflight(gate, env, emit=emit)
            except ValueError:
                emit.assert_not_called()
                raise
        return result, emit, work, lease

    setUp = WorkLeaseTests.setUp

    def test_emission_all_gates(self):
        import json
        from fc_dispatch_attestation import preflight_attestation
        for gate in ("R3", "SAN", "PERF"):
            with self.subTest(gate=gate):
                result, emit, work, lease = self.invoke(gate)
                self.assertEqual(result, "IDENTITY_VERIFIED")
                expected = preflight_attestation(work, lease, run_id=42, workflow_sha="c"*40)
                emit.assert_called_once_with(json.dumps(expected, sort_keys=True,
                                                        separators=(",", ":")))

    def test_legacy_no_emission(self):
        result, emit, _, _ = self.invoke(delta=dict(FCE_CORRELATION=""))
        self.assertEqual(result, "LEGACY")
        emit.assert_not_called()

    def test_invalid_identity_no_emission(self):
        for delta in (dict(GITHUB_RUN_ID=""), dict(GITHUB_RUN_ID="0"),
                      dict(GITHUB_RUN_ID="042"), dict(GITHUB_RUN_ID="-1"),
                      dict(GITHUB_SHA=""), dict(GITHUB_SHA="C"*40),
                      dict(GITHUB_RUN_ATTEMPT="2")):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.invoke(delta=delta)
        with self.assertRaises(ValueError):
            self.invoke(failure=True)



class DispatchLogEvidenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def prepare(self):
        import json
        work, lease, evidence = DispatchAttestationTests.prepare(self)
        raw = ("FCE_ATTESTATION_V1 "+json.dumps(evidence, sort_keys=True,
               separators=(",", ":"))+"\n").encode("utf-8")
        return work, lease, evidence, raw

    def test_extract_timestamp_and_plain(self):
        from fc_dispatch_log_evidence import extract_attestation
        _, _, evidence, raw = self.prepare()
        for prefix in (b"", b"2026-12-26T12:00:00Z ",
                       b"2026-12-26T12:00:00.1234567Z "):
            self.assertEqual(extract_attestation(b"other\n"+prefix+raw), evidence)

    def test_reject_malformed_logs(self):
        from fc_dispatch_log_evidence import extract_attestation, MAX_LOG
        _, _, _, raw = self.prepare()
        for bad in (b"", raw+raw, b"\xff", b"x"*(MAX_LOG+1),
                    b"FCE_ATTESTATION_V1 []\n",
                    b'FCE_ATTESTATION_V1 {"a":1,"a":2}\n',
                    b'FCE_ATTESTATION_V1 {"a":NaN}\n',
                    b'FCE_ATTESTATION_V1 {"a": 1}\n',
                    b'FCE_ATTESTATION_V1 {\n', b"prefix "+raw):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                extract_attestation(bad)

    def test_authenticated_job_and_log_contract(self):
        from unittest.mock import Mock
        from fc_dispatch_log_evidence import read_preflight_evidence
        work, lease, evidence, raw = self.prepare()
        jobs = Mock(return_value=[dict(id=7, run_id=42, run_attempt=1,
            name="private-pilot", steps=[dict(name="Validate federated dispatch identity",
            status="completed", conclusion="success")])])
        log = Mock(return_value=raw)
        args = dict(run_id=42, authorized_workflow_sha="c"*40,
                    read_jobs=jobs, read_log=log, authority_verified=True)
        self.assertEqual(read_preflight_evidence(work, lease, **args), evidence)
        log.assert_called_once_with(lease["worker"], 42, 7, 1)
        log.reset_mock()
        with self.assertRaises(ValueError):
            read_preflight_evidence(work, lease, **dict(args, authority_verified=False))
        log.assert_not_called()
        for altered in (raw.replace(b'"run_id":42', b'"run_id":43'),
                        raw.replace(b'"workflow_sha":"'+b'c'*40, b'"workflow_sha":"'+b'd'*40)):
            log.return_value = altered
            with self.assertRaises(ValueError):
                read_preflight_evidence(work, lease, **args)
        log.reset_mock()
        jobs.return_value[0]["steps"][0]["conclusion"] = "failure"
        with self.assertRaises(ValueError):
            read_preflight_evidence(work, lease, **args)
        log.assert_not_called()



class DispatchLogReaderTests(unittest.TestCase):
    def exercise(self, *, location="https://logs.blob.core.windows.net/a?sig=x",
                 drift=False, oversized=False, redirect_code=302):
        import io
        import urllib.error
        from unittest.mock import Mock, patch
        from fc_dispatch_log_reader import dispatch_log_reader, MAX_LOG, CHUNK
        from fc_federated_identity import HUB
        row = dict(id=7, run_id=42, run_attempt=1, status="completed")
        jobs = Mock(side_effect=[[row], [dict(row, status="queued") if drift else row]])
        requests = []
        class Response(io.BytesIO):
            status = 200
            def geturl(self):
                return location
            def read(self, size=-1):
                if size != CHUNK:
                    raise AssertionError("unbounded read")
                return super().read(size)
        def open_request(request, timeout):
            requests.append(request)
            self.assertEqual(timeout, 30)
            if len(requests) == 1:
                self.assertEqual(request.get_header("Authorization"), "Bearer secret")
                raise urllib.error.HTTPError(request.full_url, redirect_code,
                    "redirect", {"Location": location}, io.BytesIO())
            self.assertIsNone(request.get_header("Authorization"))
            self.assertEqual(request.full_url, location)
            return Response(b"x"*(MAX_LOG+1) if oversized else b"verified log")
        with patch("fc_dispatch_log_reader.urllib.request.build_opener") as build:
            build.return_value.open.side_effect = open_request
            reader = dispatch_log_reader("secret", read_jobs=jobs,
                                         workflow="floppyc-private-pilot.yml")
            if drift or oversized or redirect_code != 302 or not location.startswith(
                    "https://logs.blob.core.windows.net/"):
                with self.assertRaises(ValueError):
                    reader(HUB, 42, 7, 1)
            else:
                self.assertEqual(reader(HUB, 42, 7, 1), b"verified log")
                self.assertEqual(jobs.call_count, 2)
        return len(requests)

    def test_isolated_download(self):
        self.assertEqual(self.exercise(), 2)

    def test_reject_unsafe_redirects(self):
        for location in ("http://logs.blob.core.windows.net/a",
                         "https://evil.example/a",
                         "https://logs.blob.core.windows.net.evil.example/a",
                         "https://user@logs.blob.core.windows.net/a",
                         "https://logs.blob.core.windows.net:444/a"):
            with self.subTest(location=location):
                self.assertEqual(self.exercise(location=location), 1)
        self.assertEqual(self.exercise(redirect_code=307), 1)

    def test_drift_and_size(self):
        self.assertEqual(self.exercise(drift=True), 2)
        self.assertEqual(self.exercise(oversized=True), 2)



class DispatchStepLogTests(unittest.TestCase):
    def archive(self, entries):
        import io
        import zipfile
        import warnings
        stream = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
                for name, data in entries:
                    z.writestr(name, data)
        return stream.getvalue()

    def fixture(self, gate):
        from fc_dispatch_job_evidence import JOBS, STEP
        job = dict(name=JOBS[gate], steps=[
            dict(number=2, name=STEP, status="completed", conclusion="success"),
            dict(number=3, name="Other", status="completed", conclusion="success")])
        return job, JOBS[gate]+"/2_"+STEP+".txt", JOBS[gate]+"/3_Other.txt"

    def test_exact_step_all_gates(self):
        from fc_dispatch_step_log import extract_step_log
        for gate in ("R3", "SAN", "PERF"):
            job, target, other = self.fixture(gate)
            raw = self.archive([(other, b"FCE_ATTESTATION_V1 forged"), (target, b"real")])
            self.assertEqual(extract_step_log(raw, gate=gate, job=job,
                                             archive_authenticated=True), b"real")

    def test_wrong_step_duplicate_and_authority(self):
        from fc_dispatch_step_log import extract_step_log
        job, target, other = self.fixture("R3")
        for entries in ([(other, b"forged")], [(target, b"a"), (target, b"b")],
                        [("wrong/"+target, b"a")], [(target, b"a"), (other, b"b"), (other, b"c")]):
            with self.assertRaises(ValueError):
                extract_step_log(self.archive(entries), gate="R3", job=job,
                                 archive_authenticated=True)
        with self.assertRaises(ValueError):
            extract_step_log(self.archive([(target, b"a")]), gate="R3", job=job)

    def test_step_metadata_and_size(self):
        from fc_dispatch_step_log import extract_step_log, MAX_LOG
        for change in (dict(number=True), dict(number=3), dict(conclusion="failure"),
                       dict(status="in_progress"), dict(name="Other")):
            job, target, _ = self.fixture("R3")
            job["steps"][0].update(change)
            with self.assertRaises(ValueError):
                extract_step_log(self.archive([(target, b"a")]), gate="R3", job=job,
                                 archive_authenticated=True)
        job, target, _ = self.fixture("R3")
        with self.assertRaises(ValueError):
            extract_step_log(self.archive([(target, b"x"*(MAX_LOG+1))]),
                             gate="R3", job=job, archive_authenticated=True)



class DispatchArchiveReaderTests(DispatchStepLogTests):
    def test_archive_transport(self):
        import io
        import urllib.error
        from unittest.mock import Mock, patch
        from fc_dispatch_archive_reader import dispatch_archive_reader
        from fc_federated_identity import HUB
        from fc_dispatch_evidence import WORKFLOWS
        for gate in ("R3", "SAN", "PERF"):
            job, target, other = self.fixture(gate)
            job.update(id=7, run_id=42, run_attempt=1, status="completed")
            raw = self.archive([(other, b"forged"), (target, b"real")])
            location = "https://logs.blob.core.windows.net/a?sig=x"
            class Response(io.BytesIO):
                status = 200
                def geturl(self):
                    return location
                def read(self, size=-1):
                    if size != 65536:
                        raise AssertionError("unbounded read")
                    return super().read(size)
            for mode in ("ok", "drift", "duplicate", "unsafe", "wrong_attempt"):
                with self.subTest(gate=gate, mode=mode):
                    rows = [job, dict(job, id=8)] if mode == "duplicate" else [job]
                    jobs = Mock(side_effect=[rows, [dict(job, status="queued")]
                                             if mode == "drift" else rows])
                    requests = []
                    def open_request(request, timeout):
                        requests.append(request)
                        self.assertEqual(timeout, 30)
                        if len(requests) == 1:
                            self.assertEqual(request.full_url, "https://api.github.com/repos/"
                                +HUB+"/actions/runs/42/attempts/1/logs")
                            self.assertEqual(request.get_header("Authorization"), "Bearer secret")
                            raise urllib.error.HTTPError(request.full_url, 302, "redirect",
                                {"Location": "https://evil.example/a" if mode == "unsafe" else location},
                                io.BytesIO())
                        self.assertIsNone(request.get_header("Authorization"))
                        self.assertEqual(request.full_url, location)
                        return Response(raw)
                    with patch("fc_dispatch_archive_reader.urllib.request.build_opener") as build:
                        build.return_value.open.side_effect = open_request
                        reader = dispatch_archive_reader("secret", read_jobs=jobs, gate=gate)
                        if mode == "ok":
                            self.assertEqual(reader(HUB, 42, 7, 1), b"real")
                            self.assertEqual(jobs.call_count, 2)
                            jobs.assert_called_with(HUB, WORKFLOWS[gate], 42, 1)
                        else:
                            with self.assertRaises(ValueError):
                                reader(HUB, 42, 7, 2 if mode == "wrong_attempt" else 1)
                        self.assertEqual(len(requests), {"ok":2,"drift":2,"duplicate":0,
                                                        "unsafe":1,"wrong_attempt":0}[mode])



class AttestedReconciliationTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_attestation_required_before_cas(self):
        from unittest.mock import Mock, patch
        from fc_work_lease import persist_attested_reconciliation
        lease = dict(self.lease, state="DISPATCH_UNKNOWN")
        evidence = dict(schema_version=1, work_id=lease["work_id"],
                        worker=lease["worker"], epoch=lease["epoch"],
                        attempt=lease["attempt"], run_id=42, status="completed")
        for mode in ("ok", "authority", "absent", "pending", "forged", "drift", "conflict"):
            with self.subTest(mode=mode):
                scan = Mock(return_value=evidence)
                if mode == "absent":
                    scan.return_value = None
                if mode == "pending":
                    scan.return_value = dict(evidence, status="in_progress")
                if mode == "drift":
                    scan.side_effect = [evidence, dict(evidence, run_id=43)]
                attest = Mock()
                if mode == "forged":
                    attest.side_effect = ValueError("invalid attestation")
                cas = Mock(return_value=("HOLD_LEASE_PREIMAGE", None) if mode == "conflict"
                           else ("RECONCILED", "d"*40))
                with patch("fc_dispatch_evidence.correlate_stable_runs", scan), \
                     patch("fc_dispatch_log_evidence.read_preflight_evidence", attest), \
                     patch("fc_work_lease._persist_claim_update", cas):
                    result = persist_attested_reconciliation(self.work, lease,
                        now=99, expected_head="c"*40, read=Mock(), read_blob=Mock(),
                        execute=Mock(), read_page=Mock(), read_jobs=Mock(), read_log=Mock(),
                        authorized_workflow_sha="b"*40, authority_verified=mode!="authority")
                if mode in ("ok", "conflict"):
                    cas.assert_called_once()
                    self.assertEqual(cas.call_args.args[1]["state"], "RUN_BOUND")
                    self.assertEqual(cas.call_args.args[1]["run_id"], 42)
                    self.assertEqual(result, cas.return_value)
                else:
                    cas.assert_not_called()
                    self.assertTrue(result[0].startswith("HOLD_"))
                if mode in ("authority", "absent", "pending"):
                    attest.assert_not_called()



class AttestedPersistenceTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_concurrent_and_lost_response(self):
        import json
        from unittest.mock import Mock, patch
        from fc_blob_identity import git_blob_sha
        from fc_work_lease import persist_attested_reconciliation
        for mode in ("concurrent", "lost", "terminal"):
            with self.subTest(mode=mode):
                repo = PersistenceTests.prepare(self)
                self.assertEqual(PersistenceTests.persist(self, repo, self.lease,
                    "DISPATCH_UNKNOWN")[0], "TRANSITIONED")
                lease = dict(self.lease, state="DISPATCH_UNKNOWN")
                if mode == "terminal":
                    self.assertEqual(PersistenceTests.persist(self, repo, lease,
                        "RUN_BOUND", run_id=42, evidence_verified=True)[0], "TRANSITIONED")
                    lease = dict(lease, state="RUN_BOUND", run_id=42)
                evidence = dict(schema_version=1, work_id=lease["work_id"],
                    worker=lease["worker"], epoch=lease["epoch"], attempt=lease["attempt"],
                    run_id=42, status="completed")
                def read_blob(repository, oid):
                    for item in repo.snapshots.values():
                        if item is not None and git_blob_sha(item[1]) == oid:
                            return item[1]
                    raise ValueError("missing blob")
                head = repo.head
                def reconcile():
                    return persist_attested_reconciliation(self.work, lease, now=99,
                        expected_head=head, read=repo.read, read_blob=read_blob,
                        execute=repo.execute, read_page=Mock(), read_jobs=Mock(),
                        read_log=Mock(), authorized_workflow_sha="c"*40,
                        authority_verified=True)
                winners = []
                if mode == "concurrent":
                    repo.before_commit = lambda: winners.append(reconcile())
                if mode == "lost":
                    repo.lose_response = True
                writes = repo.writes
                with patch("fc_dispatch_evidence.correlate_stable_runs", return_value=evidence), \
                     patch("fc_dispatch_log_evidence.read_preflight_evidence"):
                    result = reconcile()
                    self.assertEqual(repo.writes, writes+1)
                    self.assertEqual(json.loads(repo.snapshots[repo.head][1])["state"],
                                     "TERMINAL" if mode == "terminal" else "RUN_BOUND")
                    if mode == "concurrent":
                        self.assertEqual(winners, [("RECONCILED", repo.head)])
                        self.assertNotEqual(result[0], "RECONCILED")
                    elif mode == "lost":
                        self.assertEqual(result, ("CONTENT_CONVERGED", None))
                    else:
                        self.assertEqual(result, ("RECONCILED", repo.head))
                    self.assertNotEqual(reconcile()[0], "RECONCILED")
                    self.assertEqual(repo.writes, writes+1)



class FederatedPollerTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def plan(self, **overrides):
        from fc_federated_poller import federated_shadow_plan
        args = dict(lease=None, loads=dict(zip(FLEET, (4, 2, 5, 1))),
                    eligible_workers=list(FLEET), authority_verified=True)
        args.update(overrides)
        result = federated_shadow_plan(self.work, **args)
        self.assertIs(result["dispatch_authorized"], False)
        self.assertEqual(result["mode"], "SHADOW")
        return result["status"], result["worker"]

    def test_selection_and_tie(self):
        self.assertEqual(self.plan(), ("PROPOSE_CLAIM", FLEET[3]))
        self.assertEqual(self.plan(loads=dict.fromkeys(FLEET, 0),
            eligible_workers=list(reversed(FLEET))), ("PROPOSE_CLAIM", FLEET[0]))
        self.assertEqual(self.plan(loads={FLEET[1]: 9, FLEET[2]: 2},
            eligible_workers=[FLEET[1], FLEET[2]]), ("PROPOSE_CLAIM", FLEET[2]))

    def test_existing_lease_precedence(self):
        for state in ("CLAIMED", "DISPATCH_UNKNOWN", "RUN_BOUND", "TERMINAL"):
            lease = dict(self.lease, state=state,
                         run_id=42 if state in ("RUN_BOUND", "TERMINAL") else None)
            self.assertEqual(self.plan(lease=lease, loads={}, eligible_workers=[]),
                             ("EXISTING_"+state, lease["worker"]))

    def test_fail_closed(self):
        self.assertEqual(self.plan(authority_verified=False), ("HOLD_AUTHORITY", None))
        self.assertEqual(self.plan(authority_verified=1), ("HOLD_AUTHORITY", None))
        for overrides in (dict(loads={}), dict(eligible_workers=[]),
                          dict(eligible_workers=[FLEET[0], FLEET[0]]),
                          dict(eligible_workers=["foreign"]),
                          dict(loads=dict.fromkeys(FLEET, True)),
                          dict(loads=dict.fromkeys(FLEET, -1)),
                          dict(loads=dict.fromkeys(FLEET, 1.5)),
                          dict(loads=dict(dict.fromkeys(FLEET, 0), foreign=0)),
                          dict(lease=dict(self.lease, work_id="0"*64))):
            with self.subTest(overrides=overrides):
                self.assertEqual(self.plan(**overrides), ("HOLD_PLAN_UNVERIFIED", None))



class FederatedLoadTests(unittest.TestCase):
    def test_double_scan(self):
        from fc_federated_load import read_fleet_loads, fresh_loads
        from fc_dispatch_evidence import WORKFLOWS
        workflows = list(WORKFLOWS.values())
        for mode in ("ok", "drift", "duplicate", "foreign", "status",
                     "cycle", "incomplete", "stale", "clock", "authority"):
            with self.subTest(mode=mode):
                calls = []
                def read_page(worker, workflow, cursor):
                    calls.append((worker, workflow, cursor))
                    oid = 100*FLEET.index(worker)+10*workflows.index(workflow)+1
                    row = dict(id=oid, repository=dict(full_name=worker),
                               status="queued" if workflow == workflows[0] else "completed")
                    if mode == "drift" and len(calls)>24:
                        row["status"] = "completed"
                    if mode == "foreign":
                        row["repository"]["full_name"] = "foreign"
                    if mode == "status":
                        row["status"] = "unknown"
                    if mode == "duplicate":
                        return [row, row], None
                    if mode == "incomplete":
                        raise ValueError("transport incomplete")
                    if mode == "cycle":
                        return ([] if cursor else [row]), "2"
                    if cursor is None:
                        return [row], "2"
                    return [dict(row, id=oid+1, status="completed")], None
                times = iter((100, 221 if mode == "stale" else
                              99 if mode == "clock" else 110))
                args = dict(read_page=read_page, clock=lambda: next(times),
                            authority_verified=mode!="authority")
                if mode == "ok":
                    snapshot = read_fleet_loads(**args)
                    self.assertEqual(len(calls), 48)
                    self.assertEqual(fresh_loads(snapshot, now=220), dict.fromkeys(FLEET, 1))
                    with self.assertRaises(ValueError):
                        fresh_loads(snapshot, now=221)
                else:
                    with self.assertRaises(ValueError):
                        read_fleet_loads(**args)
                    if mode == "authority":
                        self.assertEqual(calls, [])

    def test_snapshot_validation(self):
        from fc_federated_load import fresh_loads
        snapshot = dict(observed_from=100, observed_until=110,
                        loads=dict.fromkeys(FLEET, 0))
        for bad in (dict(snapshot, loads={}), dict(snapshot, loads=dict.fromkeys(FLEET, True)),
                    dict(snapshot, loads=dict.fromkeys(FLEET, -1)),
                    dict(snapshot, observed_until=121), dict(snapshot, observed_from=True),
                    dict(snapshot, observed_from=111), dict(snapshot, extra=1)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                fresh_loads(bad, now=120)



class ShadowObservationTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_integrated_observation(self):
        from unittest.mock import Mock
        from fc_federated_poller import observe_shadow_plan
        from fc_dispatch_evidence import WORKFLOWS
        for mode in ("ok", "stale", "existing", "authority", "transport", "subset"):
            with self.subTest(mode=mode):
                def page(worker, workflow, cursor):
                    if mode == "transport":
                        raise OSError("unavailable")
                    n = 3-FLEET.index(worker)
                    return [dict(id=100*list(WORKFLOWS.values()).index(workflow)+i+1,
                                 repository=dict(full_name=worker), status="queued")
                            for i in range(n)], None
                reader = Mock(side_effect=page)
                clock = Mock(side_effect=[100, 110, 221 if mode == "stale" else 120])
                result = observe_shadow_plan(self.work,
                    lease=self.lease if mode == "existing" else None,
                    eligible_workers=list(FLEET[:2] if mode == "subset" else FLEET),
                    read_page=reader, clock=clock, authority_verified=mode!="authority")
                expected = {"ok":("PROPOSE_CLAIM", FLEET[3]),
                            "subset":("PROPOSE_CLAIM", FLEET[1]),
                            "stale":("HOLD_LOAD_UNVERIFIED", None),
                            "transport":("HOLD_LOAD_UNVERIFIED", None),
                            "existing":("EXISTING_CLAIMED", self.lease["worker"]),
                            "authority":("HOLD_AUTHORITY", None)}[mode]
                self.assertEqual((result["status"], result["worker"]), expected)
                self.assertEqual(result["mode"], "SHADOW")
                self.assertIs(result["dispatch_authorized"], False)
                if mode in ("existing", "authority"):
                    reader.assert_not_called()
                    clock.assert_not_called()
                elif mode != "transport":
                    self.assertEqual(reader.call_count, 24)



class ShadowComparisonTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_disabled_has_no_effects(self):
        from unittest.mock import Mock, patch
        from fc_federated_poller import shadow_dispatch_comparison
        clock = Mock(side_effect=AssertionError("clock accessed"))
        with patch("fc_federated_poller.shadow_plan_from_snapshot") as plan:
            for enabled in (False, None, 1, "true"):
                self.assertIsNone(shadow_dispatch_comparison(None,
                    static_worker=None, lease=None, snapshot=None,
                    eligible_workers=None, clock=clock, enabled=enabled,
                    authority_verified=True))
            plan.assert_not_called()
        clock.assert_not_called()

    def test_comparison(self):
        from unittest.mock import Mock
        from fc_federated_poller import shadow_dispatch_comparison
        snapshot = dict(observed_from=100, observed_until=110,
                        loads=dict(zip(FLEET, (4, 3, 2, 1))))
        for mode in ("different", "same", "existing", "stale", "authority", "foreign"):
            with self.subTest(mode=mode):
                clock = Mock(return_value=221 if mode == "stale" else 120)
                static = "foreign" if mode == "foreign" else FLEET[3 if mode == "same" else 0]
                result = shadow_dispatch_comparison(self.work, static_worker=static,
                    lease=self.lease if mode == "existing" else None,
                    snapshot=snapshot, eligible_workers=list(FLEET), clock=clock,
                    enabled=True, authority_verified=mode!="authority")
                self.assertEqual(result["mode"], "SHADOW")
                self.assertIs(result["dispatch_authorized"], False)
                expected = {"different":("PROPOSE_CLAIM", FLEET[3], True),
                            "same":("PROPOSE_CLAIM", FLEET[3], False),
                            "existing":("EXISTING_CLAIMED", FLEET[0], False),
                            "stale":("HOLD_LOAD_UNVERIFIED", None, None),
                            "authority":("HOLD_AUTHORITY", None, None),
                            "foreign":("HOLD_STATIC_WORKER", None, None)}[mode]
                self.assertEqual((result["status"], result["proposed_worker"],
                                  result.get("differs")), expected)
                if mode != "foreign":
                    self.assertEqual(result["static_worker"], static)
                if mode in ("existing", "authority", "foreign"):
                    clock.assert_not_called()



class ShadowAccessTests(unittest.TestCase):
    def test_dedicated_credentials(self):
        from unittest.mock import Mock, patch
        from fc_shadow_access import observe_authenticated_loads, TOKEN_ENV
        for env in ({}, {TOKEN_ENV:""}, {TOKEN_ENV:"bad token"},
                    {TOKEN_ENV:True}, {TOKEN_ENV:"bad\n"},
                    *({TOKEN_ENV:"same", name:"same"} for name in
                      ("GITHUB_TOKEN", "FLOPPYC_REPO_TOKEN", "FCE_HUB_READ_TOKEN"))):
            with self.subTest(env=env), patch("fc_shadow_access.workflow_page_reader") as factory:
                clock = Mock()
                result = observe_authenticated_loads(env, clock=clock)
                self.assertEqual(result, ("HOLD_FLEET_CREDENTIAL_REUSE" if "same" in env.values()
                                         else "HOLD_FLEET_CREDENTIAL", None))
                factory.assert_not_called()
                clock.assert_not_called()

    def test_full_fleet_access(self):
        from unittest.mock import Mock, patch
        from fc_shadow_access import observe_authenticated_loads, TOKEN_ENV
        from fc_dispatch_evidence import WORKFLOWS
        for mode in ("ok", "denied", "partial", "stale"):
            with self.subTest(mode=mode):
                def page(worker, workflow, cursor):
                    if mode == "denied" or (mode == "partial" and worker == FLEET[-1]):
                        raise RuntimeError("secret transport detail")
                    return [dict(id=list(WORKFLOWS.values()).index(workflow)+1,
                                 repository=dict(full_name=worker), status="queued")], None
                reader = Mock(side_effect=page)
                clock = Mock(side_effect=[100, 110, 221 if mode == "stale" else 120])
                with patch("fc_shadow_access.workflow_page_reader", return_value=reader) as factory:
                    result = observe_authenticated_loads({TOKEN_ENV:"dedicated"}, clock=clock)
                factory.assert_called_once_with("dedicated")
                if mode == "ok":
                    self.assertEqual(result, ("OBSERVED", dict(observed_from=100,
                        observed_until=110, loads=dict.fromkeys(FLEET, 3))))
                    self.assertEqual(reader.call_count, 24)
                else:
                    self.assertEqual(result, ("HOLD_FLEET_ACCESS_UNVERIFIED", None))



class ShadowTurnTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_turn_cache(self):
        from unittest.mock import Mock, patch
        from fc_shadow_access import shadow_turn
        snapshot = dict(observed_from=100, observed_until=110,
                        loads=dict(zip(FLEET, (4, 3, 2, 1))))
        for mode in ("ok", "failure", "disabled", "authority", "lease"):
            with self.subTest(mode=mode):
                clock = Mock(return_value=120)
                observation = ("HOLD_FLEET_ACCESS_UNVERIFIED", None) if mode == "failure" else ("OBSERVED", snapshot)
                with patch("fc_shadow_access.observe_authenticated_loads", return_value=observation) as observe:
                    compare = shadow_turn({}, clock=clock, enabled=mode!="disabled")
                    def invoke():
                        return compare(self.work, static_worker=FLEET[0],
                            lease=self.lease if mode == "lease" else None,
                            eligible_workers=list(FLEET), authority_verified=mode!="authority")
                    for _ in range(50):
                        result = invoke()
                        if mode == "disabled":
                            self.assertIsNone(result)
                        else:
                            self.assertIs(result["dispatch_authorized"], False)
                            self.assertEqual(result["status"], {
                                "ok":"PROPOSE_CLAIM", "failure":"HOLD_FLEET_ACCESS_UNVERIFIED",
                                "authority":"HOLD_AUTHORITY", "lease":"EXISTING_CLAIMED"}[mode])
                    if mode == "ok":
                        clock.return_value = 221
                        self.assertEqual(invoke()["status"], "HOLD_LOAD_UNVERIFIED")
                    self.assertEqual(observe.call_count, int(mode in ("ok", "failure")))
                    if mode != "ok":
                        clock.assert_not_called()



class ActiveTransportTests(unittest.TestCase):
    def test_filtered_transport(self):
        import io
        import json
        from email.message import Message
        from urllib.parse import urlsplit, parse_qs
        from unittest.mock import Mock, patch
        from fc_dispatch_transport import active_workflow_page_reader
        from fc_dispatch_evidence import WORKFLOWS
        from fc_federated_load import ACTIVE
        workflow = next(iter(WORKFLOWS.values()))
        for mode in ("ok", "cap", "short", "wrong_status", "drift", "link", "duplicate_json"):
            with self.subTest(mode=mode):
                calls = []
                class Response(io.BytesIO):
                    status = 200
                    def geturl(self):
                        return self.url
                def open_request(request, timeout):
                    self.assertEqual(request.get_method(), "GET")
                    self.assertEqual(timeout, 10)
                    query = parse_qs(urlsplit(request.full_url).query)
                    status = query["status"][0]
                    page = int(query["page"][0])
                    calls.append((status, page))
                    total = 101 if status == sorted(ACTIVE)[0] else 0
                    if mode == "cap":
                        total = 1000
                    if mode == "drift" and page == 2:
                        total = 102
                    rows = [dict(id=i+1+(page-1)*100, status=status,
                                 repository=dict(full_name=FLEET[0]))
                            for i in range(min(100,max(0,total-(page-1)*100)))]
                    if mode == "short":
                        rows = []
                    if mode == "wrong_status" and rows:
                        rows[0]["status"] = "completed"
                    raw = json.dumps(dict(total_count=total, workflow_runs=rows)).encode()
                    if mode == "duplicate_json":
                        raw = b'{"total_count":0,"total_count":0,"workflow_runs":[]}'
                    response = Response(raw)
                    response.url = request.full_url
                    response.headers = Message()
                    if page*100<total and mode != "link":
                        response.headers["Link"] = '<https://api.github.com/ignored>; rel="next"'
                    return response
                opener = Mock()
                opener.open.side_effect = open_request
                with patch("fc_dispatch_transport.urllib.request.build_opener", return_value=opener):
                    reader = active_workflow_page_reader("dedicated")
                    def scan():
                        cursor = None
                        result = []
                        while True:
                            rows, cursor = reader(FLEET[0], workflow, cursor)
                            result.extend(rows)
                            if cursor is None:
                                return result
                    if mode == "ok":
                        self.assertEqual(len(scan()), 101)
                        self.assertEqual(calls, [(sorted(ACTIVE)[0],1),
                            (sorted(ACTIVE)[0],2)]+[(s,1) for s in sorted(ACTIVE)[1:]])
                    else:
                        with self.assertRaises((ValueError, RuntimeError)):
                            scan()



class ActiveDeadlineTests(unittest.TestCase):
    def test_deadline(self):
        import io
        from email.message import Message
        from unittest.mock import Mock, patch
        from fc_dispatch_transport import active_workflow_page_reader
        from fc_dispatch_evidence import WORKFLOWS
        workflow = next(iter(WORKFLOWS.values()))
        for mode in ("before", "during", "between", "backward", "nan", "short_timeout"):
            with self.subTest(mode=mode):
                tick = [0]
                class Response(io.BytesIO):
                    status = 200
                    def geturl(self):
                        return self.url
                    def read(self, n):
                        if mode == "during":
                            tick[0] = 90
                        return super().read(n)
                def open_request(request, timeout):
                    self.assertEqual(timeout, 2 if mode == "short_timeout" else 10)
                    response = Response(b'{"total_count":0,"workflow_runs":[]}')
                    response.url = request.full_url
                    response.headers = Message()
                    return response
                opener = Mock()
                opener.open.side_effect = open_request
                with patch("fc_dispatch_transport.urllib.request.build_opener", return_value=opener):
                    reader = active_workflow_page_reader("dedicated", monotonic=lambda:tick[0])
                    if mode == "between":
                        _, cursor = reader(FLEET[0], workflow, None)
                        tick[0] = 90
                        with self.assertRaises((ValueError, RuntimeError)):
                            reader(FLEET[0], workflow, cursor)
                        self.assertEqual(opener.open.call_count, 1)
                    elif mode == "short_timeout":
                        tick[0] = 88
                        reader(FLEET[0], workflow, None)
                        self.assertEqual(opener.open.call_count, 1)
                    else:
                        tick[0] = {"before":90, "during":0, "backward":-1, "nan":float("nan")}[mode]
                        with self.assertRaises((ValueError, RuntimeError)):
                            reader(FLEET[0], workflow, None)
                        self.assertEqual(opener.open.call_count, int(mode=="during"))

    def test_invalid_budget(self):
        from fc_dispatch_transport import active_workflow_page_reader
        for budget in (0, -1, 121, True, "90", float("inf"), float("nan")):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                active_workflow_page_reader("dedicated", budget=budget)



class ShadowAuthorityTests(unittest.TestCase):
    setUp = WorkLeaseTests.setUp

    def test_pinned_authority(self):
        import json
        from unittest.mock import Mock, patch
        from fc_shadow_authority import read_shadow_authority
        from fc_work_lease import GATES, work_id
        from fc_blob_identity import git_blob_sha
        from fc_federated_identity import HUB
        head = "1"*40
        raw = json.dumps(self.lease).encode()
        oid = git_blob_sha(raw)
        for mode in ("absent", "present", "denied", "bad_blob", "bad_policy",
                     "wrong_config", "empty_workers", "lease_drift", "final_drift", "authority"):
            with self.subTest(mode=mode):
                policy = dict(schema_version=1, gates={g:dict(
                    config_digest=self.work["config_digest"], workers=list(FLEET)) for g in GATES})
                if mode == "bad_policy":
                    policy["schema_version"] = True
                if mode == "wrong_config":
                    policy["gates"][self.work["gate"]]["config_digest"] = "c"*64
                if mode == "empty_workers":
                    policy["gates"][self.work["gate"]]["workers"] = []
                read = Mock(return_value=dict(ref="refs/heads/main", object=dict(
                    type="commit", sha="2"*40 if mode=="final_drift" else head)))
                blob = Mock(return_value=b"bad" if mode=="bad_blob" else raw)
                observe = Mock(return_value=("2"*40 if mode=="lease_drift" else head,
                    oid if mode in ("present","bad_blob") else None))
                if mode == "denied":
                    observe.side_effect = OSError("denied")
                with patch("fc_shadow_authority.read_pinned_policy", return_value=policy) as pol, patch(
                        "fc_shadow_authority.observe_remote_file", observe):
                    status, result = read_shadow_authority(self.work, expected_head=head,
                        read=read, read_blob=blob, authority_verified=mode!="authority")
                if mode in ("absent","present"):
                    self.assertEqual(status, "OBSERVED")
                    self.assertEqual(result["lease"], self.lease if mode=="present" else None)
                    self.assertEqual(result["eligible_workers"], list(FLEET))
                    self.assertIs(result["dispatch_authorized"], False)
                    observe.assert_called_once_with(HUB, "main",
                        "registry/work_leases/"+work_id(self.work)+".json", read)
                    self.assertEqual(blob.call_count, int(mode=="present"))
                else:
                    self.assertEqual((status,result), ("HOLD_AUTHORITY" if mode=="authority"
                        else "HOLD_AUTHORITY_UNVERIFIED", None))
                if mode=="authority":
                    pol.assert_not_called()
                    observe.assert_not_called()
                    read.assert_not_called()
                    blob.assert_not_called()


if __name__ == "__main__":
    unittest.main()
