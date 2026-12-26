"""Workflow entry point for federated dispatch identity preflight."""
import argparse
import os
import json
import re
import sys
from fc_dispatch_git_reader import dispatch_git_readers
from fc_dispatch_policy import read_dispatch_identity
from fc_federated_identity import HUB
from fc_work_lease import GATES


def preflight(gate, env, *, emit=None):
    correlation = env.get("FCE_CORRELATION", "")
    if not correlation:
        return "LEGACY"
    if env.get("GITHUB_EVENT_NAME") != "workflow_dispatch" or env.get("GITHUB_REF") != "refs/heads/main":
        raise ValueError("DISPATCH_PREFLIGHT_CONTEXT")
    if env.get("GITHUB_RUN_ATTEMPT") != "1":
        raise ValueError("DISPATCH_PREFLIGHT_ATTEMPT")
    read, read_blob = dispatch_git_readers(env.get("FCE_HUB_READ_TOKEN"))
    ref = read(HUB, "/git/ref/heads/main")
    if ref["ref"] != "refs/heads/main" or ref["object"]["type"] != "commit":
        raise ValueError("DISPATCH_PREFLIGHT_REF")
    identity = read_dispatch_identity(expected_head=ref["object"]["sha"],
        source_sha=env.get("FCE_SOURCE_SHA"), gate=gate,
        config_digest=env.get("FCE_CONFIG_DIGEST"),
        worker=env.get("GITHUB_REPOSITORY"), correlation=correlation,
        read=read, read_blob=read_blob)
    if emit is not None:
        from fc_dispatch_attestation import preflight_attestation
        run = env.get("GITHUB_RUN_ID", "")
        if not re.fullmatch(r"[1-9][0-9]*", run):
            raise ValueError("DISPATCH_PREFLIGHT_RUN")
        work, lease = identity
        evidence = preflight_attestation(work, lease, run_id=int(run),
                                         workflow_sha=env.get("GITHUB_SHA"))
        emit(json.dumps(evidence, sort_keys=True, separators=(",", ":")))
    return "IDENTITY_VERIFIED"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", required=True, choices=GATES)
    parser.add_argument("--emit-attestation", action="store_true")
    args = parser.parse_args()
    try:
        if args.emit_attestation:
            result = preflight(args.gate, os.environ,
                               emit=lambda raw: print("FCE_ATTESTATION_V1 " + raw))
        else:
            result = preflight(args.gate, os.environ)
    except Exception:
        # Never print tokens, remote bodies or untrusted input.
        print("BLOCKED_FCE_DISPATCH_PREFLIGHT", file=sys.stderr)
        return 1
    print("FCE_PREFLIGHT_" + result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
