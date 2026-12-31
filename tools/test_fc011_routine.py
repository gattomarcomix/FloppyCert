import unittest
from fc011_routine import HUB, PATH, REG, ROOT, SELECTOR, canonical, derive, match
from fc_blob_identity import git_blob_sha


class Routine(unittest.TestCase):
    def setUp(self):
        src = b'with self.assertRaisesRegex(ValueError, "NONLOCAL_TARGET"):\n    pass\n'
        self.image, self.delta = derive(src)
        self.registry = (ROOT/REG).read_bytes()
        actor = 'FLOPPYCERT-ALIGNMENT'
        m = dict(self.delta, actor=actor, repository=HUB, branch='main',
                 registry_blob=git_blob_sha(self.registry), request_id='example', expected_head='a'*40)
        self.row = dict(id='example', request_id='example', requester=actor, state='PENDING',
                        repository=HUB, branch='main', service='DEV_TEST', test=SELECTOR,
                        sha='a'*40, patch_exec=m)
        self.raw = canonical(m)

    def test_exact(self):
        self.assertEqual(len(match(self.row,self.raw,self.registry,self.delta)),64)
        self.assertIsNone(derive(self.image)[1])

    def test_deny(self):
        for change in (dict(state='SUSPENDED'),dict(dispatched_at='x'),dict(run_id=1),
                       dict(sha='b'*40),dict(branch='other'),dict(requester='unknown')):
            with self.assertRaises(ValueError):
                match(dict(self.row,**change),self.raw,self.registry,self.delta)
        for change in (dict(publication_authorized=True),dict(path='tools/other.py'),
                       dict(patch_sha256='0'*64),dict(command='unexpected')):
            m = dict(self.row['patch_exec'], **change)
            with self.assertRaises(ValueError):
                match(dict(self.row,patch_exec=m),canonical(m),self.registry,self.delta)
