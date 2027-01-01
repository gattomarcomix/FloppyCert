import json, os, subprocess, re, datetime, pathlib
p=pathlib.Path("_site/monitor/data.json")
d=json.loads(p.read_text())
def gh(path):
    try:
        return subprocess.check_output(["gh","api",path],text=True,timeout=45,stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        status=re.search(r"HTTP (\d{3})",e.stderr or "")
        print("API failure", "logs" if path.endswith("/logs") else "jobs" if path.endswith("/jobs") else "runs", status.group(1) if status else "unknown")
        raise
samples=[]
try:
    runs=json.loads(gh("repos/gattomarcomix/FloppyCert/actions/workflows/floppycert-federated-poller.yml/runs?status=completed&per_page=12"))["workflow_runs"]
    if not any(r["id"]==53165944782 for r in runs):
        runs.append({"id":53165944782})
    for run in runs:
        try:
            jobs=json.loads(gh(f"repos/gattomarcomix/FloppyCert/actions/runs/{run['id']}/jobs"))["jobs"]
            job=next(j for j in jobs if j["name"].split(" / ")[-1]=="discover-and-dispatch")
            try:
                logs=gh(f"repos/gattomarcomix/FloppyCert/actions/jobs/{job['id']}/logs")
            except subprocess.CalledProcessError:
                logs=subprocess.check_output(["gh","run","view",str(run["id"]),"--repo","gattomarcomix/FloppyCert","--job",str(job["id"]),"--log"],text=True,timeout=45,stderr=subprocess.PIPE)
            matches=re.findall(r"FC_API_BUDGET_SUMMARY (\{[^\n]+\})",logs)
            if not matches:
                print("No telemetry marker in run",run["id"])
                continue
            s=json.loads(matches[-1])
            if s.get("coverage")!="instrumented_transport_only": continue
            count=s["requests_attempted"]
            if type(count) is not int or count<0: continue
            quotas={}
            for q in s.get("quota_observations",[]):
                for name in q.get("credentials",[]):
                    if name in ("GITHUB_TOKEN","FLOPPYCERT_DISPATCH_TOKEN","FLOPPYC_REPO_TOKEN") and type(q.get("remaining")) is int and type(q.get("limit")) is int:
                        quotas[name]={"name":name,"remaining":q["remaining"],"limit":q["limit"]}
            samples.append({"time":job["completed_at"],"node":"HUB","requests":count,"quotas":list(quotas.values()),"run_id":run["id"]})
        except (ValueError,KeyError,StopIteration,IndexError,subprocess.SubprocessError) as e:
            print("Run skipped",run["id"],type(e).__name__,getattr(e,"returncode",""))
            continue
except (ValueError,KeyError,subprocess.SubprocessError) as e:
    print("Collector discovery failed",type(e).__name__,getattr(e,"returncode",""))
if samples:
    d["telemetry"]=sorted(samples,key=lambda s:s["time"],reverse=True)
    d["mode"]="Telemetria HUB da ricevute Actions; nodi e PATCH_EXEC storici"
else:
    d["mode"]="Snapshot storico; aggiornamento telemetria non disponibile"
d["collector_checked_at"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
p.write_text(json.dumps(d,indent=2))
print("FloppyMonitor telemetry samples:",len(samples))
