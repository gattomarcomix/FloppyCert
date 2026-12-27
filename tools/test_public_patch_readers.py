"""Offline checks for the public FC011 fixture and read-only Actions metadata."""
import base64
import difflib
import hashlib
import json
from pathlib import Path
import unittest

from fc_blob_identity import git_blob_sha
from fc011_patch_authenticated_read import HUB, bind_authenticated_readers, evidence_readers
from fc011_patch_contract import PATH, SELECTOR, public_fixture, resolve

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = 'fc011-devtest.yml'


class PublicFixtureTests(unittest.TestCase):
    def test_exact_public_delta(self):
        original = (ROOT / PATH).read_bytes()
        lines = original.decode().splitlines(True)
        start = lines.index('        reader, writer = guard.local_remote_adapters(repo, "token",\n')
        end = lines.index('                "fc_remote_cas.remote_file_transaction") as transact:\n', start)
        moved = ['    ' + line for line in lines[start:start+2]]
        result = lines[:start] + lines[start+2:end+1] + moved + lines[end+1:]
        delta = ''.join(difflib.unified_diff(lines, result, 'a/'+PATH, 'b/'+PATH)).encode()
        registry = (ROOT / 'registry/authorized_branches.json').read_bytes()
        manifest = dict(path=PATH, publication_authorized=False, preimage=git_blob_sha(original),
                        expected_postimage=git_blob_sha(''.join(result).encode()), repository=HUB,
                        branch='main', actor='FLOPPYCERT-ALIGNMENT', expected_head='a'*40,
                        registry_blob=git_blob_sha(registry), patch_size=len(delta),
                        patch_base64=base64.b64encode(delta).decode(),
                        patch_sha256=hashlib.sha256(delta).hexdigest())
        row = dict(sha=manifest['expected_head'], patch_exec=manifest)
        self.assertEqual(resolve(row, SELECTOR, HUB, json.loads(registry)), delta)
        public_fixture(manifest, original)
        for change in (dict(publication_authorized=True), dict(path='other'),
                       dict(patch_base64='YQ=='), dict(expected_postimage='b'*40)):
            with self.subTest(field=next(iter(change))), self.assertRaises(ValueError):
                public_fixture(dict(manifest, **change), original)


class PublicReaderTests(unittest.TestCase):
    def test_local_get_and_blob(self):
        data = b'public fixture'
        oid = git_blob_sha(data)
        calls = []
        def api(method, path, token):
            calls.append((method, path))
            return dict(sha=oid, encoding='base64', content=base64.b64encode(data).decode())
        read, blob = bind_authenticated_readers(api=api, checked=lambda x:x,
                                               root='/repos/'+HUB, token='offline')
        self.assertEqual(blob(HUB, oid), data)
        self.assertEqual(calls, [('GET', '/repos/'+HUB+'/git/blobs/'+oid)])
        for node, suffix in ((HUB+'-A','/actions'), (HUB,'//other'), (HUB,'/../other')):
            with self.assertRaises(ValueError):
                read(node, suffix)
        self.assertEqual(len(calls), 1)
        with self.assertRaises(ValueError):
            blob(HUB, 'a'*40)

    def test_complete_pages_and_job_revision(self):
        reply = dict(total_count=1, workflow_runs=[dict(id=12)], jobs=[dict(head_sha='a'*40)])
        page, jobs = evidence_readers(lambda node, path: reply, 'a'*40)
        self.assertEqual(page(HUB, WORKFLOW, None), ([dict(id=12)], None))
        self.assertEqual(jobs(HUB, WORKFLOW, 12, 1), reply['jobs'])
        with self.assertRaises(ValueError):
            jobs(HUB, WORKFLOW, 12, 2)
        reply['jobs'][0]['head_sha'] = 'b'*40
        with self.assertRaises(ValueError):
            jobs(HUB, WORKFLOW, 12, 1)
        reply['total_count'] = 2
        with self.assertRaises(ValueError):
            page(HUB, WORKFLOW, None)
