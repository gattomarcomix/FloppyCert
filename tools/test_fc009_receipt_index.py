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


    def test_persistence_and_changes(self):
        import tempfile
        from pathlib import Path
        from fc009_receipt_index import apply_changes, save_snapshot, load_snapshot
        sha = "a" * 40
        row = {"id": 1, "display_title": "R3 SHA " + sha, "status": "completed", "conclusion": "success"}
        index = index_receipts([row])
        changes = [{"sequence": 8, "id": 1, "action": "upsert",
                    "run": dict(row, status="queued", conclusion=None)},
                   {"sequence": 9, "id": 1, "action": "delete"}]
        with self.assertRaises(ValueError):
            apply_changes(index, changes, 7)
        with self.assertRaises(ValueError):
            apply_changes(index, changes[1:], 7, complete=True)
        updated, cursor = apply_changes(index, changes[:1], 7, complete=True)
        self.assertEqual(exact_receipts(updated, "R3", sha)[0]["status"], "queued")
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "index.json"
            save_snapshot(path, "A/R3", updated, cursor)
            restored, cursor = load_snapshot(path, "A/R3")
            self.assertEqual(restored, updated)
            with self.assertRaises(ValueError):
                load_snapshot(path, "B/R3")
            final, cursor = apply_changes(restored, changes[1:], cursor, complete=True)
            self.assertEqual((final, cursor), ({}, 9))


    def test_refresh_fallback(self):
        from fc009_receipt_index import refresh_index
        row = {"id": 1, "display_title": "PERF SHA " + "c" * 40}
        index = index_receipts([row])
        calls = []
        def scan():
            calls.append(1)
            return [row]
        self.assertEqual(refresh_index(index, 4, changes=[], full_scan=scan),
                         (index, None, "full_scan"))
        self.assertEqual(refresh_index(index, 4, changes=[], authoritative=True, full_scan=scan),
                         (index, 4, "incremental"))
        self.assertEqual(refresh_index(index, 4, changes=[{"sequence": 6}],
                                        authoritative=True, full_scan=scan),
                         (index, None, "full_scan"))
        self.assertEqual(len(calls), 2)
