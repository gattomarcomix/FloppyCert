import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import federated_poller


class FairPollerOrderTests(unittest.TestCase):
    def setUp(self):
        self.branches = [
            {'name': name}
            for name in (
                'ci/group-a-core-executors',
                'ci/group-b-platform-native',
                'ci/group-c-abi-ffi',
                'ci/plan002-common-base',
                'line/0-ci001-fcpi-intake',
                'line/2-bytecode',
                'line/3-runtime',
                'line/4-linear',
                'line/5-posix',
                'line/6-winapi',
            )
        ]

    def test_rotating_dispatch_windows_cover_every_branch(self):
        seen = set()
        for run_number in range(len(self.branches)):
            order = federated_poller.fair_order(self.branches, run_number)
            names = [branch['name'] for branch in order]
            self.assertEqual(len(names), len(set(names)))
            seen.update(names[:federated_poller.MAX_NEW])
        self.assertEqual(seen, {branch['name'] for branch in self.branches})

    def test_same_run_number_is_deterministic(self):
        first = federated_poller.fair_order(self.branches, 7)
        second = federated_poller.fair_order(self.branches, 7)
        self.assertEqual(first, second)


if __name__ == '__main__':
    unittest.main()
