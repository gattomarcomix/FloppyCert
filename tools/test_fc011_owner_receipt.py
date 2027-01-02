import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import unittest
import zipfile

from fc011_owner_receipt import CHAT, deliver, HUB, WORKFLOW, publish, unpack, verify


def fixture():
    raw = Path('registry/fc011-owner-requests/FC011-QUAL-32e8cc3c-append-002.json').read_bytes()
    row = json.loads(raw)
    registry = json.loads(Path('registry/authorized_branches.json').read_bytes())
    repo = dict(full_name=HUB)
    run = dict(repository=repo, head_repository=repo, actor=dict(login='gattomarcomix'),
               id=123, head_sha='a'*40, event='push', status='completed', conclusion='success',
               run_attempt=1, head_branch='main', path=WORKFLOW,
               head_commit=dict(message='FC011 owner DEV_TEST ' + row['id']))
    jobs = [dict(name=name, run_id=123, head_sha='a'*40, run_attempt=1, status='completed',
                 conclusion='success', steps=[dict(name='Apply exact delta and build on disposable checkout',
                                                   conclusion='success')]) for name in ('synthetic','owner-build')]
    art = dict(workflow_run=run, id=1, expired=False, name='fc011-owner-receipt', digest='sha256:'+'1'*64)
    receipt = dict(request_id=row['id'], revision='a'*40, run_id='123', service='DEV_TEST',
                   build='PASS', stage='completed', publication_authorized=False,
                   request_sha256=hashlib.sha256(raw).hexdigest(), source_sha=row['sha'],
                   patch_sha256=row['patch_exec']['patch_sha256'])
    return run, jobs, art, raw, receipt, registry


class Evidence(unittest.TestCase):
    def test_delivery(self):
        result = verify(*fixture())
        self.assertFalse(result['promotion'])
        state = {}
        def call(path, body=None):
            if body:
                if state:
                    raise subprocess.CalledProcessError(1, 'gh')
                state.update(body)
            return state
        publish(result, call)
        publish(result, call)
        with self.assertRaises(ValueError):
            publish(dict(result, build='FAIL'), call)
        self.assertEqual(json.loads(base64.b64decode(state['content'])), result)

    def test_fail(self):
        args = fixture()
        args[0]['conclusion'] = args[1][1]['conclusion'] = args[1][1]['steps'][0]['conclusion'] = 'failure'
        args[4]['build'] = 'FAIL'
        self.assertEqual(verify(*args)['build'], 'FAIL')

    def test_denials(self):
        for index, key, value in [(0,'run_attempt',2),(0,'head_branch','dev'),(2,'expired',True),
                                  (4,'request_id','wrong'),(4,'source_sha','wrong'),(4,'stage','source'),
                                  (4,'publication_authorized',True),(4,'request_sha256','bad'),(4,'build','FAIL')]:
            args = fixture()
            args[index][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify(*args)

    def test_zip(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as archive:
            archive.writestr('owner-receipt.json', '{}')
        data = buf.getvalue()
        self.assertEqual(unpack(data, 'sha256:'+hashlib.sha256(data).hexdigest()), {})
        with self.assertRaises(ValueError):
            unpack(data, 'sha256:bad')

    def test_inbox_private_only(self):
        for meta in [dict(full_name=CHAT, private=False), dict(full_name=HUB, private=True)]:
            with self.assertRaises(ValueError):
                deliver(verify(*fixture()), lambda path: meta)

    def test_inbox_lost_response_replay_and_conflict(self):
        result = verify(*fixture())
        result['requester'] = 'PLAN-002.C'
        state = {}
        def call(path, body=None):
            if not path:
                return dict(full_name=CHAT, private=True)
            self.assertTrue(path.startswith('/contents/inbox/PLAN-002-C/FC011-'))
            if body is None:
                return state[path.split('?')[0]]
            self.assertNotIn('sha', body)
            state.setdefault(path, body)
            raise subprocess.TimeoutExpired('gh', 40)
        deliver(result, call)
        deliver(result, call)
        self.assertEqual(len(state), 1)
        msg = json.loads(base64.b64decode(next(iter(state.values()))['content']))
        self.assertEqual(msg['source_sha'], result['source_sha'])
        self.assertTrue(msg['logs'].endswith('/123'))
        self.assertFalse(msg['publication_authorized'])
        with self.assertRaises(ValueError):
            deliver(dict(result, build='FAIL'), call)

    def test_private_pointer_to_redacted_receipt(self):
        from fc011_private_pointer import resolve, QUEUE
        run, jobs, art, raw, receipt, registry = fixture()
        row = json.loads(raw)
        rid = 'a'*32
        row.update(id=rid, request_id=rid, state='PENDING', worker_parent='b'*40)
        row['patch_exec'].update(request_id=rid, repository=row['repository'], branch=row['branch'])
        raw = json.dumps(row, sort_keys=True, separators=(',', ':')).encode()
        digest = hashlib.sha256(raw).hexdigest()
        pointer = dict(schema_version=1, request_id=rid, private_ref=digest)
        rows = [row]
        def read(path):
            if not path:
                return dict(full_name=CHAT, private=True, fork=False)
            self.assertEqual(path, '/contents/'+QUEUE+'?ref=main')
            data = json.dumps(dict(requests=rows)).encode()
            return dict(path=QUEUE, type='file', encoding='base64', content=base64.b64encode(data).decode())
        self.assertEqual(resolve(pointer, 'b'*40, read), raw)
        run['head_commit']['message'] = 'FC011 owner DEV_TEST '+rid
        receipt.update(request_id=rid, request_sha256=digest)
        receipt.pop('source_sha')
        receipt.pop('patch_sha256')
        result = verify(run, jobs, art, raw, receipt, registry, private=True)
        self.assertEqual(result['source_sha'], row['sha'])
        with self.assertRaises(ValueError):
            verify(run, jobs, art, raw, dict(receipt, request_sha256='0'*64), registry, private=True)
        with self.assertRaises(ValueError):
            resolve(pointer, 'c'*40, read)
        rows.append(row)
        with self.assertRaises(ValueError):
            resolve(pointer, 'b'*40, read)
        rows.pop()
        row['sha'] = 'd'*40
        with self.assertRaises(ValueError):
            resolve(pointer, 'b'*40, read)
