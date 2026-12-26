import unittest
from fc_blob_identity import git_blob_sha
from fc_sync_evidence import decide_verified_content


class EvidenceTests(unittest.TestCase):
    def decide(self, strategy, old=b"abc", new=b"abcd", previous=1,
               candidate=2, **overrides):
        policy = dict(schema_version=1, object_id="test.object",
                      strategy=strategy, authority="test.authority",
                      visibility="PRIVATE", freshness_seconds=60)
        args = dict(previous_blob=git_blob_sha(old) if isinstance(old, bytes) else None,
                    candidate_blob=git_blob_sha(new) if isinstance(new, bytes) else None,
                    authority_verified=True, freshness_verified=True)
        args.update(overrides)
        return decide_verified_content(policy, previous, candidate, old, new, **args)

    def test_strategy_matrix(self):
        for strategy, expected in (("AUTHORITATIVE", "ADVANCE"),
                                   ("MERGEABLE", "MERGE_REQUIRED"),
                                   ("APPEND_ONLY", "ADVANCE"),
                                   ("EXCLUSIVE", "HOLD")):
            with self.subTest(strategy=strategy):
                self.assertEqual(self.decide(strategy), expected)

    def test_tampered_content(self):
        for strategy in ("AUTHORITATIVE", "MERGEABLE", "APPEND_ONLY", "EXCLUSIVE"):
            for field in ("previous_blob", "candidate_blob"):
                for bad in (None, "0"*40, git_blob_sha(b"altered")):
                    with self.subTest(strategy=strategy, field=field, bad=bad):
                        self.assertEqual(self.decide(strategy, **{field: bad}), "HOLD")

    def test_missing_bytes(self):
        for bad in (None, "abc", bytearray(b"abc")):
            self.assertEqual(self.decide("AUTHORITATIVE", old=bad), "HOLD")
            self.assertEqual(self.decide("AUTHORITATIVE", new=bad), "HOLD")

    def test_prefix(self):
        for new in (b"ab", b"xabc", b"abX", b""):
            self.assertEqual(self.decide("APPEND_ONLY", new=new), "CONFLICT")
        self.assertEqual(self.decide("APPEND_ONLY", old=b"", new=b"x"), "ADVANCE")
        self.assertEqual(self.decide("APPEND_ONLY", new=b"abc"), "ADVANCE")

    def test_generation(self):
        for strategy in ("AUTHORITATIVE", "MERGEABLE", "APPEND_ONLY", "EXCLUSIVE"):
            self.assertEqual(self.decide(strategy, candidate=0), "ROLLBACK")
            self.assertEqual(self.decide(strategy, candidate=1), "CONFLICT")
            self.assertEqual(self.decide(strategy, candidate=1, new=b"abc"), "UNCHANGED")

    def test_attestations(self):
        for field in ("authority_verified", "freshness_verified"):
            for bad in (False, None, 1, "true"):
                self.assertEqual(self.decide("AUTHORITATIVE", **{field: bad}), "HOLD")

    def test_exclusive_identical_advance(self):
        self.assertEqual(self.decide("EXCLUSIVE", new=b"abc"), "HOLD")


if __name__ == "__main__":
    unittest.main()
