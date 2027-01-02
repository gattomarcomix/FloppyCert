import unittest
from fc011_line_ingress import admit

class IngressTests(unittest.TestCase):
    def test_authenticated_manifest(self):
        actor = "LINE-2"
        row = dict(id="r1", requester=actor, repository="gattomarcomix/FloppyC",
                   branch="line/2-bytecode", sha="a"*40, service="DEV_TEST",
                   test="smoke", state="PENDING")
        registry = dict(associations=[dict(actor=actor, repository=row["repository"],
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

    def test_cas_idempotence(self):
        from fc011_line_ingress import enqueue
        actor = "LINE-2"
        row = dict(id="r1", requester=actor, repository="gattomarcomix/FloppyC",
                   branch="line/2-bytecode", sha="a"*40, service="DEV_TEST",
                   test="smoke", state="PENDING")
        registry = dict(associations=[dict(actor=actor, repository=row["repository"],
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
