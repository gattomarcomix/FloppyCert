"""Read an exact run-attempt archive and isolate the authorized step."""
import urllib.request
import urllib.error
from urllib.parse import urlsplit
from fc_federated_identity import is_federated_worker
from fc_dispatch_evidence import WORKFLOWS
from fc_dispatch_step_log import extract_step_log, MAX_ARCHIVE


def dispatch_archive_reader(token, *, read_jobs, gate):
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("ARCHIVE_TOKEN")
    if gate not in WORKFLOWS:
        raise ValueError("ARCHIVE_GATE")

    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(RejectRedirect())

    def read_log(worker, run_id, job_id, attempt):
        if (not is_federated_worker(worker)
                or type(run_id) is not int or run_id < 1
                or type(job_id) is not int or job_id < 1
                or type(attempt) is not int or attempt != 1):
            raise ValueError("ARCHIVE_TARGET")

        def observe():
            rows = read_jobs(worker, WORKFLOWS[gate], run_id, attempt)
            matches = [r for r in rows if r.get("id") == job_id]
            if len(matches) != 1:
                raise ValueError("ARCHIVE_JOB")
            row = matches[0]
            if (row.get("run_id") != run_id or row.get("run_attempt") != attempt
                    or row.get("status") != "completed"):
                raise ValueError("ARCHIVE_JOB_IDENTITY")
            return rows, row

        before, job = observe()
        if sum(r.get("name") == job.get("name") for r in before) != 1:
            raise ValueError("ARCHIVE_JOB_NAME_AMBIGUOUS")
        url = ("https://api.github.com/repos/"+worker+"/actions/runs/"
               +str(run_id)+"/attempts/"+str(attempt)+"/logs")
        request = urllib.request.Request(url, headers={
            "Authorization": "Bearer "+token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FCE"})
        try:
            with opener.open(request, timeout=30):
                raise ValueError("ARCHIVE_EXPECT_REDIRECT")
        except urllib.error.HTTPError as error:
            try:
                if error.code != 302 or error.geturl() != url:
                    raise ValueError("ARCHIVE_HTTP")
                location = error.headers.get("Location")
            finally:
                error.close()
        if type(location) is not str or any(ord(c)<33 or ord(c)>126 for c in location):
            raise ValueError("ARCHIVE_LOCATION")
        target = urlsplit(location)
        host = target.hostname or ""
        if (target.scheme != "https" or target.username is not None
                or target.password is not None or target.port not in (None, 443)
                or target.fragment or not (
                    host.endswith(".blob.core.windows.net")
                    or host.endswith(".actions.githubusercontent.com"))):
            raise ValueError("ARCHIVE_DOWNLOAD_HOST")
        download = urllib.request.Request(location, headers={"User-Agent": "FloppyCert-FCE"})
        data = bytearray()
        try:
            with opener.open(download, timeout=30) as response:
                if response.status != 200 or response.geturl() != location:
                    raise ValueError("ARCHIVE_DOWNLOAD")
                while True:
                    chunk = response.read(65536)
                    if not chunk:
                        break
                    if len(data)+len(chunk) > MAX_ARCHIVE:
                        raise ValueError("ARCHIVE_SIZE")
                    data.extend(chunk)
        except (urllib.error.URLError, OSError):
            raise ValueError("ARCHIVE_DOWNLOAD_FAILED") from None
        if observe()[0] != before:
            raise ValueError("ARCHIVE_JOB_DRIFT")
        return extract_step_log(bytes(data), gate=gate, job=job,
                                archive_authenticated=True)

    return read_log
