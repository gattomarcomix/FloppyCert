"""Offline worker regression with isolated Git history and a synthetic queue."""
import base64, difflib, hashlib, json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from fc011_patch_worker import execute
from fc011_patch_contract import PATH, SELECTOR, public_fixture
from fc_blob_identity import git_blob_sha


class CurrentPatchFixture(unittest.TestCase):
    def test_apply_test_receipt_restore(self):
        src = Path(__file__).resolve().parents[1]
        node = 'gattomarcomix/FloppyCert'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'candidate'
            trusted = Path(tmp) / 'workflow'
            receipt = Path(tmp) / 'receipt.json'
            reg = 'registry/authorized_branches.json'
            for path in (reg, PATH, 'tools/fc_alignment_guard.py', 'tools/fc_blob_identity.py',
                         'tools/fc_blob_acquisition.py', 'tools/fc_remote_cas.py'):
                (root/path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src/path, root/path)

            def git(*args):
                return subprocess.check_output(['git', '-c', 'user.name=FC011 test',
                    '-c', 'user.email=test@example.invalid', *args], cwd=root).decode().strip()

            git('init', '-q', '-b', 'main')
            git('add', '.')
            git('commit', '-qm', 'candidate')
            head = git('rev-parse', 'HEAD')
            before = (root/PATH).read_bytes()
            after = before.replace(b'"NONLOCAL_TARGET"', b'"^ALIGNMENT_NONLOCAL_TARGET$"')
            raw = b''.join(difflib.diff_bytes(difflib.unified_diff, before.splitlines(True),
                after.splitlines(True), b'a/'+PATH.encode(), b'b/'+PATH.encode()))
            m = dict(repository=node, branch='main', actor='FLOPPYCERT-ALIGNMENT',
                publication_authorized=False, path=PATH, expected_head=head,
                registry_blob=git_blob_sha((root/reg).read_bytes()), preimage=git_blob_sha(before),
                expected_postimage=git_blob_sha(after), patch_base64=base64.b64encode(raw).decode(),
                patch_size=len(raw), patch_sha256=hashlib.sha256(raw).hexdigest())
            with self.assertRaises(ValueError):
                public_fixture(dict(m, publication_authorized=True), before)
            row = dict(id='offline-fixture', sha=head, test=SELECTOR, patch_exec=m)
            queue = 'registry/fc011_requests.json'
            (root/queue).write_text(json.dumps(dict(requests=[row])))
            git('add', queue)
            git('commit', '-qm', 'synthetic request')
            live = git('rev-parse', 'HEAD')
            git('worktree', 'add', '-q', '--detach', str(trusted), live)
            git('checkout', '-q', '--detach', head)
            with patch.dict(os.environ, GITHUB_RUN_ID='1', GITHUB_RUN_ATTEMPT='1', GITHUB_JOB='dev-test'):
                result = execute(row, SELECTOR, node, root, live, receipt, workflow_root=trusted,
                                 workflow_sha=live, request_revision=live)
            self.assertEqual(result, json.loads(receipt.read_text()))
            self.assertTrue(result['passed'])
            self.assertFalse(result['publication_authorized'])
            self.assertFalse(result['westa_attested'])
            self.assertEqual(git('status', '--porcelain'), '')
            self.assertEqual((root/PATH).read_bytes(), before)
