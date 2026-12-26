"""Authenticated, read-only Git object transport for central dispatch evidence."""
import base64
import json
import re
import urllib.request
import urllib.error
from fc_federated_identity import HUB
from fc_blob_identity import git_blob_sha

OBJECT_PATH = re.compile(r"/git/(?:commits|trees|blobs)/[0-9a-f]{40}")
MAX_RESPONSE = 16 * 1024 * 1024


def dispatch_git_readers(token):
    """Return repository-scoped metadata and verified raw blob readers.

    Oversized responses fail closed; this is not a general large-file reader.
    """
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("DISPATCH_GIT_TOKEN")

    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(RejectRedirect())

    def read(repository, suffix):
        if repository != HUB or type(suffix) is not str or (
                suffix != "/git/ref/heads/main" and not OBJECT_PATH.fullmatch(suffix)):
            raise ValueError("DISPATCH_GIT_TARGET")
        url = "https://api.github.com/repos/" + HUB + suffix
        request = urllib.request.Request(url, method="GET", headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FCE"})
        try:
            with opener.open(request, timeout=30) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError("DISPATCH_GIT_RESPONSE")
                raw = response.read(MAX_RESPONSE + 1)
                if len(raw) > MAX_RESPONSE:
                    raise ValueError("DISPATCH_GIT_RESPONSE_LIMIT")
                data = json.loads(raw, object_pairs_hook=unique_pairs,
                                  parse_constant=reject_constant)
        except urllib.error.HTTPError as error:
            error.close()
            raise RuntimeError("DISPATCH_GIT_HTTP") from None
        except (OSError, ValueError):
            raise RuntimeError("DISPATCH_GIT_UNVERIFIED") from None
        if type(data) is not dict:
            raise ValueError("DISPATCH_GIT_BODY")
        if suffix != "/git/ref/heads/main" and data.get("sha") != suffix.rsplit("/", 1)[1]:
            raise ValueError("DISPATCH_GIT_OBJECT_ID")
        return data

    def read_blob(repository, oid):
        if type(oid) is not str or not re.fullmatch(r"[0-9a-f]{40}", oid):
            raise ValueError("DISPATCH_GIT_BLOB_ID")
        data = read(repository, "/git/blobs/" + oid)
        size, encoded = data.get("size"), data.get("content")
        if (data.get("encoding") != "base64" or type(size) is not int
                or size < 0 or type(encoded) is not str):
            raise ValueError("DISPATCH_GIT_BLOB_SCHEMA")
        raw = base64.b64decode(encoded.replace("\n", ""), validate=True)
        if len(raw) != size or git_blob_sha(raw) != oid:
            raise ValueError("DISPATCH_GIT_BLOB_MISMATCH")
        return raw

    return read, read_blob


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("DISPATCH_GIT_DUPLICATE_FIELD")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("DISPATCH_GIT_CONSTANT")
