"""PATCH_EXEC idle ticks must not query GitHub or confer dispatch authority."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import fc011_remote_exec as worker
from fc011_patch_g3 import INDEX, PIN


class IdlePatchPoll(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = {'FC011_QUEUE_SCOPE':'patch','FC011_PIN_READ_TOKEN':'test-only'}
        self.row = dict(id='test-1', service='DEV_TEST', state='PENDING',
                        test='patch_exec_alignment_fixture',
                        patch_exec=dict(repository='gattomarcomix/FloppyCert',branch='main'))
        self.write(worker.REGISTRY, dict(requests=[self.row]))
        self.record = dict(authority='LINE 0', decision='APPROVED', revoked=False,
                           scope=dict(request_id=self.row['id']))

    def write(self, name, data):
        file = self.root/name
        file.parent.mkdir(exist_ok=True)
        raw = json.dumps(data).encode()
        file.write_bytes(raw)
        if name == INDEX:
            self.env[PIN] = hashlib.sha256(raw).hexdigest()

    def tick(self, active=False):
        with patch.dict(os.environ,self.env,clear=True), \
             patch.object(worker,'__file__',str(self.root/'tools/worker.py')), \
             patch.object(worker,'remote',return_value=({'requests':[self.row]},'blob')) as read, \
             patch.object(worker,'patch_g3_context',side_effect=ValueError('G3_PIN_DRIFT')) as live, \
             patch.object(worker,'dispatch') as send, patch.object(worker,'api') as api:
            worker.process()
            self.assertEqual(read.call_count,int(active))
            self.assertEqual(live.call_count,int(active))
            api.assert_not_called()
            send.assert_not_called()

    def test_idle_without_index(self):
        self.write(worker.REGISTRY,dict(requests=[]))
        self.tick()

    def test_wait_without_network(self):
        for entries in ([],[dict(self.record,revoked=True)],[dict(self.record,decision='HOLD')],
                        [dict(self.record,scope=dict(request_id='other'))]):
            self.write(INDEX,dict(schema_version=1,approvals=entries))
            self.tick()

    def test_local_match_cannot_bypass_live_pin(self):
        self.write(INDEX,dict(schema_version=1,approvals=[self.record]))
        self.tick(True)
        self.env[PIN]='0'*64
        self.tick()
        self.env.pop(PIN)
        self.tick()

    def test_resume_reconciliation_after_dispatch(self):
        self.row['dispatched_at']='2026-12-31T12:00:00Z'
        self.write(worker.REGISTRY,dict(requests=[self.row]))
        self.write(INDEX,dict(schema_version=1,approvals=[self.record]))
        self.tick(True)
