import unittest
from fc009_receipt_event import normalize, coalesce


def event(attempt=1, action="completed", repo="gattomarcomix/FloppyCert"):
    return {"repository": {"full_name": repo}, "action": action,
            "workflow_run": {"id": 42, "run_attempt": attempt,
                             "path": ".github/workflows/floppyc-private-pilot.yml",
                             "display_title": "R3 SHA " + "a" * 40}}


class ReceiptEventTest(unittest.TestCase):
    def test_hint_not_authority(self):
        hint = normalize(event())
        self.assertFalse(hint["authoritative"])
        self.assertTrue(hint["requires_reconciliation"])
        self.assertEqual(hint["source_sha"], "a" * 40)

    def test_duplicates_and_rerun(self):
        hints = coalesce([event(2), event(1), event(2)])
        self.assertEqual(len(hints), 1)
        self.assertEqual(hints[0]["attempt"], 2)

    def test_out_of_order(self):
        self.assertEqual(coalesce([event(action="completed"),
                                   event(action="in_progress")])[0]["action"], "reconcile")

    def test_scope(self):
        with self.assertRaises(ValueError):
            normalize(event(repo="other/repo"))
