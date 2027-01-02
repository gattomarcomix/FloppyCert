#!/usr/bin/env python3
"""FC011: CAS queue and evidence reconciliation."""
import json
import os
import sys
import time
import urllib.request
import urllib.error

# Import-safe transport defaults: never sourced from patch_context.
# Runtime authorization still requires the exact GitHub Actions identity.
root = '/repos/' + os.environ.get('GITHUB_REPOSITORY', '')
token = os.environ.get('GITHUB_TOKEN', '')

def _patch_transport():
    """Obtain the original FC011 transport from the authenticated job environment."""
    repository = os.environ.get('GITHUB_REPOSITORY')
    if (repository != 'gattomarcomix/FloppyCert'
            or os.environ.get('GITHUB_REF') != 'refs/heads/main'
            or root != '/repos/' + repository
            or not token or token != os.environ.get('GITHUB_TOKEN')):
        raise ValueError('PATCH_EXEC_TRANSPORT_IDENTITY_HOLD')
    return api, checked, root, token

REGISTRY = "registry/fc011_requests.json"
RECEIPTS = "registry/fc011_receipts"

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def api(method, path, token, payload=None):
    url = "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "User-Agent": "FloppyCert-FC011",
        "Content-Type": "application/json",
    })
    try:
        # Never forward manifest, dispatch or pin credentials to redirect targets.
        opener = (urllib.request.build_opener(_NoRedirect()).open
                  if '/contents/inbox/LINE-0/' in path or (method == 'POST' and path.endswith('/fc011-devtest.yml/dispatches')) or path.startswith('/repos/gattomarcomix/FloppyChat/') or '/actions/variables/' in path
                  else urllib.request.urlopen)
        from fc_api_budget import observe
        with observe("fc011_remote_exec", req, token) as record:
            with opener(req, timeout=60) as resp:
                record(resp)
                body = resp.read()
                if resp.status == 204 or not body:
                    return {"_status": resp.status}
                return json.loads(body.decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        return {"_error": True, "_status": e.code, "_body": body}


import base64
import re
from collections import Counter
from fc_cert_admission import certification_keys

GATES = {"R3": "floppyc-private-pilot.yml", "SAN": "floppyc-san-gate-experimental.yml",
         "PERF": "floppyc-perf-gate-experimental.yml"}
DEV = "fc011-devtest.yml"
SOURCE = "gattomarcomix/FloppyC"
from pathlib import Path
from fc011_profiles import load_profile, PROFILE_CONFIG

SELECTOR_CONFIG = "config/fc011_selectors.json"

def load_selectors():
    data = json.loads((Path(__file__).resolve().parent.parent / SELECTOR_CONFIG).read_text(encoding="utf-8"))
    values = data["dev_test_selectors"]
    if not isinstance(values, list) or any(not isinstance(v, str) for v in values) or len(values) != len(set(values)):
        raise RuntimeError("FC011 invalid selector configuration")
    catalog = data.get("selector_catalog")
    if not isinstance(catalog, dict) or set(catalog) != set(values):
        raise RuntimeError("FC011 selector catalog mismatch")
    for selector, entry in catalog.items():
        if not isinstance(entry, dict) or entry.get("lifecycle") not in ("stable", "temporary"):
            raise RuntimeError("FC011 invalid selector lifecycle")
        if entry.get("status") != "active" or any(
                not isinstance(entry.get(k), str) or not entry[k].strip()
                for k in ("owner", "purpose")):
            raise RuntimeError("FC011 invalid active selector metadata")
        expected = {"workflow": ".github/workflows/fc011-devtest.yml",
                    "selector": selector, "source_identity": "exact_sha",
                    "scope": "declared_selector_only"}
        if entry.get("contract") != expected:
            raise RuntimeError("FC011 invalid selector execution contract")
    source_policy = data["dev_source_policy"]
    if source_policy not in ("historical_commit", "branch_head"):
        raise RuntimeError("FC011 invalid DEV source policy")
    return set(values), source_policy

def load_effective_selectors():
    local = load_selectors()
    repository = os.environ.get("GITHUB_REPOSITORY")
    if repository is None:
        if __name__ == "__main__":
            raise RuntimeError("FC011 missing repository identity")
        return local  # Offline legacy test imports only.
    federated = load_profile(repository)
    if federated != local:
        raise RuntimeError("FC011 federated/local profile mismatch")
    return federated

DEV_TEST_SELECTORS, DEV_SOURCE_POLICY = load_effective_selectors()


def checked(response):
    if response.get("_error"):
        raise RuntimeError("API status %s" % response.get("_status"))
    return response


def remote(path):
    item = api("GET", root + "/contents/" + path + "?ref=main", token)
    if item.get("_status") == 404:
        return None, None
    checked(item)
    return json.loads(base64.b64decode(item["content"])), item["sha"]


def write(path, data, version):
    head = checked(api("GET", root + "/branches/main", token))
    if head["name"] != "main" or head["commit"]["sha"] != os.environ["GITHUB_SHA"]:
        # Receipt and queue commits advance HEAD. Only allow identical worker code.
        if head["name"] != "main":
            raise RuntimeError("BG001")
        for file in ("tools/fc011_line_ingress.py", "registry/authorized_branches.json", "tools/fc011_remote_exec.py", ".github/workflows/fc011-devtest.yml", SELECTOR_CONFIG,
                     "tools/fc_cert_admission.py", "tools/fc011_profiles.py", PROFILE_CONFIG,
                     "tools/fc011_devtest_admission.sh", "tools/fc011_devtest_contract.py", "tools/fc011_devtest_queue.py", "tools/fc011_devtest_standard.sh",
                     "tools/fc011_devtest_a.sh", "tools/fc011_devtest_winapi.sh",
                     "tools/fc011_devtest_2192.sh", "tools/fc011_devtest_c_basic.sh",
                     "tools/fc011_devtest_d024.sh", "tools/fc011_source_policy.py", "tools/fc011_manifest_acquisition.py", "tools/fc011_attestation.py", "tools/fc011_source_authorization.py", "tools/fc011_approval_provider.py", "config/fc011_approval_index.json"):
            item = checked(api("GET", root + "/contents/" + file + "?ref=" + head["commit"]["sha"], token))
            with open(file, "rb") as f:
                if base64.b64decode(item["content"]) != f.read():
                    raise RuntimeError("stale worker")
    body = dict(branch="main", message="FC011 " + path,
                content=base64.b64encode((json.dumps(data, indent=2)+"\n").encode()).decode())
    if version:
        body["sha"] = version
    result = checked(api("PUT", root + "/contents/" + path, token, body))
    if remote(path) != (data, result["content"]["sha"]):
        raise RuntimeError("readback conflict")
    return result["content"]["sha"]


def enqueue_authenticated_devtest(manifest, actor):
    """Use only the private queue for authenticated LINE/PLAN submissions."""
    return enqueue_authenticated_line(manifest, actor)


def private_queue_transport():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    credential = os.environ.get("FLOPPYCHAT_TOKEN", "")
    if (repo not in {"gattomarcomix/FloppyCert"+s for s in ("", "-A", "-B", "-C")}
            or os.environ.get("GITHUB_REF") != "refs/heads/main" or not credential):
        raise ValueError("FC011_INGRESS_TRANSPORT")
    private = "/repos/gattomarcomix/FloppyChat"
    meta = checked(api("GET", private, credential))
    if meta.get("private") is not True or meta.get("full_name") != "gattomarcomix/FloppyChat":
        raise ValueError("FC011_INGRESS_PRIVATE_BACKEND_REQUIRED")
    path = private + "/contents/registry/fc011-private-queues/" + repo.split("/")[1] + ".json"
    def read_queue():
        item = api("GET", path + "?ref=main", credential)
        if item.get("_status") == 404:
            return {"requests": []}, None
        checked(item)
        return json.loads(base64.b64decode(item["content"])), item["sha"]
    def cas_write(data, version):
        body = dict(branch="main", message="FC011 private queue update",
                    content=base64.b64encode(json.dumps(data).encode()).decode())
        if version is not None:
            body["sha"] = version
        checked(api("PUT", path, credential, body))
    return read_queue, cas_write


def enqueue_authenticated_line(manifest, actor):
    from fc011_line_ingress import enqueue
    read_queue, cas_write = private_queue_transport()
    registry = json.loads((Path(__file__).resolve().parents[1] /
                           "registry/authorized_branches.json").read_text(encoding="utf-8"))
    return enqueue(manifest, actor, registry, DEV_TEST_SELECTORS, read_queue, cas_write)


def preflight_private(queue, version, pointers, registry, selectors, head, save):
    """Cache source observations only. Never confer dispatch or publication authority."""
    from fc011_line_ingress import admit
    from fc011_production_scope import validate_scope
    rows = queue["requests"]
    # Malformed entries must not starve independent valid requests.
    rows = [row for row in rows if isinstance(row, dict)
            and isinstance(row.get("id"), str)]
    ids = Counter(row["id"] for row in rows)
    heads = {}
    changed = False
    for row in rows:
        rid = row["id"]
        if (rid not in pointers or ids[rid] != 1 or row.get("state") != "PENDING"
                or row.get("dispatched_at") or row.get("run_id") or "patch_exec" in row):
            continue
        actor = row.get("requester")
        if not validate_scope(actor, row.get("repository"), row.get("branch"), registry):
            continue
        try:
            admitted = admit(row, actor, registry, selectors)
        except (ValueError, TypeError):
            continue
        branch = admitted["branch"]
        binding = dict(branch=branch, sha=admitted["sha"], requester=actor)
        prior = row.get("source_observation", {})
        if not isinstance(prior, dict):
            prior = {}
        if prior.get("binding") == binding and prior.get("status") in ("MATCH", "STALE"):
            continue
        if branch not in heads:
            heads[branch] = head(branch)
        observed = heads[branch]
        if not re.fullmatch("[0-9a-f]{40}", observed):
            raise ValueError("FC011_INVALID_SOURCE")
        row["source_observation"] = dict(binding=binding, observed=observed,
                                         status="MATCH" if observed == binding["sha"] else "STALE")
        changed = True
    if changed:
        save(queue, version)


def poll_private():
    base = Path(__file__).resolve().parents[1] / "registry"
    pointers = {p.stem for p in (base / "fc011-line-requests").glob("*.json")}
    if not pointers:
        return
    read, save = private_queue_transport()
    queue, version = read()
    if version is None:
        return
    def head(branch):
        path = "/repos/" + SOURCE + "/branches/" + urllib.parse.quote(branch, safe="")
        result = checked(api("GET", path, os.environ["FLOPPYC_REPO_TOKEN"]))
        if result["name"] != branch:
            raise ValueError("FC011_INVALID_BRANCH")
        return result["commit"]["sha"]
    preflight_private(queue, version, pointers, json.loads((base / "authorized_branches.json").read_bytes()),
                      DEV_TEST_SELECTORS, head, save)


def publish(receipt):
    path = RECEIPTS + "/" + receipt["request_id"] + ".json"
    old, version = remote(path)
    if old is None:
        write(path, receipt, None)
    elif old != receipt:
        raise RuntimeError("receipt conflict")


def runs(wf, titles, since, created_filter=None):
    found = {}
    for page in range(1, 11):
        url = root + "/actions/workflows/%s/runs?branch=main&per_page=100&page=%d" % (wf, page)
        if created_filter:
            url += "&created=" + urllib.parse.quote(created_filter, safe="")
        rows = checked(api("GET", url, token))["workflow_runs"]
        for row in rows:
            if (row["display_title"] in titles and row["created_at"] >= since
                    and row["event"] in ("workflow_dispatch", "repository_dispatch")
                    and row["head_branch"] == "main"):
                found[row["id"]] = row
        if len(rows) < 100 or rows[-1]["created_at"] < since:
            return list(found.values())
    raise RuntimeError("incomplete run history")


def evidence(r):
    sha, rid = r["sha"], r["id"]
    dev = r["service"] == "DEV_TEST"
    result = []
    for gate in (["DEV_TEST"] if dev else r["gates"]):
        titles = ["DEV_TEST %s SHA %s" % (rid, sha)] if dev else [gate + " SHA " + sha]
        if gate == "PERF":
            titles.append("Paired PERF request " + sha)
        matches = runs(DEV if dev else GATES[gate], titles, r["dispatched_at"])
        if len(matches) > 1:
            raise RuntimeError("ambiguous run")
        if not matches:
            continue
        row = matches[0]
        worker_workflow_sha = ""
        if dev:
            path = ".github/workflows/" + DEV
            item = checked(api("GET", root + "/contents/" + path + "?ref=" + row["head_sha"], token))
            worker_workflow_sha = item["sha"]
            pinned = r.get("worker_workflow_sha")
            if pinned and pinned != worker_workflow_sha:
                raise RuntimeError("FC011_WORKFLOW_REVISION_MISMATCH")
            if not pinned:
                with open(path, "rb") as f:
                    if base64.b64decode(item["content"]) != f.read():
                        raise RuntimeError("unverified DEV_TEST revision")
            r["worker_workflow_sha"] = worker_workflow_sha
        result.append(dict(gate=gate, run_id=row["id"], url=row["html_url"],
                           attempt=row["run_attempt"], status=row["status"],
                           conclusion=row["conclusion"], revision=row["head_sha"],
                           worker_workflow_sha=worker_workflow_sha))
    return result


def patch_authorized_identity(row):
    """Only explicitly enumerated queue lifecycle fields are mutable."""
    from copy import deepcopy
    operational = {'state', 'classification', 'dispatched_at', 'run_id',
                   'hold_reason', 'last_error', 'last_error_body'}
    if row.get('state') not in ('PENDING', 'RUNNING', 'DISPATCHED_UNCONFIRMED', 'SUSPENDED'):
        raise ValueError('PATCH_EXEC_AUTHORITY_STATE')
    return deepcopy({k: v for k, v in row.items() if k not in operational})


def patch_g3_context(row):
    from fc_federated_identity import resolve_worker
    if os.environ.get('GITHUB_ACTIONS') == 'true' and any(
            os.environ.get(k) for k in ('FLOPPYC_REPO_TOKEN', 'FLOPPYCHAT_REPO_TOKEN')):
        raise ValueError('PATCH_EXEC_PRIVATE_CREDENTIAL_PRESENT')
    node = resolve_worker(os.environ.get('GITHUB_REPOSITORY'), row['patch_exec']['repository'])
    if (not node or root != '/repos/'+node or os.environ.get('GITHUB_REF') != 'refs/heads/main'
            or not token or token != os.environ.get('GITHUB_TOKEN')):
        raise ValueError('PATCH_EXEC_TRANSPORT_IDENTITY_HOLD')
    from fc011_patch_g3 import build_context
    from fc011_approval_provider import deployment_approval_lookup
    from fc_remote_cas import observe_remote_file
    from pathlib import Path
    return build_context(row, api=api, token=token, env=os.environ,
        checkout=Path(__file__).resolve().parent.parent, observe=observe_remote_file,
        lookup=deployment_approval_lookup, acquire=acquire_patch_authority)


def acquire_patch_authority(r, ctx):
    """Use deployment-pinned FC011 approval; never trust a caller boolean."""
    import hashlib
    from datetime import datetime, timezone
    from fc011_approval_provider import deployment_approval_lookup, permits_patch
    from fc011_manifest_acquisition import read_public_patch
    from fc_remote_cas import observe_remote_file
    from fc_blob_identity import git_blob_sha
    from fc_federated_identity import resolve_worker
    node = resolve_worker(os.environ.get('GITHUB_REPOSITORY'))
    if not node or root != '/repos/' + node or r['patch_exec'].get('repository') != node:
        raise ValueError('PATCH_EXEC_AUTHORITY_NODE')
    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')
    def unique(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('PATCH_EXEC_DUPLICATE_KEY')
            result[k] = v
        return result
    # Use original authenticated GET, not the context's injected readers.
    def read(repo, suffix):
        if repo != node:
            raise ValueError('PATCH_EXEC_AUTHORITY_NODE')
        return checked(api('GET', root + suffix, token))
    head, blob = observe_remote_file(node, 'main', REGISTRY, read)
    if head != ctx['expected_head'] or blob is None:
        raise ValueError('PATCH_EXEC_AUTHORITY_HEAD')
    item = read(node, '/git/blobs/' + blob)
    raw = base64.b64decode(''.join(item['content'].split()), validate=True)
    if item.get('sha') != blob or item.get('encoding') != 'base64' or git_blob_sha(raw) != blob:
        raise ValueError('PATCH_EXEC_AUTHORITY_BLOB')
    rows = [x for x in json.loads(raw, object_pairs_hook=unique)['requests'] if x.get('id') == r['id']]
    if len(rows) != 1 or rows[0] != r:
        raise ValueError('PATCH_EXEC_AUTHORITY_REQUEST')
    lookup = deployment_approval_lookup(Path(__file__).resolve().parent.parent, os.environ)
    approval = lookup(r['id'])
    if (type(approval) is not dict or type(approval.get('schema_version')) is not int
            or approval['schema_version'] != 1 or not permits_patch(approval, r)):
        raise ValueError('PATCH_EXEC_AUTHORITY_APPROVAL')
    expiry = datetime.strptime(approval['expires_at'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) >= expiry:
        raise ValueError('PATCH_EXEC_AUTHORITY_EXPIRED')
    scope = approval['scope']
    m = r['patch_exec']
    if (r.get('service') != 'DEV_TEST' or r.get('test') != 'patch_exec_alignment_fixture'
            or r.get('requester') != 'FLOPPYCERT-ALIGNMENT' or m.get('repository') != node
            or m.get('branch') != 'main' or m.get('publication_authorized') is not False
            or r['sha'] != m['expected_head'] or r['id'] != m['request_id']):
        raise ValueError('PATCH_EXEC_AUTHORITY_SCOPE')
    expected = dict(request_id=r['id'], repository=node, branch='main',
        candidate=r['sha'],
        request_digest=hashlib.sha256(canonical(patch_authorized_identity(r))).hexdigest(),
        config_digest=hashlib.sha256(canonical(dict(request_id=r['id'], patch_exec=m))).hexdigest(),
        manifest_path=scope['manifest_path'], manifest_revision=scope['manifest_revision'],
        workflow_sha=ctx['authorized_workflow_sha'], workflow_blob=ctx['authorized_workflow_blob'])
    if scope != expected:
        raise ValueError('PATCH_EXEC_AUTHORITY_BINDING')
    workflow = read(node, '/contents/.github/workflows/fc011-devtest.yml?ref=' + expected['workflow_sha'])
    if workflow.get('sha') != expected['workflow_blob']:
        raise ValueError('PATCH_EXEC_AUTHORITY_WORKFLOW')
    read_public_patch(api, token, node, r, scope, head, read)
    if observe_remote_file(node, 'main', REGISTRY, read) != (head, blob):
        raise ValueError('PATCH_EXEC_AUTHORITY_DRIFT')
    # No transport/provenance authority is implied by approval alone.
    return dict(ctx, authority_verified=True, approval_scope=expected, approval_expiry=int(expiry.timestamp()),
                observed_request_head=head, observed_request_blob=blob)


def prepare_patch_dispatch(r, *, expected_head, now, ttl, read, read_blob,
                           execute, registry, authority_verified=False):
    """Prepare the lease only. No workflow submission."""
    from fc011_patch_contract import resolve, SELECTOR
    from fc_work_lease import (validate_work, initial_lease, acquire_initial_lease,
                               persist_lease_transition, transition_lease, validate_lease)
    from fc_dispatch_evidence import correlation_title
    import hashlib
    if authority_verified is not True:
        return ('HOLD_AUTHORITY', None)
    try:
        node = 'gattomarcomix/FloppyCert'
        if (r.get('service') != 'DEV_TEST' or r.get('test') != SELECTOR
                or r.get('requester') != 'FLOPPYCERT-ALIGNMENT'
                or r.get('state') != 'PENDING' or not r.get('dispatched_at')
                or r.get('run_id') is not None or r['id'] != r['patch_exec']['request_id']):
            return ('HOLD_PATCH_REQUEST', None)
        resolve(r, SELECTOR, node, registry)
        canonical = json.dumps(dict(request_id=r['id'], patch_exec=r['patch_exec']),
                               sort_keys=True, separators=(',', ':')).encode('ascii')
        work = validate_work(dict(schema_version=1, source=node, source_sha=r['sha'],
                     gate='PATCH_EXEC', config_digest=hashlib.sha256(canonical).hexdigest()))
        lease = initial_lease(work, node, now=now, ttl=ttl)
        status, head = acquire_initial_lease(work, worker=node, now=now, ttl=ttl,
            expected_head=expected_head, read=read, execute=execute,
            authority_verified=authority_verified)
        if status != 'ACQUIRED':
            return (status, None)
        args = dict(worker=node, epoch=lease['epoch'], attempt=lease['attempt'],
                    now=now, target='DISPATCH_UNKNOWN')
        status, final_head = persist_lease_transition(work, lease, **args,
            expected_head=head, read=read, read_blob=read_blob, execute=execute,
            authority_verified=authority_verified)
        if status != 'TRANSITIONED':
            return (status, None)
        current = validate_lease(transition_lease(lease, work, **args), work)
        return ('PREPARED_NOT_DISPATCHED', dict(head=final_head, work=work, lease=current,
            inputs=dict(request_id=r['id'], source_sha=r['sha'], test=SELECTOR,
                        fce_correlation=correlation_title(work, current))))
    except (ValueError, TypeError, KeyError, OSError, RuntimeError):
        return ('HOLD_PATCH_PREPARATION', None)


def validate_patch_receipt(r, run, job, receipt, attestation, work, lease):
    """Check bindings after trusted acquisition; never authenticate input here."""
    m = r['patch_exec']
    if r.get('service') != 'DEV_TEST' or r.get('test') != 'patch_exec_alignment_fixture':
        raise ValueError('PATCH_EXEC_SELECTOR')
    if not r.get('dispatched_at') or r.get('requester') != m.get('actor'):
        raise ValueError('PATCH_EXEC_REQUEST')
    if run.get('status') != 'completed' or run.get('conclusion') != 'success':
        raise ValueError('PATCH_EXEC_RUN')
    for key in ('run_id', 'attempt'):
        if type(run.get(key)) is not int or run[key] <= 0 or job.get(key) != run[key]:
            raise ValueError('PATCH_EXEC_ATTEMPT')
    if run['attempt'] != 1:
        raise ValueError('PATCH_EXEC_BOOTSTRAP_ATTEMPT')
    if receipt.get('run_id') != run['run_id'] or receipt.get('attempt') != run['attempt']:
        raise ValueError('PATCH_EXEC_RECEIPT_ATTEMPT')
    if receipt.get('repository') != m.get('repository') or receipt.get('repository') != 'gattomarcomix/FloppyCert':
        raise ValueError('PATCH_EXEC_RECEIPT_REPOSITORY')
    if run.get('repository') != m.get('repository'):
        raise ValueError('PATCH_EXEC_RUN_REPOSITORY')
    if job.get('name') != receipt.get('job') or receipt.get('job') != 'dev-test':
        raise ValueError('PATCH_EXEC_RECEIPT_JOB')
    if r.get('run_id', run['run_id']) != run['run_id']:
        raise ValueError('PATCH_EXEC_DUPLICATE_RUN')
    if job.get('conclusion') != 'success' or type(job.get('job_id')) is not int or job['job_id'] <= 0:
        raise ValueError('PATCH_EXEC_JOB')
    expected = dict(request_id=r['id'], workflow_sha=run['revision'],
                    request_revision=run['revision'], head=r['sha'],
                    preimage=m['preimage'], patch_sha256=m['patch_sha256'])
    if r['sha'] != m['expected_head'] or any(receipt.get(k) != v for k,v in expected.items()):
        raise ValueError('PATCH_EXEC_IDENTITY')
    if receipt.get('live_head') != run['revision'] or receipt.get('publication_authorized') is not False:
        raise ValueError('PATCH_EXEC_SCOPE')
    if receipt.get('passed') is not True or type(receipt.get('exit_code')) is not int or receipt['exit_code'] != 0:
        raise ValueError('PATCH_EXEC_TEST')
    post = receipt.get('postimage', '')
    if (not isinstance(post, str) or not re.fullmatch('[0-9a-f]{40}', post)
            or post == m['preimage'] or post != m.get('expected_postimage')):
        raise ValueError('PATCH_EXEC_POSTIMAGE')
    binding = dict(expected, run_id=run['run_id'], attempt=run['attempt'],
                   job_id=job['job_id'], worker_workflow_sha=run['worker_workflow_sha'], postimage=post)
    from fc_dispatch_attestation import verify_preflight_attestation
    import hashlib
    canonical = json.dumps(dict(request_id=r['id'], patch_exec=m),
                           sort_keys=True, separators=(',', ':')).encode('ascii')
    if work != dict(schema_version=1, source=m['repository'], source_sha=r['sha'],
                    gate='PATCH_EXEC', config_digest=hashlib.sha256(canonical).hexdigest()):
        raise ValueError('PATCH_EXEC_WORK_BINDING')
    # This function is called only after the original authenticated reader.
    # Preflight never contains the final postimage.
    verify_preflight_attestation(work, lease, attestation, run_id=run['run_id'],
        authorized_workflow_sha=run['revision'], evidence_authenticated=True)
    return binding


def download_patch_artifact(node, suffix):
    """GitHub authenticated download; never forward token to signed URL."""
    import urllib.request, urllib.error, urllib.parse
    if node != 'gattomarcomix/FloppyCert' or not re.fullmatch(r'/actions/artifacts/[1-9][0-9]*/zip', suffix):
        raise ValueError('PATCH_EXEC_ARTIFACT_TARGET')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request('https://api.github.com/repos/' + node + suffix,
        headers={'Authorization': 'Bearer ' + token, 'User-Agent': 'FloppyCert-FCE',
                 'Accept': 'application/vnd.github+json'})
    try:
        from fc_api_budget import observe
        with observe('fc011_download_api', req, token) as record:
            response = opener.open(req, timeout=30)
            record(response)
    except urllib.error.HTTPError as error:
        with error:
            if error.code != 302:
                raise
            location = error.headers['Location']
        url = urllib.parse.urlsplit(location)
        if (url.scheme != 'https' or url.username or url.password or url.port not in (None, 443)
                or not url.hostname or not url.hostname.endswith('.blob.core.windows.net')):
            raise ValueError('PATCH_EXEC_ARTIFACT_REDIRECT')
        response = opener.open(location, timeout=30)
    with response:
        if response.status != 200:
            raise ValueError('PATCH_EXEC_ARTIFACT_HTTP')
        raw = response.read(1048577)
        if len(raw) > 1048576:
            raise ValueError('PATCH_EXEC_ARTIFACT_SIZE')
        return raw


def read_patch_artifact(request, run_id, artifact_id, expected_digest, *, read_metadata, download):
    """Acquire exact run artifact bytes; not proof of producing job or authority."""
    import hashlib, io, zipfile
    if type(run_id) is not int or run_id < 1 or type(artifact_id) is not int or artifact_id < 1:
        raise ValueError('PATCH_EXEC_ARTIFACT_ID')
    if not isinstance(expected_digest, str) or not re.fullmatch('sha256:[0-9a-f]{64}', expected_digest):
        raise ValueError('PATCH_EXEC_ARTIFACT_DIGEST')
    node = 'gattomarcomix/FloppyCert'
    suffix = '/actions/artifacts/' + str(artifact_id)
    def verify(meta):
        run = meta['workflow_run']
        if (meta.get('id') != artifact_id or meta.get('expired') is not False
                or meta.get('digest') != expected_digest or run.get('id') != run_id
                or meta.get('name') != 'fc011-patch-' + request['id'] + '-1'
                or run.get('head_branch') != 'main'):
            raise ValueError('PATCH_EXEC_ARTIFACT_METADATA')
        if type(meta.get('size_in_bytes')) is not int or not 0 < meta['size_in_bytes'] <= 1048576:
            raise ValueError('PATCH_EXEC_ARTIFACT_SIZE')
        return meta
    before = verify(read_metadata(node, suffix))
    raw = download(node, suffix + '/zip')
    if (type(raw) is not bytes or len(raw) != before['size_in_bytes']
            or 'sha256:' + hashlib.sha256(raw).hexdigest() != expected_digest):
        raise ValueError('PATCH_EXEC_ARTIFACT_BYTES')
    if verify(read_metadata(node, suffix)) != before:
        raise ValueError('PATCH_EXEC_ARTIFACT_DRIFT')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if (len(entries) != 1 or entries[0].filename != 'patch-exec-receipt.json'
                or entries[0].file_size > 65536 or entries[0].flag_bits & 1):
            raise ValueError('PATCH_EXEC_ARTIFACT_LAYOUT')
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError('PATCH_EXEC_ARTIFACT_DUPLICATE_KEY')
                result[key] = value
            return result
        receipt = json.loads(archive.read(entries[0]), object_pairs_hook=pairs)
    if (type(receipt) is not dict or receipt.get('run_id') != run_id
            or receipt.get('attempt') != 1 or receipt.get('repository') != node
            or receipt.get('request_id') != request['id']):
        raise ValueError('PATCH_EXEC_ARTIFACT_RECEIPT')
    return receipt


def download_patch_step_log(node, suffix):
    """Selective GitHub step log only; no fallback to whole-job logs."""
    import urllib.request, urllib.error, urllib.parse
    from fc_federated_identity import resolve_worker
    if resolve_worker(os.environ.get('GITHUB_REPOSITORY'), node) != node or not node or root != '/repos/' + node or not re.fullmatch(r'/actions/jobs/[1-9][0-9]*/steps/[1-9][0-9]*/logs', suffix):
        raise ValueError('PATCH_EXEC_STEP_TARGET')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request('https://api.github.com/repos/' + node + suffix,
        headers={'Authorization': 'Bearer ' + token, 'User-Agent': 'FloppyCert-FCE',
                 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2026-03-10'})
    try:
        from fc_api_budget import observe
        with observe('fc011_download_api', req, token) as record:
            response = opener.open(req, timeout=30)
            record(response)
    except urllib.error.HTTPError as error:
        with error:
            if error.code != 302:
                raise
            location = error.headers['Location']
        url = urllib.parse.urlsplit(location)
        if (url.scheme != 'https' or url.username or url.password or url.port not in (None, 443)
                or not url.hostname or not url.hostname.endswith('.blob.core.windows.net')):
            raise ValueError('PATCH_EXEC_STEP_REDIRECT')
        response = opener.open(location, timeout=30)
    with response:
        if response.status != 200:
            raise ValueError('PATCH_EXEC_STEP_HTTP')
        raw = response.read(16777217)
        if not raw or len(raw) > 16777216:
            raise ValueError('PATCH_EXEC_STEP_SIZE')
        return raw


def patch_step_log_reader(revision, workflow_blob, *, read_metadata, download, final=False):
    """Bind WESTA's original read_log interface to a selective step endpoint."""
    def read_log(node, run_id, job_id, attempt):
        if node != 'gattomarcomix/FloppyCert' or type(attempt) is not int or attempt != 1:
            raise ValueError('PATCH_EXEC_STEP_SCOPE')
        def observe():
            binding = read_patch_run_job(run_id, job_id, revision, workflow_blob,
                                         read_metadata=read_metadata)
            job = read_metadata(node, '/actions/jobs/' + str(job_id))
            if (job.get('id') != job_id or job.get('run_id') != run_id
                    or job.get('run_attempt') != attempt or job.get('head_sha') != revision
                    or job.get('name') != 'dev-test' or job.get('status') != 'completed'
                    or job.get('conclusion') != 'success'):
                raise ValueError('PATCH_EXEC_STEP_JOB_DRIFT')
            steps = job.get('steps')
            if type(steps) is not list or any(type(x) is not dict for x in steps):
                raise ValueError('PATCH_EXEC_STEP_LIST')
            numbers = [x.get('number') for x in steps]
            if any(type(n) is not int or n < 1 for n in numbers) or len(set(numbers)) != len(numbers):
                raise ValueError('PATCH_EXEC_STEP_NUMBER')
            name = 'Validate PATCH_EXEC final evidence' if final else 'Validate PATCH_EXEC dispatch identity'
            matches = [x for x in steps if x.get('name') == name]
            if final:
                uploads = [x for x in steps if x.get('name') == 'Upload PATCH_EXEC receipt (not WESTA attested)']
                if (len(uploads) != 1 or len(matches) != 1 or uploads[0].get('conclusion') != 'success'
                        or uploads[0].get('status') != 'completed' or matches[0]['number'] != uploads[0]['number'] + 1):
                    raise ValueError('PATCH_EXEC_UPLOAD_STEP_ORDER')
            if len(matches) != 1 or matches[0].get('status') != 'completed' or matches[0].get('conclusion') != 'success':
                raise ValueError('PATCH_EXEC_STEP_IDENTITY')
            return binding, matches[0]['number']
        before = observe()
        raw = download(node, '/actions/jobs/%d/steps/%d/logs' % (job_id, before[1]))
        if type(raw) is not bytes or not raw or len(raw) > 16777216 or observe() != before:
            raise ValueError('PATCH_EXEC_STEP_EVIDENCE_DRIFT')
        return raw
    return read_log


def parse_patch_final(raw, request, work, revision, run_id, job_id):
    """Final evidence from authenticated selective log, never from receipt."""
    import hashlib
    marker = 'FCE_PATCH_FINAL_V1 '
    if type(raw) is not bytes or not raw or len(raw) > 16777216:
        raise ValueError('PATCH_EXEC_FINAL_SIZE')
    lines = raw.decode('utf-8', errors='strict').splitlines()
    matches = []
    for line in lines:
        line = re.sub(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ', '', line)
        if line.startswith(marker):
            matches.append(line[len(marker):])
    if len(matches) != 1:
        raise ValueError('PATCH_EXEC_FINAL_COUNT')
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError('PATCH_EXEC_FINAL_DUPLICATE')
            out[k] = v
        return out
    obj = json.loads(matches[0], object_pairs_hook=unique)
    canonical = json.dumps(dict(request_id=request['id'], patch_exec=request['patch_exec']), sort_keys=True, separators=(',', ':')).encode('ascii')
    digest = hashlib.sha256(canonical).hexdigest()
    expected = dict(schema_version=1, repository='gattomarcomix/FloppyCert', workflow_sha=revision, request_id=request['id'], config_digest=digest, run_id=run_id, attempt=1, job_id=job_id, step='Validate PATCH_EXEC final evidence')
    if work.get('config_digest') != digest or type(obj) is not dict or set(obj) != set(expected) | {'artifact_id', 'artifact_digest'}:
        raise ValueError('PATCH_EXEC_FINAL_SCHEMA')
    if any(type(obj[k]) is not type(v) or obj[k] != v for k,v in expected.items()):
        raise ValueError('PATCH_EXEC_FINAL_BINDING')
    if type(obj['artifact_id']) is not int or obj['artifact_id'] < 1 or not isinstance(obj['artifact_digest'], str) or not re.fullmatch('sha256:[0-9a-f]{64}', obj['artifact_digest']):
        raise ValueError('PATCH_EXEC_FINAL_ARTIFACT')
    return obj


def read_patch_run_job(run_id, job_id, revision, workflow_blob, *, read_metadata):
    """Independent REST metadata; not proof of step log or artifact origin."""
    node = 'gattomarcomix/FloppyCert'
    if any(type(x) is not int or x < 1 for x in (run_id, job_id)):
        raise ValueError('PATCH_EXEC_RUN_JOB_ID')
    if any(not isinstance(x, str) or not re.fullmatch('[0-9a-f]{40}', x)
           for x in (revision, workflow_blob)):
        raise ValueError('PATCH_EXEC_WORKFLOW_ID')
    run = read_metadata(node, '/actions/runs/' + str(run_id))
    job = read_metadata(node, '/actions/jobs/' + str(job_id))
    workflow = read_metadata(node, '/contents/.github/workflows/fc011-devtest.yml?ref=' + revision)
    if (run.get('id') != run_id or run.get('run_attempt') != 1
            or run.get('repository', {}).get('full_name') != node
            or run.get('head_repository', {}).get('full_name') != node
            or run.get('head_sha') != revision or run.get('head_branch') != 'main'
            or run.get('path') != '.github/workflows/fc011-devtest.yml'
            or run.get('event') != 'workflow_dispatch'
            or run.get('status') != 'completed' or run.get('conclusion') != 'success'
            or workflow.get('sha') != workflow_blob):
        raise ValueError('PATCH_EXEC_RUN_METADATA')
    if (job.get('id') != job_id or job.get('run_id') != run_id
            or job.get('run_attempt') != 1 or job.get('head_sha') != revision
            or job.get('name') != 'dev-test' or job.get('status') != 'completed'
            or job.get('conclusion') != 'success'):
        raise ValueError('PATCH_EXEC_JOB_METADATA')
    return (dict(run_id=run_id, attempt=1, repository=node, revision=revision,
                 worker_workflow_sha=workflow_blob, status='completed', conclusion='success'),
            dict(job_id=job_id, run_id=run_id, attempt=1, name='dev-test', conclusion='success'))


def reconcile(r, *, patch_context=None):
    if r.get('test') == 'patch_exec_alignment_fixture' or 'patch_exec' in r:
        # A workflow conclusion alone cannot attest a patch transaction.
        # Do not publish a normal FC011 receipt for this experimental selector.
        if patch_context is None:
            r['hold_reason'] = 'PATCH_EXEC_WESTA_REQUIRED'
            return
        from fc_dispatch_job_evidence import verify_preflight_job
        from fc_work_lease import persist_attested_reconciliation
        from fc011_patch_g3 import guarded_execute
        from copy import deepcopy
        try:
            request = deepcopy(r)
            from fc011_patch_g3 import revalidate
            from fc011_patch_authenticated_read import bind_authenticated_readers, evidence_readers
            from fc011_patch_context_provenance import acquire_authenticated_operation
            from fc_remote_cas import graphql_execute
            from fc_work_lease import validate_work
            transport, check, prefix, credential = _patch_transport()
            revalidate(request, patch_context, rebuild=patch_g3_context)
            ctx = acquire_patch_authority(request, patch_context)
            node = request['patch_exec']['repository']
            repo = check(transport('GET', prefix, credential))
            if (repo.get('full_name') != node or repo.get('private') is not False
                    or repo.get('fork') is not False or not request.get('dispatched_at')):
                raise ValueError('PATCH_EXEC_CONTEXT_PROVENANCE_HOLD')
            read, read_blob = bind_authenticated_readers(api=transport, checked=check,
                root=prefix, token=credential)
            work = validate_work(dict(schema_version=1, gate='PATCH_EXEC', source=node,
                source_sha=request['sha'], config_digest=ctx['approval_scope']['config_digest']))
            now = int(time.time())
            lease = acquire_authenticated_operation(request, work, expected_head=ctx['expected_head'],
                read=read, now=now, allowed_states=('DISPATCH_UNKNOWN','RUN_BOUND'))
            from fc011_patch_g3 import execution_revision
            revision = execution_revision(request, ctx, lease, read, lambda base, tip:
                check(transport('GET', prefix+'/compare/'+base+'...'+tip, credential)))
            # The pinned execution revision must contain the same dispatch intent
            # and the original lease, even after the live lease becomes RUN_BOUND.
            from fc_blob_identity import git_blob_sha
            if not re.fullmatch('[a-f0-9]{40}', revision):
                raise ValueError('PATCH_EXEC_REVISION')
            def pinned(path):
                entry = read(node, '/contents/'+path+'?ref='+revision)
                data = read_blob(node, entry['sha'])
                if entry.get('type') != 'file' or entry.get('path') != path or git_blob_sha(data) != entry['sha']:
                    raise ValueError('PATCH_EXEC_PINNED_FILE')
                return data
            if git_blob_sha(pinned(REGISTRY)) != ctx['observed_request_blob']:
                raise ValueError('PATCH_EXEC_PINNED_QUEUE')
            original = dict(lease, state='DISPATCH_UNKNOWN', run_id=None)
            if pinned('registry/work_leases/'+lease['work_id']+'.json') != (
                    json.dumps(original, sort_keys=True, separators=(',', ':'))+'\n').encode():
                raise ValueError('PATCH_EXEC_PINNED_LEASE')
            def execute(query, variables):
                if (variables['input']['expectedHeadOid'] != ctx['expected_head']
                        or int(time.time()) >= min(ctx['approval_expiry'], lease['expires_at'])):
                    raise ValueError('PATCH_EXEC_STALE_RECONCILIATION')
                return graphql_execute(credential, query, variables)
            page, jobs = evidence_readers(read, revision)
            ctx.update(now=now, read=read, read_blob=read_blob, execute=execute,
                       read_page=page, read_jobs=jobs)
            expected_post = request['patch_exec'].get('expected_postimage')
            if not isinstance(expected_post, str) or not re.fullmatch('[0-9a-f]{40}', expected_post):
                r['hold_reason'] = 'PATCH_EXEC_EXPECTED_POSTIMAGE_REQUIRED'
                return
            def validate_final(work, current, evidence, att):
                rid = evidence['run_id']
                preflight_job = verify_preflight_job(work, current, rid,
                    read_jobs=ctx['read_jobs'], authority_verified=ctx['authority_verified'])
                def read_metadata(node, suffix):
                    if node != 'gattomarcomix/FloppyCert' or root != '/repos/' + node:
                        raise ValueError('PATCH_EXEC_METADATA_TARGET')
                    return checked(api('GET', root + suffix, token))
                run, job = read_patch_run_job(rid, preflight_job['job_id'], revision,
                    ctx['authorized_workflow_blob'], read_metadata=read_metadata)
                final_reader = patch_step_log_reader(revision, ctx['authorized_workflow_blob'],
                    read_metadata=read_metadata, download=download_patch_step_log, final=True)
                final = parse_patch_final(final_reader(current['worker'], rid, job['job_id'], 1),
                    request, work, revision, rid, job['job_id'])
                receipt = read_patch_artifact(request, rid, final['artifact_id'],
                    final['artifact_digest'], read_metadata=read_metadata,
                    download=download_patch_artifact)
                # Only the selective final step binds upload outputs to this job.
                if (final['job_id'] != preflight_job['job_id'] or
                        final['run_id'] != rid or final['attempt'] != preflight_job['run_attempt']):
                    raise ValueError('PATCH_EXEC_ARTIFACT_JOB_PROVENANCE_HOLD')
                from fc_dispatch_evidence import correlation_title
                metadata = read_metadata(node, '/actions/runs/' + str(rid))
                if metadata.get('display_title') != correlation_title(work, current):
                    raise ValueError('PATCH_EXEC_TITLE_DRIFT')
                if (run['run_id'] != rid or run['revision'] != revision
                        or job['job_id'] != preflight_job['job_id']):
                    raise ValueError('PATCH_EXEC_FINAL_PROVENANCE')
                binding = validate_patch_receipt(request, run, job, receipt, att, work, current)
                if binding['postimage'] != expected_post:
                    raise ValueError('PATCH_EXEC_EXPECTED_POSTIMAGE')
                binding['final_evidence'] = final
                return (binding, run, job, receipt)
            # WESTA re-reads both evidence sets before submitting the CAS.
            status, oid = persist_attested_reconciliation(work, lease,
                now=ctx['now'], expected_head=ctx['expected_head'], read=ctx['read'],
                read_blob=ctx['read_blob'], execute=guarded_execute(request, patch_context,
                    rebuild=patch_g3_context, execute=ctx['execute']), read_page=ctx['read_page'],
                read_jobs=ctx['read_jobs'], read_log=patch_step_log_reader(
                    revision, ctx['authorized_workflow_blob'],
                    read_metadata=lambda node, suffix: checked(api('GET', '/repos/' + node + suffix, token)),
                    download=download_patch_step_log),
                authorized_workflow_sha=revision, authority_verified=ctx['authority_verified'],
                validate_final=validate_final, patch_request=request)
            r['hold_reason'] = 'PATCH_EXEC_' + status
            return (status, oid)
        except Exception:
            r['hold_reason'] = 'PATCH_EXEC_EVIDENCE_UNVERIFIED'
        return
    rows = evidence(r)
    if not rows:
        r["classification"] = "DISPATCHED_UNCONFIRMED"
        return
    r.update(state="RUNNING", run_id=rows[0]["run_id"], evidence=rows, classification="AWAITING_RESULTS")
    if len(rows) != (1 if r["service"] == "DEV_TEST" else len(r["gates"])):
        return
    if any(x["status"] != "completed" or not x["conclusion"] for x in rows):
        return
    outcomes = {x["conclusion"] for x in rows}
    state = ("PASS" if outcomes == {"success"} else "FAIL" if "failure" in outcomes
             else "CANCELLED" if "cancelled" in outcomes else "INFRA_FAIL")
    receipt = {k: r[k] for k in ("service", "sha", "requester", "run_id", "evidence")}
    receipt.update(request_id=r["id"], state=state, test=r.get("test"), branch=r.get("branch"))
    publish(receipt)
    r.update(state=state, classification="RECEIPT_VERIFIED")


def dispatch(r, *, patch_context=None):
    if r.get('test') == 'patch_exec_alignment_fixture' or 'patch_exec' in r:
        from fc011_patch_authenticated_read import bind_authenticated_readers
        from fc011_patch_context_provenance import acquire_authenticated_operation
        from fc011_patch_g3 import guarded_execute, revalidate
        from fc_remote_cas import observe_remote_file, graphql_execute
        from fc_blob_identity import git_blob_sha
        transport, check, prefix, credential = _patch_transport()
        if not patch_context or r.get('state') != 'PENDING' or r.get('dispatched_at'):
            raise RuntimeError('PATCH_EXEC_BOOTSTRAP_HOLD')
        revalidate(r, patch_context, rebuild=patch_g3_context)
        ctx = acquire_patch_authority(r, patch_context)
        read, read_blob = bind_authenticated_readers(
            api=transport, checked=check, root=prefix, token=credential)
        node = 'gattomarcomix/FloppyCert'
        expected = ctx['expected_head']
        # Public hub only. Fail closed on missing visibility metadata.
        repository = check(transport('GET', prefix, credential))
        if repository.get('full_name') != node:
            raise ValueError('PATCH_EXEC_REPOSITORY_IDENTITY')
        if repository.get('private') is not False or repository.get('fork') is not False:
            raise RuntimeError('PATCH_EXEC_WORKFLOW_VISIBILITY_HOLD')
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError('PATCH_EXEC_DUPLICATE_KEY')
                result[key] = value
            return result
        def snapshot(path, pinned=None):
            head, blob = observe_remote_file(node, 'main', path, read)
            if head != expected or blob is None or (pinned is not None and blob != pinned):
                raise ValueError('PATCH_EXEC_SNAPSHOT_DRIFT')
            raw = read_blob(node, blob)
            if type(raw) is not bytes or git_blob_sha(raw) != blob:
                raise ValueError('PATCH_EXEC_SNAPSHOT_BLOB')
            return raw
        queue = json.loads(snapshot('registry/fc011_requests.json'), object_pairs_hook=pairs)
        rows = [row for row in queue['requests'] if row.get('id') == r['id']]
        if len(rows) != 1 or rows[0] != r:
            raise ValueError('PATCH_EXEC_REQUEST_SNAPSHOT')
        m = rows[0]['patch_exec']
        registry = json.loads(snapshot('registry/authorized_branches.json', m['registry_blob']), object_pairs_hook=pairs)
        from fc011_patch_contract import verified_image
        original = snapshot(m['path'])
        if git_blob_sha(original) != m['preimage']:
            raise ValueError('PATCH_EXEC_PREIMAGE')
        workflow = '.github/workflows/fc011-devtest.yml'
        snapshot(workflow, ctx['authorized_workflow_blob'])
        if expected != ctx['authorized_workflow_sha']:
            if not re.fullmatch('[a-f0-9]{40}', ctx['authorized_workflow_sha']):
                raise ValueError('PATCH_EXEC_REVISION')
            delta = check(transport('GET', prefix+'/compare/'+ctx['authorized_workflow_sha']+'...'+expected, credential))
            changes = delta['files']
            if (delta['status'] != 'ahead' or delta['merge_base_commit']['sha'] != ctx['authorized_workflow_sha']
                    or not 1 <= len(changes) <= 3 or any(
                        file['filename'] not in (REGISTRY, 'config/fc011_approval_index.json', ctx['approval_scope']['manifest_path'])
                        or file['status'] not in ('added','modified') for file in changes)):
                raise ValueError('PATCH_EXEC_APPROVED_BASE_DRIFT')
        verified_image(m, original)
        expiry = ctx['approval_expiry']

        def submit(query, variables):
            if int(time.time()) >= expiry:
                raise ValueError('PATCH_EXEC_AUTHORITY_EXPIRED')
            return graphql_execute(credential, query, variables)

        def execute(query, variables):
            # Second CAS pins the commit confirmed by acquire_initial_lease.
            pin = dict(patch_context, expected_head=variables['input']['expectedHeadOid'])
            return guarded_execute(r, pin, rebuild=patch_g3_context,
                                   execute=submit)(query, variables)

        now = int(time.time())
        pending = dict(r, classification='DISPATCHED_UNCONFIRMED', dispatched_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)))
        status, prepared = prepare_patch_dispatch(pending, expected_head=expected,
            now=now, ttl=expiry-now, read=read, read_blob=read_blob,
            execute=execute, registry=registry, authority_verified=ctx['authority_verified'])
        if status != 'PREPARED_NOT_DISPATCHED':
            return status, None
        revalidate(r, dict(patch_context, expected_head=prepared['head']), rebuild=patch_g3_context)
        current = acquire_authenticated_operation(r, prepared['work'],
            expected_head=prepared['head'], read=read, now=int(time.time()),
            allowed_states=('DISPATCH_UNKNOWN',))
        if current != prepared['lease'] or int(time.time()) >= expiry:
            raise ValueError('PATCH_EXEC_LEASE_CONTEXT_MISMATCH')
        # Worker admission reads the persisted row. Fence it before the sole POST.
        from fc_remote_cas import remote_file_transaction
        rows[0].update(pending)
        payload = (json.dumps(queue, indent=2, allow_nan=False)+'\n').encode()
        status, oid = remote_file_transaction(node, 'main', REGISTRY, prepared['head'],
            ctx['observed_request_blob'], payload, 'FC011 mark dispatch intent', read, execute)
        if status != 'COMMITTED':
            return status, None
        revalidate(pending, dict(patch_context, expected_head=oid), rebuild=patch_g3_context)
        if acquire_authenticated_operation(pending, prepared['work'], expected_head=oid,
                read=read, now=int(time.time()), allowed_states=('DISPATCH_UNKNOWN',)) != current:
            raise ValueError('PATCH_EXEC_LEASE_CONTEXT_MISMATCH')
        if int(time.time()) >= min(expiry, current['expires_at']):
            raise ValueError('PATCH_EXEC_EXPIRED')
        from fc011_patch_g3 import execution_revision
        if execution_revision(pending, dict(ctx, expected_head=oid, observed_request_blob=git_blob_sha(payload)),
                current, read, lambda base, tip: check(transport('GET', prefix+'/compare/'+base+'...'+tip, credential))) != oid:
            raise ValueError('PATCH_EXEC_CAS_LINEAGE')
        revalidate(pending, dict(patch_context, expected_head=oid), rebuild=patch_g3_context)
        if int(time.time()) >= min(expiry, current['expires_at']):
            raise ValueError('PATCH_EXEC_EXPIRED')
        try:
            response = dispatch_dev(prepared['inputs'])
        except (OSError, ValueError, RuntimeError):
            return 'DISPATCH_UNKNOWN', None
        return ('SUBMITTED' if response.get('_status') == 204 else 'DISPATCH_UNKNOWN'), oid
    if r["service"] == "CERT":
        if os.getenv("FC008_OWNER_APPROVED") != "true":
            raise RuntimeError("FC011 owner approval required")
        accepted = {}
        for gate in r["gates"]:
            inputs = {"source_sha": r["sha"]}
            if gate == "PERF" and r.get("parent_sha"):
                inputs["parent_sha"] = r["parent_sha"]
            response = api("POST", root + "/actions/workflows/" + GATES[gate] + "/dispatches",
                           token, {"ref": "main", "inputs": inputs})
            accepted[gate] = response.get("_status", 0)
        complete = all(status == 204 for status in accepted.values())
        return {"_status": 204 if complete else 202, "gate_dispatches": accepted}
    return dispatch_dev(dict(request_id=r["id"], source_sha=r["sha"], test=r.get("test", "")))


def dispatch_dev(inputs):
    return api("POST", root + "/actions/workflows/" + DEV + "/dispatches", token,
               {"ref": "main", "inputs": inputs})


def existing_cert_runs(request):
    """Conservative local-history check; never infer certification from a title."""
    commit = checked(api("GET", "/repos/" + SOURCE + "/commits/" + request["sha"],
                         os.environ["FLOPPYC_REPO_TOKEN"]))
    if commit.get("sha") != request["sha"]:
        raise RuntimeError("source SHA mismatch")
    since = commit["commit"]["committer"]["date"]
    found = {}
    for gate in request["gates"]:
        titles = [gate + " SHA " + request["sha"]]
        if gate == "PERF":
            titles.append("Paired PERF request " + request["sha"])
        matches = runs(GATES[gate], titles, since, ">=" + since)
        if matches:
            found[gate] = [dict(run_id=row["id"], attempt=row["run_attempt"],
                                url=row["html_url"], status=row["status"],
                                conclusion=row["conclusion"], revision=row["head_sha"],
                                title=row["display_title"],
                                evidence_state="UNVERIFIED")
                           for row in sorted(matches, key=lambda x: x["id"])]
    return found


def valid_cert_manifest(request):
    try:
        certification_keys(request)
    except (ValueError, TypeError):
        return False
    return True


def patch_poll_filter(checkout, env):
    """Negative filter only. An eligible row must still pass live G3 and CAS."""
    from fc011_approval_provider import deployment_approval_lookup, permits_patch
    from fc011_patch_g3 import INDEX, PIN, pertinent
    document = json.loads((checkout / REGISTRY).read_bytes())
    pending = {r['id']: r for r in document['requests'] if pertinent(r)}
    if not pending:
        return set(), 'IDLE'
    index = json.loads((checkout / INDEX).read_bytes())
    if index == {'schema_version': 1, 'approvals': []}:
        return set(), 'WAIT_APPROVAL'
    if not env.get(PIN) or not env.get('FC011_PIN_READ_TOKEN'):
        return set(), 'WAIT_LIVE_PIN'
    lookup = deployment_approval_lookup(checkout, env)
    ready = set()
    for rid in pending:
        entry = lookup(rid)
        if permits_patch(entry, pending[rid]):
            ready.add(rid)
    return ready, 'VERIFY_LIVE' if ready else 'WAIT_APPROVAL'


def process():
    # Routing only. Both invocations retain the existing admission checks.
    scope = os.environ.get('FC011_QUEUE_SCOPE', 'all')
    if scope not in ('patch', 'ordinary', 'all'):
        raise ValueError('FC011_QUEUE_SCOPE')
    eligible = None
    if scope == 'patch':
        try:
            eligible, phase = patch_poll_filter(Path(__file__).resolve().parents[1], os.environ)
        except (ValueError, KeyError, TypeError, OSError, AttributeError):
            print('::warning::PATCH_EXEC invalid local snapshot or approval pin')
            return
        print('PATCH_EXEC', phase)
        if not eligible:
            return
    data, version = remote(REGISTRY)
    queue = data["requests"]
    ids = Counter(r["id"] for r in queue)
    if any(n != 1 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", i)
           for i, n in ids.items()):
        raise RuntimeError("duplicate or invalid id")
    for r in queue:
        if r["state"] not in ("PENDING", "RUNNING", "DISPATCHED_UNCONFIRMED", "SUSPENDED"):
            continue
        is_patch = r.get('test') == 'patch_exec_alignment_fixture' or 'patch_exec' in r
        if scope != 'all' and is_patch != (scope == 'patch'):
            continue
        before = dict(r)
        if is_patch:
            if eligible is not None and r['id'] not in eligible:
                continue
            # Admission is read-only until G3 returns a verified context.
            # Never convert an incomplete context into write or dispatch authority.
            try:
                from fc011_patch_g3 import pertinent
                if not pertinent(r):
                    continue
                ctx = patch_g3_context(r)
                if (type(ctx) is not dict or not isinstance(ctx.get('expected_head'), str)
                        or not isinstance(ctx.get('authorized_workflow_sha'), str)
                        or not isinstance(ctx.get('authorized_workflow_blob'), str)):
                    raise ValueError('PATCH_EXEC_G3_CONTEXT_INCOMPLETE')
                if r.get('dispatched_at'):
                    outcome = reconcile(r, patch_context=ctx)
                else:
                    outcome = dispatch(r, patch_context=ctx)
                status = outcome[0] if isinstance(outcome, tuple) and outcome else 'HOLD'
                if not isinstance(status, str) or not re.fullmatch('[A-Z_]{1,64}', status):
                    status = 'HOLD'
                print('PATCH_EXEC', r['id'], status)
            except Exception as exc:
                reason = str(exc) if isinstance(exc, ValueError) else ''
                if reason not in {'G3_PIN_TOKEN_ABSENT', 'G3_PIN_UNAVAILABLE', 'G3_PIN_INVALID',
                                  'G3_PIN_DRIFT', 'G3_APPROVAL_ABSENT', 'G3_INDEX_DRIFT',
                                  'PATCH_EXEC_AUTHORITY_EXPIRED', 'PATCH_EXEC_AUTHORITY_BINDING'}:
                    reason = 'PATCH_EXEC_G3_AUTHORITY_UNVERIFIED_HOLD'
                print('::warning::PATCH_EXEC', r['id'], reason)
            continue
        cert = r["service"] == "CERT"
        sha = r.get("sha", "")
        if not re.fullmatch("[0-9a-f]{40}", sha or ""):
            r["hold_reason"] = "missing_or_invalid_sha"
        elif r.get("request_id", r["id"]) != r["id"] or not r.get("requester"):
            r["hold_reason"] = "invalid_identity"
        elif cert and (not valid_cert_manifest(r)
                       or sum(x.get("sha") == sha and x["service"] == "CERT"
                              for x in queue) != 1):
            r["hold_reason"] = "missing_gates_or_ambiguous_cert"
        elif not cert and (r["service"] != "DEV_TEST" or r.get("test", "") not in DEV_TEST_SELECTORS):
            r["hold_reason"] = "unsupported_test"
        elif r.get("dispatched_at"):
            r.pop("hold_reason", None)
            reconcile(r)
        elif cert and os.getenv("FC008_OWNER_APPROVED") != "true":
            r["hold_reason"] = "owner_poll_required"
        elif r.get("run_id") or r["state"] in ("RUNNING", "DISPATCHED_UNCONFIRMED"):
            r["hold_reason"] = "missing_dispatch_time"
        elif not r.get("branch") or r.get("repository") != SOURCE:
            r["hold_reason"] = "missing_source_manifest"
        else:
            branch = urllib.parse.quote(r["branch"], safe="")
            if not cert and DEV_SOURCE_POLICY == "historical_commit":
                src = checked(api("GET", "/repos/"+SOURCE+"/commits/"+sha, os.environ["FLOPPYC_REPO_TOKEN"]))
                valid_source = src.get("sha") == sha
            else:
                src = checked(api("GET", "/repos/"+SOURCE+"/branches/"+branch, os.environ["FLOPPYC_REPO_TOKEN"]))
                valid_source = src["name"] == r["branch"] and src["commit"]["sha"] == sha
            if not valid_source:
                r["hold_reason"] = "source_head_mismatch"
            else:
                if cert:
                    existing = existing_cert_runs(r)
                    if existing:
                        r.update(hold_reason="existing_cert_runs_require_acquisition", existing_gate_runs=existing)
                        if before != r:
                            version = write(REGISTRY, data, version)
                        continue
                r.pop("hold_reason", None)
                r.update(state="PENDING", classification="DISPATCHED_UNCONFIRMED",
                         dispatched_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
                version = write(REGISTRY, data, version)
                response = dispatch(r)
                status = response.get("_status", 0)
                if status in (400, 401, 403, 404, 422):
                    r.pop("dispatched_at")
                    r.update(classification="REJECTED", last_error=status,
                             last_error_body=(response.get("_body", "") or "")[:1000])
                elif status == 204:
                    r["classification"] = "DISPATCH_ACCEPTED"
                    if cert:
                        r["gate_dispatches"] = response.get("gate_dispatches", {})
                elif status == 202 and cert:
                    r["classification"] = "DISPATCH_PARTIAL"
                    r["gate_dispatches"] = response.get("gate_dispatches", {})
                else:
                    continue
        if before != r:
            version = write(REGISTRY, data, version)


if __name__ == "__main__":
    import urllib.parse
    repo = os.environ["GITHUB_REPOSITORY"]
    if (sys.argv[1:] not in (["process"], ["private-preflight"]) or os.environ["GITHUB_REF"] != "refs/heads/main"
            or repo not in {"gattomarcomix/FloppyCert" + suffix for suffix in ("", "-A", "-B", "-C")}):
        sys.exit("BG001")
    if sys.argv[1] == "private-preflight":
        try:
            poll_private()
        except Exception:
            sys.exit("FC011 private preflight failed")
    else:
        root = "/repos/" + repo
        token = os.environ["GITHUB_TOKEN"]
        process()
