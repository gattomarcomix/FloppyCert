import json
import unittest
from pathlib import Path
from fc011_production_scope import validate_scope, REPOSITORY

class ProductionScopeTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((Path(__file__).resolve().parents[1] / "registry/authorized_branches.json").read_text())

    def test_registered_branches(self):
        for row in self.registry["associations"]:
            if row["repository"] == REPOSITORY:
                for branch in row["authorized_branches"]:
                    self.assertTrue(validate_scope(row["actor"], REPOSITORY, branch, self.registry))

    def test_cross_actor(self):
        self.assertFalse(validate_scope("LINE-1", REPOSITORY, "line/2-bytecode", self.registry))

    def test_reserved_even_if_listed(self):
        self.registry["associations"][1]["authorized_branches"].extend(["main", "integration", "master"])
        for branch in ("main", "integration", "master"):
            self.assertFalse(validate_scope("LINE-1", REPOSITORY, branch, self.registry))

    def test_wrong_repository(self):
        self.assertFalse(validate_scope("LINE-1", "gattomarcomix/FloppyCert", "line/1-core", self.registry))

    def test_duplicate_association(self):
        self.registry["associations"].append(self.registry["associations"][1])
        self.assertFalse(validate_scope("LINE-1", REPOSITORY, "line/1-core", self.registry))

    def test_unknown_actor(self):
        self.assertFalse(validate_scope("LINE-99", REPOSITORY, "line/1-core", self.registry))

if __name__ == "__main__":
    unittest.main()
