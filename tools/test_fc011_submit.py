import base64
import json
import subprocess
import unittest
from fc011_submit import submit, encode, git_blob_sha, HUB, REPOSITORY, CHAT, QUEUE, PREFIX
from fc011_private_pointer import resolve


class Submit(unittest.TestCase):
    def setUp(self):
        self.parent = 'a'*40
        self.sha = 'b'*40
        self.delta = b'--- a/file.c\n+++ b/file.c\n@@ -1 +1 @@\n-int x;\n+int y;\n'
        self.files = {'file.c': b'int x;\n'}
        self.heads = [dict(name='line/1-core', commit=dict(sha=self.sha))]
        self.public = []
        self.conflict = False
        self.registry = dict(schema_version=1, reserved=[], associations=[
            dict(actor='LINE-1', repository=REPOSITORY, authorized_branches=['line/1-core','other'])])
        self.files['registry/authorized_branches.json'] = json.dumps(self.registry).encode()

    def api(self, path, body=None, method='GET'):
        if path == 'user':
            return dict(login='gattomarcomix')
        if path == 'graphql':
            data = body['variables']['input']
            self.assertEqual(data['expectedHeadOid'], self.parent)
            self.assertEqual(data['branch']['repositoryNameWithOwner'], HUB)
            if self.conflict:
                raise RuntimeError('CAS')
            change, = data['fileChanges']['additions']
            raw = base64.b64decode(change['contents'])
            self.public.append(raw)
            self.files[change['path']] = raw
            return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid='c'*40))))
        if path in ('repos/'+CHAT, 'repos/'+REPOSITORY):
            return dict(full_name=path[6:], private=True, fork=False)
        if path.endswith('/git/ref/heads/main'):
            return dict(object=dict(sha=self.parent))
        if 'branches-where-head' in path:
            return self.heads
        key = path.split('/contents/')[1].split('?')[0]
        if method == 'PUT':
            self.assertTrue(path.startswith('repos/'+CHAT+'/'))
            if key in self.files:
                self.assertEqual(body['sha'], git_blob_sha(self.files[key]))
            self.files[key] = base64.b64decode(body['content'])
            return dict(content=dict(sha=git_blob_sha(self.files[key])))
        if key in self.files:
            raw = self.files[key]
            return dict(type='file', path=key, encoding='base64', content=encode(raw), sha=git_blob_sha(raw))

    def test_submit_resolve_replay(self):
        rid = submit(self.sha, self.delta, self.api)
        pointer = json.loads(self.files[PREFIX+rid+'.json'])
        row = json.loads(resolve(pointer, self.parent, lambda p:self.api('repos/'+CHAT+p)))
        self.assertEqual(row['patch_exec']['expected_postimage'], git_blob_sha(b'int y;\n'))
        self.assertEqual(row['requester'], 'LINE-1')
        self.assertEqual(submit(self.sha, self.delta, self.api), rid)
        self.assertEqual(len(self.public), 1)
        self.assertEqual(set(pointer), {'schema_version','request_id','private_ref'})

    def lost_reply(self, path, body=None, method='GET'):
        result = self.api(path, body, method)
        if path == 'graphql':
            raise subprocess.TimeoutExpired('gh', 60)
        return result

    def test_lost_reply_confirms_without_replay(self):
        rid = submit(self.sha, self.delta, self.lost_reply)
        raw, = self.public
        self.assertEqual(json.loads(raw)['request_id'], rid)

    def test_lost_reply_conflicting_pointer(self):
        def conflict(path, body=None, method='GET'):
            try:
                return self.lost_reply(path, body, method)
            except subprocess.TimeoutExpired:
                key = PREFIX+json.loads(self.public[0])['request_id']+'.json'
                self.files[key] = b'{}'
                raise
        with self.assertRaises(ValueError):
            submit(self.sha, self.delta, conflict)
        self.assertEqual(len(self.public), 1)

    def test_head_conflict_recovery(self):
        self.conflict = True
        with self.assertRaises(RuntimeError):
            submit(self.sha, self.delta, self.api)
        self.conflict = False
        self.parent = 'd'*40
        submit(self.sha, self.delta, self.api)
        row, = json.loads(self.files[QUEUE])['requests']
        self.assertEqual(row['worker_parent'], self.parent)
        self.assertEqual(len(self.public), 1)

    def test_ambiguous(self):
        self.heads.append(dict(name='other', commit=dict(sha=self.sha)))
        with self.assertRaises(ValueError):
            submit(self.sha, self.delta, self.api)
        self.assertNotIn(QUEUE, self.files)
