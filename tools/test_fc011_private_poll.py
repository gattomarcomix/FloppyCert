import unittest
from unittest.mock import Mock
from fc011_remote_exec import preflight_private


class PrivatePoll(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="r1", state="PENDING", requester="LINE-1", service="DEV_TEST",
                        repository="gattomarcomix/FloppyC", branch="line/1-core", sha="a"*40, test="build")
        self.registry = dict(schema_version=1, reserved=[], associations=[
            dict(actor="LINE-1", repository=self.row["repository"], authorized_branches=["line/1-core"])])
        self.head = Mock(return_value="a"*40)
        self.save = Mock()

    def poll(self, rows):
        preflight_private(dict(requests=rows), "blob", {"r1", "r2"}, self.registry,
                          {"build"}, self.head, self.save)

    def test_batch_and_replay(self):
        rows = [self.row, dict(self.row, id="r2", sha="b"*40)]
        self.poll(rows)
        self.poll(rows)
        self.head.assert_called_once_with("line/1-core")
        self.save.assert_called_once_with(dict(requests=rows), "blob")
        self.assertEqual([x["source_observation"]["status"] for x in rows], ["MATCH", "STALE"])
        self.assertEqual([x["state"] for x in rows], ["PENDING", "PENDING"])

    def test_exclusions(self):
        self.poll([self.row, self.row.copy()])
        for change in [dict(id="other"), dict(branch="main"), dict(patch_exec={}),
                       dict(service="CERT"), dict(test="unknown"), dict(dispatched_at="now")]:
            self.poll([dict(self.row, **change)])
        self.head.assert_not_called()
        self.save.assert_not_called()

    def test_conflict_no_retry(self):
        self.save.side_effect = RuntimeError("CAS")
        with self.assertRaises(RuntimeError):
            self.poll([self.row])
        self.save.assert_called_once()

    def test_malformed_entries_do_not_starve_valid_request(self):
        rows = [None, {}, {"id": []}, dict(self.row, source_observation=None)]
        self.poll(rows)
        self.head.assert_called_once_with("line/1-core")
        self.save.assert_called_once_with(dict(requests=rows), "blob")
        self.assertEqual(rows[-1]["source_observation"]["status"], "MATCH")
