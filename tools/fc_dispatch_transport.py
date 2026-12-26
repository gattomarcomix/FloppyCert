"""Read-only authenticated GitHub workflow pagination; no dispatch."""
import json
import urllib.request
import urllib.error
from fc_federated_identity import is_federated_worker
from fc_dispatch_evidence import WORKFLOWS


def workflow_page_reader(token):
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("DISPATCH_TRANSPORT_TOKEN")

    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(RejectRedirect())

    def read_page(worker, workflow, cursor):
        if not is_federated_worker(worker) or workflow not in WORKFLOWS.values():
            raise ValueError("DISPATCH_TRANSPORT_TARGET")
        if cursor is None:
            page = 1
        elif type(cursor) is str and cursor.isascii() and cursor.isdecimal() and len(cursor)<=12:
            page = int(cursor)
            if page < 2 or str(page) != cursor:
                raise ValueError("DISPATCH_TRANSPORT_CURSOR")
        else:
            raise ValueError("DISPATCH_TRANSPORT_CURSOR")
        base = "https://api.github.com/repos/" + worker + "/actions/workflows/" + workflow + "/runs"
        url = base + "?per_page=100&page=" + str(page)
        request = urllib.request.Request(url, method="GET", headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FCE"})
        try:
            with opener.open(request, timeout=30) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError("DISPATCH_TRANSPORT_RESPONSE")
                data = json.load(response)
                links = response.headers.get_all("Link") or []
        except urllib.error.HTTPError as error:
            error.close()
            raise RuntimeError("DISPATCH_TRANSPORT_HTTP") from None
        except (OSError, ValueError):
            raise RuntimeError("DISPATCH_TRANSPORT_UNVERIFIED") from None
        if type(data) is not dict:
            raise ValueError("DISPATCH_TRANSPORT_BODY")
        rows, total = data.get("workflow_runs"), data.get("total_count")
        if type(rows) is not list or type(total) is not int or total < 0:
            raise ValueError("DISPATCH_TRANSPORT_BODY")
        offset = (page-1)*100
        if len(rows) != min(100, max(0, total-offset)):
            raise ValueError("DISPATCH_TRANSPORT_INCOMPLETE")
        # Require a consistent count across this sequential scan.
        key = (worker, workflow)
        if page == 1:
            counts[key] = total
        elif counts.get(key) != total:
            raise ValueError("DISPATCH_TRANSPORT_DRIFT")
        more = offset+len(rows) < total
        next_links = [part for header in links for part in header.split(",")
                      if 'rel="next"' in part]
        if len(next_links) != int(more):
            raise ValueError("DISPATCH_TRANSPORT_LINK")
        if more:
            # Never follow a server-supplied URL with credentials.
            return rows, str(page+1)
        counts.pop(key, None)
        return rows, None

    counts = {}
    return read_page


def active_workflow_page_reader(token, *, monotonic=None, budget=90):
    """Bounded, status-filtered GET transport for shadow load observation.

    Cursor encodes status index and page; never follows remote URLs.
    Reject counts at the GitHub filtered-search cap rather than infer zero.
    """
    from fc_federated_load import ACTIVE
    from fc_dispatch_git_reader import unique_pairs, reject_constant
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("LOAD_TOKEN")
    import time
    import math
    if type(budget) not in (int, float) or not math.isfinite(budget) or not 0 < budget <= 120:
        raise ValueError("LOAD_BUDGET")
    monotonic = time.monotonic if monotonic is None else monotonic
    started = monotonic()
    last = started
    def remaining():
        nonlocal last
        now = monotonic()
        if not math.isfinite(now) or not math.isfinite(started) or now < last or now-started >= budget:
            raise ValueError("LOAD_DEADLINE")
        last = now
        return budget-(now-started)
    statuses = sorted(ACTIVE)
    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(RejectRedirect())
    counts = {}
    def read_page(worker, workflow, cursor):
        if not is_federated_worker(worker) or workflow not in WORKFLOWS.values():
            raise ValueError("LOAD_TARGET")
        if cursor is None:
            index, page = 0, 1
        else:
            if type(cursor) is not str or len(cursor)>5:
                raise ValueError("LOAD_CURSOR")
            index, page = map(int, cursor.split(":"))
            if cursor != f"{index}:{page}" or not 0<=index<len(statuses) or not 1<=page<=10:
                raise ValueError("LOAD_CURSOR")
        status = statuses[index]
        url = ("https://api.github.com/repos/" + worker + "/actions/workflows/" +
               workflow + "/runs?status=" + status + "&per_page=100&page=" + str(page))
        request = urllib.request.Request(url, method="GET", headers={
            "Authorization":"Bearer "+token, "Accept":"application/vnd.github+json",
            "X-GitHub-Api-Version":"2022-11-28", "User-Agent":"FloppyCert-FCE"})
        try:
            with opener.open(request, timeout=min(10, remaining())) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError("LOAD_RESPONSE")
                chunks = []
                size = 0
                while True:
                    remaining()
                    chunk = response.read(min(65536, 16*1024*1024+1-size))
                    remaining()
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > 16*1024*1024:
                        raise ValueError("LOAD_SIZE")
                    chunks.append(chunk)
                raw = b"".join(chunks)
                if len(raw)>16*1024*1024:
                    raise ValueError("LOAD_SIZE")
                data = json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
                links = response.headers.get_all("Link") or []
        except Exception:
            raise RuntimeError("LOAD_TRANSPORT_UNVERIFIED") from None
        remaining()
        rows, total = data.get("workflow_runs"), data.get("total_count")
        if type(total) is not int or not 0<=total<1000 or type(rows) is not list:
            raise ValueError("LOAD_COUNT")
        offset = (page-1)*100
        if len(rows)!=min(100,max(0,total-offset)) or any(
                type(row) is not dict or row.get("status")!=status for row in rows):
            raise ValueError("LOAD_INCOMPLETE")
        key = (worker, workflow, status)
        if page == 1:
            counts[key] = total
        elif counts.get(key)!=total:
            raise ValueError("LOAD_DRIFT")
        more = offset+len(rows)<total
        if sum('rel="next"' in part for header in links for part in header.split(",")) != int(more):
            raise ValueError("LOAD_LINK")
        if more:
            return rows, f"{index}:{page+1}"
        counts.pop(key, None)
        return rows, f"{index+1}:1" if index+1<len(statuses) else None
    return read_page
