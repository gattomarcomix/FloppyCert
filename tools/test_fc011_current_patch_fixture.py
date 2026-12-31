"""Offline worker regression with isolated Git history and a synthetic queue."""
import base64, difflib, hashlib, json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from fc011_patch_worker import execute
from fc011_patch_contract import PATH, SELECTOR, public_fixture, build_delta, verified_image
from fc_blob_identity import git_blob_sha


class CurrentPatchFixture(unittest.TestCase):
    def test_apply_test_receipt_restore(self):
        self.exercise(False)

    @unittest.skipUnless(os.environ.get("GITHUB_EVENT_NAME") in ("push", "workflow_dispatch") and shutil.which("docker"),
                         "Docker integration on push and manual regression")
    def test_isolated_public_delta(self):
        self.exercise(True)

    def test_multiple_hunks_and_rejections(self):
        before = b'first\n'+b'middle\n'*10+b'last\n'
        after = b'new\nmore\n'+b'middle\n'*10
        m = build_delta('tools/fc_alignment_guard.py', before, after)
        self.assertEqual(verified_image(m, before), after)
        for changes in (dict(path='../other'), dict(path='tools/fc_alignment_other.py'),
                        dict(patch_version=True), dict(publication_authorized=True),
                        dict(expected_postimage='0'*40), dict(patch_sha256='0'*64)):
            with self.assertRaises(ValueError):
                verified_image(dict(m, **changes), before)
        with self.assertRaises(ValueError):
            verified_image(m, b'changed\n')
        raw = base64.b64decode(m['patch_base64']) + b'--- a/other\n+++ b/other\n'
        with self.assertRaises(ValueError):
            verified_image(dict(m, patch_base64=base64.b64encode(raw).decode(), patch_size=len(raw),
                                patch_sha256=hashlib.sha256(raw).hexdigest()), before)

    def exercise(self, v2):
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

            if v2:
                for path in ('config/fc_fleet.json','tools/fc_federated_identity.py','tools/fc_registry.py',
                             'tools/fc_generation.py','tools/fc_generation_record.py','tools/fc_writer_fence.py',
                             'tools/fc_sync_event.py'):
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
            if v2:
                target = 'tools/fc_alignment_guard.py'
                original = (root/target).read_bytes()
                changed = original.replace(b'raise ValueError("ALIGNMENT_NONLOCAL_TARGET")',
                                           b"raise ValueError('ALIGNMENT_NONLOCAL_TARGET')")
                m.update(build_delta(target, original, changed))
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
