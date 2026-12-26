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


if __name__ == "__main__":
    unittest.main()
