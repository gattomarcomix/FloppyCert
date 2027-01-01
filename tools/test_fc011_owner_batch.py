import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fc011_approval_provider import permits_patch
from fc011_owner_batch import proposal
from fc011_remote_exec import patch_poll_filter, REGISTRY
from fc011_patch_g3 import INDEX, PIN, verify_pin


class OwnerBatch(unittest.TestCase):
    def setUp(self):
        self.m = dict(repository='gattomarcomix/FloppyCert', branch='main',
                      publication_authorized=False, patch_version=2,
                      path='tools/test_fc_alignment_guard.py')
        self.row = dict(id='one', patch_exec=self.m, state='PENDING',
                        service='DEV_TEST', test='patch_exec_alignment_fixture')
        self.empty = b'{"schema_version":1,"approvals":[]}'
        self.expiry = '2099-01-01T00:00:00Z'

    def batch(self, ids, initial=None):
        def read(path):
            return (initial or self.empty) if path == INDEX else json.dumps(self.m).encode()
        with patch('fc011_owner_batch.scope_for', side_effect=lambda rid,*_: dict(request_id=rid,candidate='b'*40,manifest_path='m')):
            return proposal(ids, self.expiry, 'a'*40, read, lambda *args: None)

    def test_batch(self):
        raw = self.batch(['two','one'])
        self.assertEqual(raw, self.batch(['one','two']))
        for ids in ([], ['one','one']):
            with self.assertRaises(ValueError):
                self.batch(ids)
        with self.assertRaises(ValueError):
            self.batch(['three'],raw)
        self.expiry = '2000-01-01T00:00:00Z'
        with self.assertRaises(ValueError):
            self.batch(['one'])

    def test_boundary(self):
        entry = json.loads(self.batch(['one']))['approvals'][0]
        self.assertTrue(permits_patch(entry,self.row))
        self.assertFalse(permits_patch(dict(entry,revoked=True),self.row))
        for change in (dict(path='tools/fc_alignment_guard.py'),dict(branch='dev'),
                       dict(publication_authorized=True),dict(patch_version=2.0),
                       dict(repository='gattomarcomix/FloppyCert-A')):
            self.assertFalse(permits_patch(entry,dict(self.row,patch_exec=dict(self.m,**change))))
        self.assertTrue(permits_patch(dict(entry,authority='LINE 0',decision='APPROVED'),self.row))

    def test_filter_and_live_pin(self):
        raw = self.batch(['one'])
        env = {PIN:hashlib.sha256(raw).hexdigest(),'FC011_PIN_READ_TOKEN':'fixture',
               'GITHUB_REPOSITORY':self.m['repository']}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for path,data in ((INDEX,raw),(REGISTRY,json.dumps(dict(requests=[self.row,dict(self.row,id='other')])).encode())):
                (root/path).parent.mkdir(exist_ok=True)
                (root/path).write_bytes(data)
            self.assertEqual(patch_poll_filter(root,{}),(set(),'WAIT_LIVE_PIN'))
            self.assertEqual(patch_poll_filter(root,env),({'one'},'VERIFY_LIVE'))
            with self.assertRaises(ValueError):
                verify_pin(lambda *a:dict(name=PIN,value='0'*64),env,raw)
            self.assertEqual(verify_pin(lambda *a:dict(name=PIN,value=env[PIN]),env,raw),env[PIN])
            (root/INDEX).write_bytes(self.empty)
            self.assertEqual(patch_poll_filter(root,env),(set(),'WAIT_APPROVAL'))
