"""Candidate per-tick immutable Git tree cache; no production wiring."""
import copy
import re

SHA = re.compile(r"[0-9a-f]{40}")


class TreeCache:
    def __init__(self, fetch):
        self.fetch = fetch
        self.entries = {}
        self.hits = 0
        self.misses = 0

    def get(self, repo, sha, token):
        if not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise ValueError("ALIGNMENT_INVALID_TREE_SHA")
        # Keep repository boundaries: a cached tree must not bypass access checks.
        key = (repo, sha)
        if key in self.entries:
            self.hits += 1
            return copy.deepcopy(self.entries[key])
        self.misses += 1
        result = self.fetch(repo, "/git/trees/" + sha, token)
        if (not isinstance(result, dict) or result.get("sha") != sha
                or result.get("truncated") is not False
                or not isinstance(result.get("tree"), list)):
            raise ValueError("ALIGNMENT_INCOMPLETE_TREE:" + repo)
        self.entries[key] = copy.deepcopy(result)
        return copy.deepcopy(result)
