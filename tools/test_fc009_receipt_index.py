import unittest
from fc009_receipt_index import index_receipts, exact_receipts, reconcile_snapshot, candidate_refresh_plan


class ReceiptIndexTest(unittest.TestCase):
    def test_exact_and_reconciliation(self):
        sha = "a" * 40
        title = "R3 SHA " + sha
        old = [{"id": 1, "display_title": title, "status": "completed", "conclusion": "success"},
               {"id": 2, "display_title": title, "status": "queued"}]
        index = index_receipts(old)
        self.assertEqual(len(exact_receipts(index, "R3", sha)), 2)
        self.assertEqual(exact_receipts(index, "SAN", sha), [])
        self.assertEqual(candidate_refresh_plan(index), [1, 2])
        with self.assertRaises(ValueError):
            reconcile_snapshot(index, old[:1])
        new = [dict(old[0], conclusion="failure")]
        refreshed = reconcile_snapshot(index, new, complete=True)
        self.assertEqual(exact_receipts(refreshed, "R3", sha), new)

    def test_duplicate_identity_rejected(self):
        row = {"id": 1, "display_title": "SAN SHA " + "b" * 40}
        with self.assertRaises(ValueError):
            index_receipts([row, row])
