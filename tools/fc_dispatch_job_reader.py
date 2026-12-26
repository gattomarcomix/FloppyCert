"""Read authenticated, complete job pages for an exact workflow run."""
import json
import urllib.request
from fc_federated_identity import is_federated_worker
from fc_dispatch_evidence import WORKFLOWS
from fc_dispatch_git_reader import unique_pairs, reject_constant, MAX_RESPONSE


def dispatch_job_reader(token):
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise ValueError("DISPATCH_JOB_TOKEN")

    class RejectRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(RejectRedirect())

    def get(url):
        request = urllib.request.Request(url, method="GET", headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FCE"})
        with opener.open(request, timeout=30) as response:
            if response.status != 200 or response.geturl() != url:
                raise ValueError("DISPATCH_JOB_HTTP")
            raw = response.read(MAX_RESPONSE+1)
            if len(raw) > MAX_RESPONSE:
                raise ValueError("DISPATCH_JOB_RESPONSE_LIMIT")
            data = json.loads(raw, object_pairs_hook=unique_pairs,
                              parse_constant=reject_constant)
        if type(data) is not dict:
            raise ValueError("DISPATCH_JOB_BODY")
        return data

    def read_jobs(worker, workflow, run_id, attempt):
        if (not is_federated_worker(worker) or workflow not in WORKFLOWS.values()
                or type(run_id) is not int or run_id < 1
                or type(attempt) is not int or attempt != 1):
            raise ValueError("DISPATCH_JOB_TARGET")
        base = "https://api.github.com/repos/" + worker + "/actions"
        def verify_run():
            run = get(base + "/runs/" + str(run_id))
            repository = run.get("repository")
            if (type(run.get("id")) is not int or run["id"] != run_id
                    or type(repository) is not dict or repository.get("full_name") != worker
                    or run.get("path") != ".github/workflows/" + workflow
                    or run.get("event") != "workflow_dispatch"
                    or run.get("head_branch") != "main"
                    or type(run.get("run_attempt")) is not int or run["run_attempt"] != attempt
                    or type(run.get("workflow_id")) is not int or run["workflow_id"] < 1):
                raise ValueError("DISPATCH_JOB_RUN_IDENTITY")
            return run["workflow_id"], run.get("head_sha")
        identity = verify_run()
        endpoint = base + "/runs/" + str(run_id) + "/attempts/1/jobs"
        page, total, rows, seen = 1, None, [], set()
        while True:
            data = get(endpoint + "?per_page=100&page=" + str(page))
            count, jobs = data.get("total_count"), data.get("jobs")
            if (type(count) is not int or count < 0 or count > 10000
                    or type(jobs) is not list
                    or (total is not None and total != count)):
                raise ValueError("DISPATCH_JOB_PAGE")
            total = count
            if len(jobs) != min(100, total-len(rows)):
                raise ValueError("DISPATCH_JOB_PAGE_LENGTH")
            for job in jobs:
                if type(job) is not dict:
                    raise ValueError("DISPATCH_JOB_ROW")
                oid = job.get("id")
                if (type(oid) is not int or oid < 1 or oid in seen
                        or type(job.get("run_id")) is not int or job["run_id"] != run_id
                        or type(job.get("run_attempt")) is not int or job["run_attempt"] != attempt):
                    raise ValueError("DISPATCH_JOB_ROW_IDENTITY")
                seen.add(oid)
                rows.append(job)
            if len(rows) == total:
                break
            page += 1
        if verify_run() != identity:
            raise ValueError("DISPATCH_JOB_RUN_DRIFT")
        return rows

    return read_jobs
