import unittest
from unittest.mock import Mock
from fc_federated_identity import FLEET, HUB
from fc_federated_publication import reconcile_federated
from fc_blob_identity import git_blob_sha
from test_fc_fenced_publication import FakeRepository


class FederatedPublicationTests(unittest.TestCase):
    def invoke(self, repo, **overrides):
        worker = FLEET[1]
        repo.fence["writer"] = worker
        import json
        repo.fence_raw = json.dumps(repo.fence).encode()
        args = dict(contract=dict(schema_version=1, object_id="test.object",
                    authority="logical.owner", strategy="EXCLUSIVE",
                    visibility="PRIVATE", freshness_seconds=60),
                    binding=dict(object_id="test.object", authority="logical.owner",
                                 publish=[worker], transfer=[HUB]),
                    previous=41, candidate=42, previous_raw=b"old",
                    candidate_raw=b"new", previous_blob=git_blob_sha(b"old"),
                    candidate_blob=git_blob_sha(b"new"), repository=HUB,
                    branch="main", fence_path="fence.json", object_path="object.bin",
                    authenticated_writer=worker, presented=repo.fence,
                    expected_head="1"*40, message="federated publication",
                    read=Mock(wraps=repo.read), read_blob=Mock(wraps=repo.read_blob),
                    execute=Mock(wraps=repo.execute), policy_verified=True,
                    freshness_verified=True)
        args.update(overrides)
        return reconcile_federated(**args), args

    def test_denied_no_io(self):
        for overrides, expected in (
                (dict(repository=FLEET[1]), "HOLD_AUTHORITY_LOCATION"),
                (dict(branch="dev"), "HOLD_AUTHORITY_LOCATION"),
                (dict(authenticated_writer=HUB), "HOLD_PUBLICATION_AUTHORITY"),
                (dict(authenticated_writer=FLEET[2]), "HOLD_PUBLICATION_AUTHORITY"),
                (dict(policy_verified=False), "HOLD_PUBLICATION_AUTHORITY"),
                (dict(policy_verified=1), "HOLD_PUBLICATION_AUTHORITY"),
                (dict(binding=None), "HOLD_PUBLICATION_AUTHORITY")):
            repo = FakeRepository()
            result, args = self.invoke(repo, **overrides)
            self.assertEqual(result, (expected, None))
            for key in ("read", "read_blob", "execute"):
                args[key].assert_not_called()
            self.assertEqual(repo.raw, b"old")

    def test_authorized_commit(self):
        repo = FakeRepository()
        result, args = self.invoke(repo)
        self.assertEqual(result, ("COMMITTED", "4"*40))
        self.assertEqual(repo.raw, b"new")
        args["execute"].assert_called_once()

    def test_authorized_but_stale(self):
        repo = FakeRepository()
        result, args = self.invoke(repo, presented=dict(
            object_id="test.object", epoch=40, writer=FLEET[1]))
        self.assertEqual(result, ("HOLD_STALE_FENCE", None))
        args["execute"].assert_not_called()

    def test_concurrent_transfer(self):
        for race, expected, calls in (("after_fence", "HOLD_PRECONDITION", 0),
                                      ("at_commit", "CONFLICT", 1)):
            repo = FakeRepository()
            repo.race = race
            result, args = self.invoke(repo)
            self.assertEqual(result, (expected, None))
            self.assertEqual(args["execute"].call_count, calls)
            self.assertEqual(repo.raw, b"old")


if __name__ == "__main__":
    unittest.main()
