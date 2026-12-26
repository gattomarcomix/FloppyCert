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


class FederatedTransferTests(unittest.TestCase):
    def invoke(self, repo, **overrides):
        import json
        from fc_federated_publication import transfer_federated
        repo.fence["writer"] = FLEET[1]
        repo.fence_raw = json.dumps(repo.fence).encode()
        args = dict(contract=dict(schema_version=1, object_id="test.object",
                    authority="logical.owner", strategy="EXCLUSIVE",
                    visibility="PRIVATE", freshness_seconds=60),
                    binding=dict(object_id="test.object", authority="logical.owner",
                                 publish=[FLEET[1], FLEET[2]], transfer=[HUB]),
                    repository=HUB, branch="main", fence_path="fence.json",
                    authenticated_worker=HUB, expected_head="1"*40,
                    expected_fence=repo.fence, new_writer=FLEET[2],
                    message="transfer", read=Mock(wraps=repo.read),
                    read_blob=Mock(wraps=repo.read_blob),
                    execute=Mock(wraps=repo.execute), policy_verified=True)
        args.update(overrides)
        return transfer_federated(**args), args

    def test_denial_no_io(self):
        from test_fc_fenced_publication import TransferRepository
        for overrides, expected in (
                (dict(repository=FLEET[1]), "HOLD_AUTHORITY_LOCATION"),
                (dict(branch="dev"), "HOLD_AUTHORITY_LOCATION"),
                (dict(authenticated_worker=FLEET[1]), "HOLD_TRANSFER_AUTHORITY"),
                (dict(policy_verified=False), "HOLD_TRANSFER_AUTHORITY"),
                (dict(policy_verified=1), "HOLD_TRANSFER_AUTHORITY"),
                (dict(new_writer=FLEET[3]), "HOLD_RECIPIENT_AUTHORITY"),
                (dict(new_writer=HUB), "HOLD_RECIPIENT_AUTHORITY"),
                (dict(new_writer="foreign"), "HOLD_RECIPIENT_AUTHORITY")):
            repo = TransferRepository()
            result, args = self.invoke(repo, **overrides)
            self.assertEqual(result, (expected, None))
            for key in ("read", "read_blob", "execute"):
                args[key].assert_not_called()
            self.assertEqual(repo.head, "1"*40)

    def test_transfer_and_reacquire(self):
        import json
        from fc_writer_fence import fence_matches
        from test_fc_fenced_publication import TransferRepository
        for recipient in (FLEET[1], FLEET[2]):
            repo = TransferRepository()
            result, args = self.invoke(repo, new_writer=recipient)
            self.assertEqual(result, ("COMMITTED", "4"*40))
            current = json.loads(repo.fence_raw)
            self.assertEqual(current, dict(repo.fence, epoch=42, writer=recipient))
            self.assertFalse(fence_matches(current, repo.fence, "test.object", FLEET[1]))
            self.assertTrue(fence_matches(current, current, "test.object", recipient))
            self.assertEqual(repo.raw, b"old")
            args["execute"].assert_called_once()

    def test_races_and_lost_response(self):
        import json
        from test_fc_fenced_publication import TransferRepository
        for race, expected, calls in (("after_fence", "HOLD_PRECONDITION", 0),
                                      ("at_commit", "CONFLICT", 1),
                                      ("lost_response", "CONTENT_CONVERGED", 1)):
            repo = TransferRepository()
            repo.race = race
            result, args = self.invoke(repo)
            self.assertEqual(result, (expected, None))
            self.assertEqual(args["execute"].call_count, calls)
            self.assertEqual(repo.raw, b"old")
            self.assertEqual(json.loads(repo.fence_raw)["writer"],
                             FLEET[2] if race == "lost_response" else "node-B")


if __name__ == "__main__":
    unittest.main()
