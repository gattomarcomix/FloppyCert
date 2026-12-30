"""Offline alignment guard regressions."""
import unittest
import fc_alignment_guard as guard


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        self.policy = {"schema_version": 1, "branch": "main",
                       "repositories": list(guard.REPOS),
                       "common": ["tools/shared.py"],
                       "observed_variants": {"tools/variant.py":
                           {r: r for r in guard.REPOS}}}
        self.files = {r: {"tools/shared.py": "same",
                          "tools/variant.py": r,
                          "config/alignment_guard.json": "policy",
                          "tools/fc_alignment_guard.py": "guard"}
                      for r in guard.REPOS}

    def test_match(self):
        self.assertEqual(guard.audit(self.policy, self.files), [])

    def test_missing_common(self):
        del self.files[guard.REPOS[1]]["tools/shared.py"]
        self.assertEqual(guard.audit(self.policy, self.files)[0]["kind"], "COMMON_DRIFT")

    def test_variant_drift(self):
        self.files[guard.REPOS[2]]["tools/variant.py"] = "changed"
        self.assertEqual(guard.audit(self.policy, self.files)[0]["kind"], "VARIANT_DRIFT")

    def test_unclassified(self):
        for files in self.files.values():
            files["tools/new.py"] = "new"
        self.assertEqual(guard.audit(self.policy, self.files)[0]["kind"], "UNCLASSIFIED_SHARED")

    def test_unclassified_partial_deployment(self):
        path = "tools/new.py"
        for count in range(1, len(guard.REPOS)):
            with self.subTest(count=count):
                files = {r: dict(v) for r, v in self.files.items()}
                for r in guard.REPOS[:count]:
                    files[r][path] = "new"
                self.assertEqual(guard.audit(self.policy, files), [
                    {"path": path, "kind": "UNCLASSIFIED_SHARED",
                     "actual": {r: files[r].get(path) for r in guard.REPOS}}])


class ReconciliationTests(unittest.TestCase):
    def test_authorized_minority_and_missing_target(self):
        approved = "a"*40
        path = "config/shared.json"
        files = {r: {path: "b"*40} for r in guard.REPOS}
        files[guard.REPOS[2]][path] = approved
        del files[guard.REPOS[3]][path]
        self.assertEqual(guard.reconciliation_plan(files, {path: approved}), [
            {"path": path, "expected": approved, "sources": [guard.REPOS[2]],
             "targets": [guard.REPOS[0], guard.REPOS[1], guard.REPOS[3]], "status": "READY"}])
        self.assertEqual(guard.reconciliation_plan(files, {path: "c"*40})[0]["status"],
                         "HOLD_NO_APPROVED_SOURCE")

    def test_idempotent_and_invalid(self):
        path, approved = "config/shared.json", "a"*40
        files = {r: {path: approved} for r in guard.REPOS}
        self.assertEqual(guard.reconciliation_plan(files, {path: approved}), [])
        with self.assertRaises(ValueError):
            guard.reconciliation_plan(files, {path: "main"})
        del files[guard.REPOS[0]]
        with self.assertRaises(ValueError):
            guard.reconciliation_plan(files, {path: approved})


class BlobAcquisitionTests(unittest.TestCase):
    def test_verified_fallback(self):
        import hashlib
        import base64
        raw = b"shared data\n"
        sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        valid = dict(sha=sha, encoding="base64", size=len(raw),
                     content=base64.b64encode(raw).decode())
        calls = []
        def fetch(repo, suffix, token):
            calls.append(repo)
            if repo == guard.REPOS[0]:
                raise OSError("offline")
            if repo == guard.REPOS[1]:
                return dict(valid, content=base64.b64encode(b"x"*len(raw)).decode())
            return valid
        self.assertEqual(guard.acquire_approved_blob("config/shared.json", sha, guard.REPOS, "", fetch), raw)
        self.assertEqual(calls, list(guard.REPOS[:3]))
        with self.assertRaises(ValueError):
            guard.acquire_approved_blob("config/shared.json", sha, guard.REPOS[:2], "", fetch)
        with self.assertRaises(ValueError):
            guard.acquire_approved_blob("../shared.json", sha, guard.REPOS, "", fetch)


class AtomicApplicationTests(unittest.TestCase):
    def test_conditional_application(self):
        import hashlib
        from unittest.mock import Mock
        raw = b"approved"
        expected = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        head, previous = "a"*40, "b"*40
        repo, path = guard.REPOS[0], "config/shared.json"
        writer = Mock(return_value=True)
        reader = Mock(side_effect=[(head, previous), ("c"*40, expected)])
        self.assertEqual(guard.apply_verified_blob(repo,path,expected,previous,raw,reader,writer), "ALIGNED")
        writer.assert_called_once_with(repo,path,head,previous,raw)
        for current, status in [(expected,"ALREADY_ALIGNED"),("d"*40,"HOLD_CONCURRENT_CHANGE")]:
            writer.reset_mock()
            self.assertEqual(guard.apply_verified_blob(repo,path,expected,previous,raw,Mock(return_value=(head,current)),writer),status)
            writer.assert_not_called()
        self.assertEqual(guard.apply_verified_blob(repo,path,expected,previous,raw,Mock(return_value=(head,previous)),Mock(return_value=False)), "HOLD_CONCURRENT_CHANGE")
        self.assertEqual(guard.apply_verified_blob(repo,path,expected,previous,raw,Mock(return_value=(head,previous)),Mock(return_value=True)), "HOLD_POSTFLIGHT_DRIFT")
        with self.assertRaises(ValueError):
            guard.apply_verified_blob(repo,path,expected,previous,b"tampered",reader,writer)


class ReconciliationCycleTests(unittest.TestCase):
    def test_single_acquisition_multiple_targets(self):
        import hashlib
        from unittest.mock import Mock, patch
        raw = b"approved"
        expected = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        path = "config/shared.json"
        files = {r: {path: "b"*40} for r in guard.REPOS}
        files[guard.REPOS[2]][path] = expected
        with patch.object(guard, "acquire_approved_blob", return_value=raw) as acquire, patch.object(guard, "apply_verified_blob", return_value="ALIGNED") as apply:
            result = guard.reconcile_approved(files, {path: expected}, "", Mock(), Mock())
            self.assertEqual(acquire.call_count, 1)
            self.assertEqual(apply.call_count, 3)
            self.assertEqual([r["status"] for r in result], ["ALIGNED"]*3)
            self.assertEqual(guard.reconcile_approved(files, {path: "c"*40}, "", Mock(), Mock())[0]["status"], "HOLD_NO_APPROVED_SOURCE")
            self.assertEqual(apply.call_count, 3)



class StreamingFallbackTests(unittest.TestCase):
    def test_fallback_without_central_node(self):
        from unittest.mock import Mock, call
        from fc_blob_acquisition import acquire_verified_bytes
        raw = b"approved"
        expected = guard.git_blob_sha(raw)
        staged = acquire_verified_bytes(iter((raw,)), expected, len(raw))
        fetch = Mock(side_effect=[OSError("offline"), ValueError("corrupt"), staged])
        sources = [guard.REPOS[1], guard.REPOS[1], guard.REPOS[2], guard.REPOS[3]]
        try:
            with guard.acquire_approved_stream("config/shared.json", expected, len(raw), sources, "test-token", fetch) as result:
                self.assertIs(result, staged)
                self.assertEqual(result.read(), raw)
            self.assertTrue(staged.closed)
            self.assertEqual(fetch.call_args_list, [
                call("gattomarcomix/" + repo, expected, len(raw), "test-token")
                for repo in guard.REPOS[1:]])
        finally:
            staged.close()

    def test_all_sources_fail_without_json_fallback(self):
        from unittest.mock import Mock, patch
        fetch = Mock(side_effect=ValueError("invalid blob"))
        with patch.object(guard, "api") as legacy:
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_NO_VERIFIED_BLOB"):
                guard.acquire_approved_stream("config/shared.json", "a"*40, 10, guard.REPOS, "test-token", fetch)
            self.assertEqual(fetch.call_count, 4)
            legacy.assert_not_called()

    def test_invalid_metadata_before_fetch(self):
        from unittest.mock import Mock
        valid = ("config/shared.json", "a"*40, 10, guard.REPOS, "test-token")
        for index, value in [(0, "config/../secret"), (1, "main"), (2, True),
                             (2, -1), (3, []), (3, ["unknown"])]:
            args = list(valid)
            args[index] = value
            fetch = Mock()
            with self.subTest(index=index, value=value):
                with self.assertRaises(ValueError):
                    guard.acquire_approved_stream(*args, fetch=fetch)
                fetch.assert_not_called()


class AuditedReconciliationTests(AlignmentTests):
    def test_only_approved_common_drift(self):
        from unittest.mock import Mock, patch
        path = "tools/shared.py"
        self.files[guard.REPOS[0]][path] = "a"*40
        self.files[guard.REPOS[1]]["tools/unknown.py"] = "b"*40
        reader, writer = Mock(), Mock()
        with patch.object(guard, "reconcile_approved", return_value=[]) as run:
            with self.assertRaisesRegex(ValueError, "APPROVAL_REQUIRED"):
                guard.reconcile_audited(self.policy, self.files, {}, "", reader, writer)
            with self.assertRaisesRegex(ValueError, "UNCLASSIFIED_APPROVAL"):
                guard.reconcile_audited(self.policy, self.files,
                    {"tools/unknown.py": "b"*40}, "", reader, writer,
                    approval_verified=True)
            run.assert_not_called()
            self.assertEqual(guard.reconcile_audited(self.policy, self.files,
                {}, "", reader, writer, approval_verified=True),
                [{"path": path, "status": "HOLD_NO_APPROVAL"}])
            guard.reconcile_audited(self.policy, self.files,
                {path: "a"*40}, "", reader, writer, approval_verified=True)
            run.assert_called_with(self.files, {path: "a"*40}, "",
                                   reader, writer, None)

    def test_unanimous_stale_replicas_hold(self):
        from unittest.mock import Mock
        path = "tools/shared.py"
        for files in self.files.values():
            files[path] = "b"*40
        reader, writer = Mock(), Mock()
        self.assertEqual(guard.reconcile_audited(self.policy, self.files,
            {path: "a"*40}, "", reader, writer, approval_verified=True),
            [{"path": path, "status": "HOLD_NO_APPROVED_SOURCE"}])
        reader.assert_not_called()
        writer.assert_not_called()
        with self.assertRaisesRegex(ValueError, "INVALID_APPROVED_BLOB"):
            guard.reconcile_audited(self.policy, self.files,
                {path: "invalid"}, "", reader, writer, approval_verified=True)



class ApprovedManifestTests(unittest.TestCase):
    def test_manifest_authority_and_exact_blob(self):
        import base64
        import json
        from unittest.mock import Mock
        blobs = {"tools/shared.py": "a"*40}
        raw = json.dumps({"schema_version": 1, "blobs": blobs}).encode()
        oid = guard.git_blob_sha(raw)
        fetch = Mock(return_value=dict(sha=oid, encoding="base64",
                    size=len(raw), content=base64.b64encode(raw).decode()))
        with self.assertRaisesRegex(ValueError, "APPROVAL_REQUIRED"):
            guard.read_approved_manifest(oid, guard.REPOS, "", fetch=fetch)
        fetch.assert_not_called()
        self.assertEqual(guard.read_approved_manifest(oid, guard.REPOS, "",
            authority_verified=True, fetch=fetch), blobs)
        with self.assertRaises(ValueError):
            guard.read_approved_manifest("b"*40, guard.REPOS, "",
                authority_verified=True, fetch=fetch)

    def test_invalid_manifest(self):
        from unittest.mock import patch
        for raw in (b'{"schema_version":1,"blobs":{},"blobs":{}}',
                    b'{"schema_version":true,"blobs":{}}',
                    b'{"schema_version":1,"blobs":{"../x":"bad"}}'):
            with self.subTest(raw=raw), patch.object(guard, "acquire_approved_blob", return_value=raw):
                with self.assertRaises(ValueError):
                    guard.read_approved_manifest("a"*40, guard.REPOS, "",
                                                 authority_verified=True)


class LocalManifestTests(AlignmentTests):
    def test_only_local_replica_written(self):
        import base64
        import json
        from unittest.mock import Mock
        raw = b"approved"
        oid = guard.git_blob_sha(raw)
        path = "tools/shared.py"
        self.files[guard.REPOS[2]][path] = oid
        manifest = json.dumps({"schema_version": 1, "blobs": {path: oid}}).encode()
        mid = guard.git_blob_sha(manifest)
        def fetch(repo, suffix, token):
            data = manifest if suffix.endswith(mid) else raw
            return dict(sha=guard.git_blob_sha(data), encoding="base64",
                        size=len(data), content=base64.b64encode(data).decode())
        local = guard.REPOS[1]
        reader = Mock(side_effect=[("a"*40, "same"), ("b"*40, oid)])
        writer = Mock(return_value=True)
        self.assertEqual(guard.reconcile_local_manifest(local, self.policy,
            self.files, mid, "", reader, writer, fetch, authority_verified=True),
            [{"path": path, "repo": local, "status": "ALIGNED"}])
        writer.assert_called_once_with(local, path, "a"*40, "same", raw)


class ManifestConstructionTests(AlignmentTests):
    def test_deterministic_merge_and_authority(self):
        import json
        p, q = "tools/shared.py", "tools/fc_alignment_guard.py"
        previous, changes = {p: "a"*40, q: "b"*40}, {p: "c"*40}
        with self.assertRaisesRegex(ValueError, "APPROVAL_REQUIRED"):
            guard.build_approved_manifest(self.policy, previous, changes)
        raw = guard.build_approved_manifest(self.policy, previous, changes,
                                            authority_verified=True)
        self.assertEqual(json.loads(raw)["blobs"], {p: "c"*40, q: "b"*40})
        self.assertEqual(raw, guard.build_approved_manifest(self.policy,
            {q: "b"*40, p: "a"*40}, changes, authority_verified=True))
        self.assertEqual(previous[p], "a"*40)
        for bad in ({"tools/variant.py": "a"*40}, {"tools/unknown.py": "a"*40},
                    {p: "0"*40}, {p: None}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                guard.build_approved_manifest(self.policy, previous, bad,
                                               authority_verified=True)


class ManifestPublicationTests(AlignmentTests):
    def test_publication_cas_and_preimage(self):
        from unittest.mock import Mock
        repo, path = guard.REPOS[1], "config/alignment_approvals.json"
        previous, changes = {"tools/shared.py": "a"*40}, {"tools/shared.py": "b"*40}
        old = guard.git_blob_sha(guard.build_approved_manifest(
            self.policy, previous, {}, authority_verified=True))
        raw = guard.build_approved_manifest(self.policy, previous, changes,
                                            authority_verified=True)
        expected = guard.git_blob_sha(raw)
        reader = Mock(side_effect=[("c"*40, old), ("d"*40, expected)])
        writer = Mock(return_value=True)
        self.assertEqual(guard.publish_approved_manifest(repo, self.policy,
            previous, changes, old, reader, writer, authority_verified=True),
            {"repo": repo, "blob": expected, "status": "ALIGNED"})
        writer.assert_called_once_with(repo, path, "c"*40, old, raw)
        reader.reset_mock()
        writer.reset_mock()
        for bad in (None, "e"*40):
            with self.assertRaises(ValueError):
                guard.publish_approved_manifest(repo, self.policy, previous,
                    changes, bad, reader, writer, authority_verified=True)
        reader.assert_not_called()
        writer.assert_not_called()
        reader = Mock(return_value=("c"*40, "e"*40))
        self.assertEqual(guard.publish_approved_manifest(repo, self.policy,
            previous, changes, old, reader, writer, authority_verified=True)["status"],
            "HOLD_CONCURRENT_CHANGE")
        writer.assert_not_called()


class LocalRemoteAdapterTests(unittest.TestCase):
    def test_isolation_and_uncertain_outcomes(self):
        from unittest.mock import patch
        repo, other = guard.REPOS[1:3]
        with self.assertRaises(ValueError):
            guard.local_remote_adapters(repo, "token")
        args = ("tools/shared.py", "a"*40, "b"*40, b"approved")
        with patch("fc_remote_cas.observe_remote_file") as observe, patch(
                "fc_remote_cas.remote_file_transaction") as transact:
            reader, writer = guard.local_remote_adapters(repo, "token",
                                                         checkout_verified=True)
            with self.assertRaisesRegex(ValueError, "NONLOCAL_TARGET"):
                reader(other, args[0])
            with self.assertRaisesRegex(ValueError, "NONLOCAL_TARGET"):
                writer(other, *args)
            observe.assert_not_called()
            transact.assert_not_called()
            for status in ("COMMITTED", "ALREADY_ALIGNED", "CONTENT_CONVERGED",
                           "CONFLICT", "HOLD_PRECONDITION", "HOLD_POSTFLIGHT_UNVERIFIED"):
                transact.return_value = (status, None)
                with self.subTest(status=status):
                    if status.startswith("HOLD_POSTFLIGHT"):
                        with self.assertRaises(RuntimeError):
                            writer(repo, *args)
                    else:
                        self.assertEqual(writer(repo, *args), status in
                            ("COMMITTED", "ALREADY_ALIGNED", "CONTENT_CONVERGED"))
            self.assertEqual(transact.call_count, 6)


class OperationalAlignmentTests(AlignmentTests):
    def test_attestation_before_transport(self):
        from unittest.mock import patch, Mock
        from fc_federated_identity import FLEET
        with patch.object(guard, "inventory") as inventory, patch.object(
                guard, "local_remote_adapters") as adapters, patch.object(
                guard, "reconcile_local_manifest") as reconcile:
            for checkout, authority in ((False, True), (True, False)):
                with self.assertRaisesRegex(ValueError, "ATTESTATION_REQUIRED"):
                    guard.run_local_alignment(FLEET[1], self.policy, "a"*40,
                        "token", checkout_verified=checkout, authority_verified=authority)
            inventory.assert_not_called()
            adapters.assert_not_called()
            reconcile.assert_not_called()
            reader, writer = Mock(), Mock()
            adapters.return_value = (reader, writer)
            inventory.side_effect = lambda repo, token: ("b"*40, self.files[repo])
            reconcile.return_value = []
            self.assertEqual(guard.run_local_alignment(FLEET[1], self.policy,
                "a"*40, "token", checkout_verified=True, authority_verified=True), [])
            adapters.assert_called_once_with(guard.REPOS[1], "token", checkout_verified=True)
            self.assertEqual(inventory.call_count, 4)
            reconcile.assert_called_once_with(guard.REPOS[1], self.policy,
                self.files, "a"*40, "token", reader, writer, authority_verified=True)


class ScheduledCheckoutTests(unittest.TestCase):
    def test_context_and_git_must_agree(self):
        from unittest.mock import Mock
        from fc_federated_identity import FLEET
        repo, head = FLEET[1], "a"*40
        env = {"GITHUB_REPOSITORY": repo, "GITHUB_ACTIONS": "true",
               "GITHUB_EVENT_NAME": "schedule", "GITHUB_REF": "refs/heads/main",
               "GITHUB_SHA": head}
        values = [head, "https://github.com/" + repo + ".git", ""]
        self.assertEqual(guard.verify_scheduled_checkout(env,
            Mock(side_effect=values)), (repo, head))
        for key, value in (("GITHUB_REPOSITORY", "other/repo"),
                           ("GITHUB_ACTIONS", "false"),
                           ("GITHUB_EVENT_NAME", "workflow_dispatch"),
                           ("GITHUB_REF", "refs/heads/other"),
                           ("GITHUB_SHA", "invalid")):
            git = Mock()
            with self.subTest(key=key), self.assertRaises(ValueError):
                guard.verify_scheduled_checkout(dict(env, **{key: value}), git)
            git.assert_not_called()
        for index, value in ((0, "b"*40), (1, "https://github.com/other/repo"),
                             (2, "?? unexpected.py")):
            bad = list(values)
            bad[index] = value
            with self.subTest(index=index), self.assertRaises(ValueError):
                guard.verify_scheduled_checkout(env, Mock(side_effect=bad))


class ManifestGenerationTests(unittest.TestCase):
    def test_generation_floor_and_conflict(self):
        from unittest.mock import Mock, patch
        from fc_federated_identity import HUB
        read, read_blob = Mock(), Mock()
        with patch("fc_generation_record.read_pinned_generation") as pinned:
            with self.assertRaisesRegex(ValueError, "AUTHORITY_REQUIRED"):
                guard.verify_manifest_generation(HUB, "a"*40, None, 0,
                                                 read, read_blob)
            pinned.assert_not_called()
            pinned.return_value = None
            def verify(previous, floor):
                return guard.verify_manifest_generation(HUB, "a"*40,
                    previous, floor, read, read_blob, authority_verified=True)
            with self.assertRaisesRegex(ValueError, "GENERATION_UNVERIFIED"):
                verify(None, 0)
            pinned.return_value = ({"generation": 4, "blob": "b"*40}, "c"*40)
            self.assertEqual(verify((3, "d"*40), 3)["generation"], 4)
            for previous, floor, error in ((None, 5, "ROLLBACK"),
                    ((5, "b"*40), 0, "ROLLBACK"),
                    ((4, "d"*40), 0, "CONFLICT")):
                with self.subTest(previous=previous, floor=floor):
                    with self.assertRaisesRegex(ValueError, error):
                        verify(previous, floor)


class AtomicManifestGenerationTests(AlignmentTests):
    def test_atomic_advance_and_noop(self):
        import json
        from unittest.mock import Mock, patch
        from fc_federated_identity import HUB
        previous = {"tools/shared.py": "a"*40}
        old = guard.git_blob_sha(guard.build_approved_manifest(
            self.policy, previous, {}, authority_verified=True))
        record = {"schema_version": 1, "object_id": "alignment-approvals",
                  "generation": 4, "blob": old}
        read, read_blob, execute = Mock(), Mock(), Mock()
        with patch("fc_generation_record.read_pinned_generation",
                   return_value=(record, "c"*40)), patch(
                   "fc_remote_cas.remote_files_transaction",
                   return_value=("COMMITTED", "d"*40)) as transaction:
            def publish(changes, authorized=True):
                return guard.publish_manifest_generation(HUB, "e"*40,
                    self.policy, previous, changes, read, read_blob, execute,
                    authority_verified=authorized)
            with self.assertRaises(ValueError):
                publish({}, False)
            self.assertEqual(publish({}), ("ALREADY_ALIGNED", None))
            transaction.assert_not_called()
            self.assertEqual(publish({"tools/shared.py": "b"*40}),
                             ("COMMITTED", "d"*40))
            transaction.assert_called_once()
            args = transaction.call_args.args
            p, g = "config/alignment_approvals.json", "config/alignment_approvals_generation.json"
            self.assertEqual(args[3], {p: old, g: "c"*40})
            self.assertEqual(set(args[4]), {p, g})
            self.assertEqual(json.loads(args[4][g]), dict(record,
                generation=5, blob=guard.git_blob_sha(args[4][p])))
            self.assertEqual(record["generation"], 4)


class ManifestBootstrapTests(AlignmentTests):
    def test_explicit_bootstrap_requires_two_absent_preimages(self):
        import json
        from unittest.mock import Mock, patch
        from fc_federated_identity import HUB
        read, execute = Mock(), Mock()
        approved = {"tools/shared.py": "a"*40}
        with patch("fc_remote_cas.remote_files_transaction",
                   return_value=("HOLD_PRECONDITION", None)) as transaction:
            for authority, entries, verified in ((HUB, approved, False),
                    (HUB + "-A", approved, True), (HUB, {}, True)):
                with self.assertRaises(ValueError):
                    guard.bootstrap_manifest_generation(authority, "b"*40,
                        self.policy, entries, read, execute,
                        authority_verified=verified)
            transaction.assert_not_called()
            self.assertEqual(guard.bootstrap_manifest_generation(HUB, "b"*40,
                self.policy, approved, read, execute, authority_verified=True),
                ("HOLD_PRECONDITION", None))
            transaction.assert_called_once()
            args = transaction.call_args.args
            p = "config/alignment_approvals.json"
            g = "config/alignment_approvals_generation.json"
            self.assertEqual(args[3], {p: None, g: None})
            self.assertEqual(json.loads(args[4][g]), {
                "schema_version": 1, "object_id": "alignment-approvals",
                "generation": 0, "blob": guard.git_blob_sha(args[4][p])})
            self.assertEqual(json.loads(args[4][p])["blobs"], approved)


class ManifestFloorTests(unittest.TestCase):
    def test_floor_advance_and_rejection(self):
        import json
        from unittest.mock import Mock, patch
        old = {"schema_version": 1, "object_id": "alignment-approvals",
               "generation": 4, "blob": "a"*40}
        oid = guard.git_blob_sha((json.dumps(old, sort_keys=True,
            separators=(",", ":")) + "\n").encode())
        reader, writer = Mock(), Mock()
        repo = guard.REPOS[1]
        with patch.object(guard, "apply_verified_blob",
                          return_value="ALIGNED") as apply:
            for candidate in ({"generation": 3, "blob": "a"*40},
                              {"generation": 4, "blob": "b"*40}):
                with self.assertRaises(ValueError):
                    guard.persist_manifest_floor(repo, candidate, old, oid,
                        reader, writer, authority_verified=True)
            candidate = {"generation": 5, "blob": "b"*40}
            with self.assertRaises(ValueError):
                guard.persist_manifest_floor(repo, candidate, old, "c"*40,
                    reader, writer, authority_verified=True)
            apply.assert_not_called()
            self.assertEqual(guard.persist_manifest_floor(repo, candidate,
                old, oid, reader, writer, authority_verified=True), "ALIGNED")
            apply.assert_called_once()
            args = apply.call_args.args
            self.assertEqual(args[:2], (repo, "config/alignment_local_floor.json"))
            self.assertEqual(args[3], oid)
            self.assertEqual(json.loads(args[4]), dict(old, **candidate))
            self.assertEqual(args[2], guard.git_blob_sha(args[4]))


class FloorAcquisitionTests(unittest.TestCase):
    def test_verified_read_and_bootstrap(self):
        import json
        from unittest.mock import Mock, patch
        repo = guard.REPOS[1]
        record = {"schema_version": 1, "object_id": "alignment-approvals",
                  "generation": 4, "blob": "a"*40}
        raw = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()
        oid = guard.git_blob_sha(raw)
        reader = Mock(return_value=("b"*40, oid))
        blob_reader = Mock(return_value=raw)
        self.assertEqual(guard.read_manifest_floor(repo, reader, blob_reader),
                         ("b"*40, record, oid))
        blob_reader.return_value = b"corrupt"
        with self.assertRaisesRegex(ValueError, "FLOOR_UNVERIFIED"):
            guard.read_manifest_floor(repo, reader, blob_reader)
        reader.return_value = ("b"*40, None)
        blob_reader.reset_mock()
        self.assertEqual(guard.read_manifest_floor(repo, reader, blob_reader),
                         ("b"*40, None, None))
        blob_reader.assert_not_called()
        writer = Mock()
        with patch.object(guard, "apply_verified_blob", return_value="ALIGNED") as apply:
            with self.assertRaises(ValueError):
                guard.bootstrap_manifest_floor(repo, record, 4, reader, writer)
            with self.assertRaisesRegex(ValueError, "ROLLBACK"):
                guard.bootstrap_manifest_floor(repo, record, 5, reader, writer,
                                               authority_verified=True)
            apply.assert_not_called()
            self.assertEqual(guard.bootstrap_manifest_floor(repo, record, 4,
                reader, writer, authority_verified=True), "ALIGNED")
            apply.assert_called_once_with(repo, "config/alignment_local_floor.json",
                                          oid, None, raw, reader, writer)


class GenerationCycleTests(AlignmentTests):
    def test_floor_hold_prevents_repairs_and_fence_blocks_stale_writer(self):
        import json
        from unittest.mock import Mock, patch
        from contextlib import ExitStack
        from fc_federated_identity import HUB, FLEET
        repo = guard.REPOS[1]
        previous = {"generation": 3, "blob": "a"*40}
        verified = {"generation": 4, "blob": "b"*40}
        reader, writer = Mock(), Mock(return_value=True)
        with ExitStack() as stack:
            mocks = {name: stack.enter_context(patch.object(guard, name))
                     for name in ("local_remote_adapters", "read_manifest_floor",
                         "verify_manifest_generation", "read_approved_manifest",
                         "persist_manifest_floor", "inventory", "reconcile_local_manifest")}
            mocks["local_remote_adapters"].return_value = (reader, writer)
            mocks["read_manifest_floor"].return_value = ("c"*40, None, None)
            def run():
                return guard.run_generation_alignment(FLEET[1], self.policy,
                    HUB, "c"*40, 0, "token", checkout_verified=True,
                    authority_verified=True)
            self.assertEqual(run()["status"], "HOLD_FLOOR_MISSING")
            mocks["verify_manifest_generation"].assert_not_called()
            mocks["read_manifest_floor"].return_value = ("c"*40, previous, "d"*40)
            mocks["verify_manifest_generation"].return_value = verified
            mocks["read_approved_manifest"].return_value = {"tools/shared.py": "e"*40}
            mocks["persist_manifest_floor"].return_value = "HOLD_CONCURRENT_CHANGE"
            self.assertEqual(run()["status"], "HOLD_CONCURRENT_CHANGE")
            mocks["inventory"].assert_not_called()
            mocks["reconcile_local_manifest"].assert_not_called()
            mocks["persist_manifest_floor"].return_value = "ALIGNED"
            mocks["inventory"].side_effect = lambda node, token: ("c"*40, self.files[node])
            record = dict(verified, schema_version=1, object_id="alignment-approvals")
            floor = guard.git_blob_sha((json.dumps(record, sort_keys=True,
                separators=(",", ":")) + "\n").encode())
            def reconcile(node, policy, inventories, blob, token, read, write, **kwargs):
                args = (node, "tools/shared.py", "c"*40, "a"*40, b"new")
                reader.return_value = ("f"*40, floor)
                self.assertFalse(write(*args))
                reader.return_value = ("c"*40, "f"*40)
                self.assertFalse(write(*args))
                writer.assert_not_called()
                reader.return_value = ("c"*40, floor)
                self.assertTrue(write(*args))
                writer.assert_called_once_with(*args)
                return []
            mocks["reconcile_local_manifest"].side_effect = reconcile
            self.assertEqual(run()["generation"], 4)

    def test_variant_approval_rejected_before_floor_persistence(self):
        from unittest.mock import Mock, patch
        from contextlib import ExitStack
        from fc_federated_identity import HUB, FLEET
        path = "tools/shared.py"
        policy = dict(self.policy, common=[path],
                      observed_variants={path: {}})
        reader, writer = Mock(), Mock()
        with ExitStack() as stack:
            mocks = {name: stack.enter_context(patch.object(guard, name))
                     for name in ("local_remote_adapters", "read_manifest_floor",
                         "verify_manifest_generation", "read_approved_manifest",
                         "persist_manifest_floor", "inventory", "reconcile_local_manifest")}
            mocks["local_remote_adapters"].return_value = (reader, writer)
            mocks["read_manifest_floor"].return_value = ("c"*40,
                {"generation": 3, "blob": "a"*40}, "d"*40)
            mocks["verify_manifest_generation"].return_value = {
                "generation": 4, "blob": "b"*40}
            mocks["read_approved_manifest"].return_value = {path: "e"*40}
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_UNCLASSIFIED_APPROVAL"):
                guard.run_generation_alignment(FLEET[1], policy, HUB, "c"*40,
                    0, "token", checkout_verified=True, authority_verified=True)
            mocks["persist_manifest_floor"].assert_not_called()
            mocks["inventory"].assert_not_called()
            mocks["reconcile_local_manifest"].assert_not_called()
            writer.assert_not_called()


class ReservedManifestPathsTests(AlignmentTests):
    def test_reserved_paths_cannot_be_approved_even_in_common_policy(self):
        paths = ("config/alignment_local_floor.json",
                 "config/alignment_approvals_generation.json",
                 "config/alignment_approvals.json")
        self.assertEqual(guard.ALIGNMENT_RESERVED_PATHS, frozenset(paths))
        policy = dict(self.policy, common=self.policy["common"] + list(paths))
        for path in paths:
            with self.subTest(path=path):
                for previous, changes in (({path: "a"*40}, {}),
                                          ({}, {path: "a"*40})):
                    with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_APPROVAL"):
                        guard.build_approved_manifest(policy, previous, changes,
                                                      authority_verified=True)
        self.assertTrue(guard.build_approved_manifest(policy, {},
            {"tools/shared.py": "a"*40}, authority_verified=True))


class AlignmentAuthorityAcquisitionTests(unittest.TestCase):
    def test_pinned_registry_scope_and_generation(self):
        import json
        from unittest.mock import Mock, patch
        from fc_federated_identity import HUB
        repo = HUB + "-A"
        scope = "FloppyCert alignment code, tests and verified propagation only; no public certification dispatch"
        grants = [{"actor": "FLOPPYCERT-ALIGNMENT", "repository": target,
                   "authorized_branches": ["main"], "scope": scope}
                  for target in (HUB, repo)]
        read, read_blob = Mock(), Mock()
        head = "a"*40
        with patch("fc_remote_cas.observe_remote_file") as observe, \
             patch("fc_generation_record.read_pinned_generation") as generation:
            def run():
                raw = json.dumps({"schema_version": 1, "associations": grants}).encode()
                oid = guard.git_blob_sha(raw)
                observe.return_value = (head, oid)
                read_blob.return_value = raw
                return guard.acquire_alignment_authority(repo, head, oid, 4,
                                                         read, read_blob)
            generation.return_value = ({"generation": 4}, "b"*40)
            self.assertEqual(run(), {"authority": HUB, "head": head, "trusted_floor": 4})
            generation.return_value = ({"generation": 3}, "b"*40)
            self.assertIsNone(run())
            generation.reset_mock()
            grants[1]["scope"] = "registry only"
            self.assertIsNone(run())
            generation.assert_not_called()
            grants[1]["scope"] = scope
            grants.append(dict(grants[1]))
            self.assertIsNone(run())
            generation.assert_not_called()


class ScheduledCLITests(unittest.TestCase):
    def test_disabled_never_acquires_authority(self):
        from unittest.mock import Mock, patch
        git = Mock()
        with patch.object(guard, "scheduled_authority_adapter") as adapter:
            for env in ({}, {"FC_ALIGNMENT_ENABLED": "false"}):
                self.assertEqual(guard.scheduled_cli(env, git),
                    {"status": "HOLD_DISABLED", "repairs": []})
            adapter.assert_not_called()
            git.assert_not_called()

    def test_enabled_requires_floor_and_passes_explicit_pins(self):
        from unittest.mock import Mock, patch
        git = Mock()
        env = {"FC_ALIGNMENT_ENABLED": "true", "GITHUB_TOKEN": "token",
               "FC_ALIGNMENT_REGISTRY_BLOB": "a"*40}
        with patch.object(guard, "scheduled_authority_adapter") as adapter, \
             patch.object(guard, "scheduled_alignment") as cycle:
            for floor in ("", "-1", "1.5"):
                env["FC_ALIGNMENT_TRUSTED_FLOOR"] = floor
                with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_ATTESTATION"):
                    guard.scheduled_cli(env, git)
            adapter.assert_not_called()
            cycle.assert_not_called()
            env["FC_ALIGNMENT_TRUSTED_FLOOR"] = "4"
            cycle.return_value = {"status": "HOLD_AUTHORITY_UNVERIFIED", "repairs": []}
            self.assertEqual(guard.scheduled_cli(env, git), cycle.return_value)
            adapter.assert_called_once_with("a"*40, 4, "token")
            cycle.assert_called_once_with(env, git, adapter.return_value, "token")


class BootstrapSelectionTests(unittest.TestCase):
    def setUp(self):
        self.path = "tools/shared.py"
        self.policy = {"common": [self.path, ".github/workflows/local.yml",
                                  "tools/variant.py"],
                       "observed_variants": {"tools/variant.py": {}}}
        self.inv = {r: {self.path: "a"*40,
                        "config/alignment_guard.json": "b"*40,
                        "tools/fc_alignment_guard.py": "c"*40}
                    for r in guard.REPOS}
        self.source = guard.REPOS[0]
        self.inv[self.source][self.path] = "d"*40
        self.selection = {self.path: {"source": self.source, "blob": "d"*40}}

    def resolve(self, selections, verified=True):
        return guard.resolve_bootstrap_candidates(self.policy, self.inv,
                    selections, authority_verified=verified)

    def test_explicit_minority_source(self):
        result = self.resolve(self.selection)
        self.assertEqual(result, {self.path: "d"*40,
            "config/alignment_guard.json": "b"*40,
            "tools/fc_alignment_guard.py": "c"*40})

    def test_unverified_authority(self):
        with self.assertRaisesRegex(ValueError, "ALIGNMENT_AUTHORITY_REQUIRED"):
            self.resolve(self.selection, False)

    def test_incomplete_or_extra_selection(self):
        for selection in ({}, dict(self.selection, extra={})):
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_INCOMPLETE_SELECTION"):
                self.resolve(selection)

    def test_wrong_blob_unknown_source_and_missing_blob(self):
        for source, blob in ((self.source, "a"*40), ("unknown", "d"*40),
                             (self.source, None)):
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_SELECTION"):
                self.resolve({self.path: {"source": source, "blob": blob}})
        del self.inv[self.source][self.path]
        with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_SELECTION"):
            self.resolve(self.selection)


class HistoricalInventoryTests(unittest.TestCase):
    def test_pinned_tree_and_negative_identity(self):
        from unittest.mock import patch
        head, root, subtree, blob = ("a"*40, "b"*40, "c"*40, "d"*40)
        repo = guard.REPOS[0]
        responses = {
            "/git/commits/" + head: {"sha": head, "tree": {"sha": root}},
            "/git/trees/" + root: {"sha": root, "truncated": False,
                "tree": [{"path": "tools", "type": "tree", "sha": subtree}]},
            "/git/trees/" + subtree: {"sha": subtree, "truncated": False,
                "tree": [{"path": "shared.py", "type": "blob", "sha": blob}]}}
        def read(node, suffix, token):
            self.assertEqual(node, repo)
            return responses[suffix]
        with patch.object(guard, "api", side_effect=read):
            self.assertEqual(guard.inventory_at_head(repo, head, "token"),
                             (head, {"tools/shared.py": blob}))
            responses["/git/commits/" + head]["sha"] = blob
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_SNAPSHOT"):
                guard.inventory_at_head(repo, head, "token")
            responses["/git/commits/" + head]["sha"] = head
            responses["/git/trees/" + subtree]["sha"] = blob
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_INCOMPLETE_TREE"):
                guard.inventory_at_head(repo, head, "token")
            responses["/git/trees/" + subtree]["sha"] = subtree
            responses["/git/trees/" + subtree]["truncated"] = True
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_INCOMPLETE_TREE"):
                guard.inventory_at_head(repo, head, "token")


class BootstrapConcurrencyTests(unittest.TestCase):
    def test_drift_prevents_publication(self):
        import json
        from unittest.mock import patch, Mock
        from fc_federated_identity import HUB
        from fc_blob_identity import git_blob_sha
        primary = guard.REPOS[0]
        heads = {r: format(i+1, "040x") for i, r in enumerate(guard.REPOS)}
        current_head = "f"*40
        policy = {"common": ["tools/shared.py"], "observed_variants": {}}
        policy_raw = json.dumps(policy).encode()
        policy_blob = git_blob_sha(policy_raw)
        inventories = {r: {"tools/shared.py": "a"*40,
            "config/alignment_guard.json": policy_blob,
            "tools/fc_alignment_guard.py": "b"*40} for r in guard.REPOS}
        report = guard.bootstrap_inventory_candidates(policy, inventories)
        proposal = dict(report, schema_version=1, heads=heads,
                        policy_blob=policy_blob, proposed_selections={})
        raw = json.dumps(proposal).encode()
        oid = git_blob_sha(raw)
        for scenario in ("primary_drift", "secondary_head", "primary_head", "coherent"):
            with self.subTest(scenario=scenario):
                live = {r: dict(v) for r, v in inventories.items()}
                live_heads = dict(heads, **{primary: current_head})
                if scenario == "primary_drift":
                    live[primary]["tools/shared.py"] = "c"*40
                elif scenario == "secondary_head":
                    live_heads[guard.REPOS[1]] = "e"*40
                elif scenario == "primary_head":
                    live_heads[primary] = "e"*40
                execute = Mock()
                with patch("fc_remote_cas.observe_remote_file",
                           return_value=(current_head, oid)), \
                     patch.object(guard, "api", return_value={}), \
                     patch.object(guard, "decode_verified_blob",
                                  side_effect=[raw, policy_raw, raw, policy_raw]), \
                     patch.object(guard, "inventory",
                                  side_effect=lambda r,t: (live_heads[r], live[r])), \
                     patch.object(guard, "inventory_at_head",
                                  return_value=(heads[primary], inventories[primary])), \
                     patch.object(guard, "bootstrap_manifest_generation") as publish:
                    read = Mock()
                    if scenario == "coherent":
                        result = guard.publish_bootstrap_candidate(HUB, current_head,
                            oid, "token", read, execute, authority_verified=True)
                        self.assertEqual(result, {
                            "status": "VALIDATED_NO_WRITE", "head": current_head,
                            "candidate_blob": oid,
                            "approved_count": len(report["candidates"]),
                            "manifest_blob": git_blob_sha(guard.build_approved_manifest(
                                policy, {}, report["candidates"], authority_verified=True))})
                        publish.assert_not_called()
                        execute.assert_not_called()
                        publish.return_value = {"status": "COMMITTED"}
                        result = guard.publish_bootstrap_candidate(HUB, current_head,
                            oid, "token", read, execute, authority_verified=True,
                            dry_run=False)
                        self.assertEqual(result, {"status": "COMMITTED"})
                        publish.assert_called_once_with(HUB, current_head, policy,
                            report["candidates"], read, execute, authority_verified=True)
                    else:
                        with self.assertRaisesRegex(ValueError, "ALIGNMENT_SNAPSHOT_MISMATCH"):
                            guard.publish_bootstrap_candidate(HUB, current_head, oid,
                                "token", read, execute, authority_verified=True)
                        publish.assert_not_called()
                    execute.assert_not_called()


class PublicBootstrapTests(unittest.TestCase):
    def test_invalid_pins_never_read(self):
        from unittest.mock import patch
        with patch.object(guard, "api") as api:
            for bad in (None, "", "0"*40, "A"*40, "a"*39):
                for index in range(3):
                    pins = ["1"*40, "2"*40, "3"*40]
                    pins[index] = bad
                    with self.assertRaisesRegex(ValueError, "ALIGNMENT_INVALID_ATTESTATION"):
                        guard.validate_public_bootstrap(*pins)
            api.assert_not_called()

    def test_unverified_registry_never_orchestrates(self):
        from unittest.mock import patch
        with patch.object(guard, "acquire_alignment_registry", return_value=None), \
             patch.object(guard, "publish_bootstrap_candidate") as publish:
            self.assertEqual(guard.validate_public_bootstrap("1"*40, "2"*40, "3"*40),
                             {"status": "HOLD_AUTHORITY_UNVERIFIED"})
            publish.assert_not_called()

    def test_credential_free_and_write_denied(self):
        from unittest.mock import patch
        from fc_federated_identity import HUB
        def validate(authority, head, candidate, token, read, execute, **kwargs):
            self.assertEqual((authority, head, candidate, token),
                             (HUB, "1"*40, "3"*40, ""))
            self.assertEqual(kwargs, {"authority_verified": True, "dry_run": True})
            read(HUB, "/git/ref/heads/main")
            with self.assertRaisesRegex(ValueError, "ALIGNMENT_AUTHORITY_REQUIRED"):
                read("other/repository", "/git/ref/heads/main")
            with self.assertRaisesRegex(RuntimeError, "ALIGNMENT_DRY_RUN_WRITE_FORBIDDEN"):
                execute()
            return {"status": "VALIDATED_NO_WRITE"}
        with patch.object(guard, "acquire_alignment_registry", return_value={"authority": HUB}), \
             patch.object(guard, "api") as api, \
             patch.object(guard, "publish_bootstrap_candidate", side_effect=validate):
            self.assertEqual(guard.validate_public_bootstrap("1"*40, "2"*40, "3"*40),
                             {"status": "VALIDATED_NO_WRITE"})
            api.assert_called_once_with(guard.REPOS[0], "/git/ref/heads/main", "")


if __name__ == "__main__":
    unittest.main()
