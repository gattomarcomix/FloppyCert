import json
import unittest
from fc_blob_identity import git_blob_sha
from fc_fenced_publication import fenced_publish


class FakeRepository:
    def __init__(self):
        self.head = "1"*40
        self.fence = dict(object_id="test.object", epoch=41, writer="node-A")
        self.raw = b"old"
        self.fence_raw = json.dumps(self.fence).encode()
        self.calls = 0
        self.race = None

    def transfer(self):
        self.head = "2"*40
        self.fence_raw = json.dumps(dict(self.fence, epoch=42, writer="node-B")).encode()

    def read(self, repo, suffix):
        if suffix == "/git/ref/heads/main":
            return dict(ref="refs/heads/main", object=dict(type="commit", sha=self.head))
        if suffix.startswith("/git/commits/"):
            return dict(sha=self.head, tree=dict(sha="3"*40))
        if suffix == "/git/trees/"+"3"*40:
            return dict(sha="3"*40, truncated=False, tree=[
                dict(path="fence.json", type="blob", mode="100644", sha=git_blob_sha(self.fence_raw)),
                dict(path="object.bin", type="blob", mode="100644", sha=git_blob_sha(self.raw))])
        raise AssertionError(suffix)

    def read_blob(self, repo, oid):
        raw = self.fence_raw
        if self.race == "after_fence":
            self.transfer()
        return raw

    def execute(self, query, variables):
        import base64
        self.calls += 1
        if self.race == "at_commit":
            self.transfer()
        request = variables["input"]
        if request["expectedHeadOid"] != self.head:
            return dict(errors=[dict(type="STALE_DATA", path=["createCommitOnBranch"])])
        self.raw = base64.b64decode(request["fileChanges"]["additions"][0]["contents"])
        self.head = "4"*40
        return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid=self.head))))


class PublicationTests(unittest.TestCase):
    def publish(self, repo, **overrides):
        args = dict(repository="owner/repo", branch="main", fence_path="fence.json",
                    object_path="object.bin", object_id="test.object",
                    authenticated_writer="node-A", presented=repo.fence,
                    expected_head="1"*40, previous_blob=git_blob_sha(b"old"),
                    raw=b"new", message="publish", read=repo.read,
                    read_blob=repo.read_blob, execute=repo.execute)
        args.update(overrides)
        return fenced_publish(**args)

    def test_success(self):
        repo = FakeRepository()
        self.assertEqual(self.publish(repo), ("COMMITTED", "4"*40))
        self.assertEqual(repo.raw, b"new")
        self.assertEqual(repo.calls, 1)

    def test_transfer_after_fence_read(self):
        repo = FakeRepository()
        repo.race = "after_fence"
        self.assertEqual(self.publish(repo), ("HOLD_PRECONDITION", None))
        self.assertEqual(repo.calls, 0)
        self.assertEqual(repo.raw, b"old")

    def test_transfer_at_commit(self):
        repo = FakeRepository()
        repo.race = "at_commit"
        self.assertEqual(self.publish(repo), ("CONFLICT", None))
        self.assertEqual(repo.calls, 1)
        self.assertEqual(repo.raw, b"old")

    def test_stale_and_wrong_identity(self):
        for overrides in (dict(authenticated_writer="node-B"), dict(object_id="other"),
                          dict(presented=dict(object_id="test.object", epoch=40, writer="node-A"))):
            repo = FakeRepository()
            self.assertEqual(self.publish(repo, **overrides), ("HOLD_STALE_FENCE", None))
            self.assertEqual(repo.calls, 0)

    def test_invalid_fence(self):
        for raw in (b"not json", b'{"epoch":41,"epoch":42}'):
            repo = FakeRepository()
            repo.fence_raw = raw
            self.assertEqual(self.publish(repo), ("HOLD_FENCE_UNVERIFIED", None))
            self.assertEqual(repo.calls, 0)
        repo = FakeRepository()
        self.assertEqual(self.publish(repo, read_blob=lambda *args: b"tampered"),
                         ("HOLD_FENCE_IDENTITY", None))
        self.assertEqual(repo.calls, 0)

    def test_path_and_head(self):
        repo = FakeRepository()
        self.assertEqual(self.publish(repo, object_path="fence.json"), ("HOLD_FENCE_PATH", None))
        self.assertEqual(self.publish(repo, expected_head="9"*40), ("HOLD_FENCE_PRECONDITION", None))
        self.assertEqual(repo.calls, 0)


if __name__ == "__main__":
    unittest.main()
