import unittest
from fc_alignment_tree_cache import TreeCache


class TreeCacheTest(unittest.TestCase):
    def test_reuse_and_isolation(self):
        calls = []
        sha = "a" * 40
        def fetch(repo, path, token):
            calls.append((repo, path))
            return {"sha": sha, "truncated": False, "tree": []}
        cache = TreeCache(fetch)
        cache.get("A", sha, "token")["tree"].append("mutation")
        self.assertEqual(cache.get("A", sha, "token")["tree"], [])
        cache.get("B", sha, "token")
        self.assertEqual(len(calls), 2)
        self.assertEqual((cache.hits, cache.misses), (1, 2))

    def test_incomplete_not_cached(self):
        sha = "b" * 40
        cache = TreeCache(lambda *args: {"sha": sha, "truncated": True, "tree": []})
        for _ in range(2):
            with self.assertRaises(ValueError):
                cache.get("A", sha, "token")
        self.assertEqual(cache.misses, 2)
        self.assertEqual(cache.entries, {})
