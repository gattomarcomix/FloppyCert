"""Read bounded raw job logs; does not establish step-level provenance."""
import urllib.request
import urllib.error
from urllib.parse import urlsplit
from fc_federated_identity import is_federated_worker
from fc_dispatch_log_evidence import MAX_LOG

CHUNK = 65536


def dispatch_log_reader(token, *, read_jobs, workflow):
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("DISPATCH_LOG_TOKEN")

    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(RejectRedirect())

    def read_log(worker, run_id, job_id, attempt):
        if (not is_federated_worker(worker)
                or type(run_id) is not int or run_id < 1
                or type(job_id) is not int or job_id < 1
                or type(attempt) is not int or attempt != 1):
            raise ValueError("DISPATCH_LOG_TARGET")

        def observe():
            rows = read_jobs(worker, workflow, run_id, attempt)
            matches = [row for row in rows if row.get("id") == job_id]
            if len(matches) != 1:
                raise ValueError("DISPATCH_LOG_JOB")
            row = matches[0]
            if (row.get("run_id") != run_id or row.get("run_attempt") != attempt
                    or row.get("status") != "completed"):
                raise ValueError("DISPATCH_LOG_JOB_IDENTITY")
            return row

        before = observe()
        url = "https://api.github.com/repos/"+worker+"/actions/jobs/"+str(job_id)+"/logs"
        request = urllib.request.Request(url, headers={
            "Authorization": "Bearer "+token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FCE"})
        try:
            with opener.open(request, timeout=30):
                raise ValueError("DISPATCH_LOG_EXPECT_REDIRECT")
        except urllib.error.HTTPError as error:
            try:
                if error.code != 302 or error.geturl() != url:
                    raise ValueError("DISPATCH_LOG_HTTP")
                location = error.headers.get("Location")
            finally:
                error.close()
        if type(location) is not str or any(ord(c)<33 or ord(c)>126 for c in location):
            raise ValueError("DISPATCH_LOG_LOCATION")
        target = urlsplit(location)
        host = target.hostname or ""
        if (target.scheme != "https" or target.username is not None
                or target.password is not None or target.port not in (None, 443)
                or target.fragment or not (
                    host.endswith(".blob.core.windows.net")
                    or host.endswith(".actions.githubusercontent.com"))):
            raise ValueError("DISPATCH_LOG_DOWNLOAD_HOST")
        download = urllib.request.Request(location, headers={"User-Agent": "FloppyCert-FCE"})
        chunks, size = [], 0
        try:
            with opener.open(download, timeout=30) as response:
                if response.status != 200 or response.geturl() != location:
                    raise ValueError("DISPATCH_LOG_DOWNLOAD")
                while True:
                    chunk = response.read(CHUNK)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_LOG:
                        raise ValueError("DISPATCH_LOG_SIZE")
                    chunks.append(chunk)
        except (urllib.error.URLError, OSError):
            raise ValueError("DISPATCH_LOG_DOWNLOAD_FAILED") from None
        if observe() != before:
            raise ValueError("DISPATCH_LOG_JOB_DRIFT")
        return b"".join(chunks)

    return read_log
