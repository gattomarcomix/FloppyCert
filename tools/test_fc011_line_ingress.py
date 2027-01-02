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
