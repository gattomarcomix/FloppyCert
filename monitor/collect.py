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
# Recover only previously published sanitized samples, never raw logs.
try:
    import urllib.request
    with urllib.request.urlopen("https://gattomarcomix.github.io/FloppyCert/monitor/data.json",timeout=15) as response:
        previous=json.loads(response.read(2000000))
    for t in previous.get("telemetry",[]):
        if t.get("node") in ("HUB","A","B","C") and type(t.get("run_id")) is int and type(t.get("requests")) is int and 0<=t["requests"]<=1000000:
            datetime.datetime.fromisoformat(t["time"].replace("Z","+00:00"))
            samples.append({"node":t["node"],"run_id":t["run_id"],"requests":t["requests"],"time":t["time"],"quotas":[{"name":q["name"],"remaining":q["remaining"],"limit":q["limit"]} for q in t.get("quotas",[]) if q.get("name") in ("GITHUB_TOKEN","FLOPPYCERT_DISPATCH_TOKEN","FLOPPYC_REPO_TOKEN") and type(q.get("remaining")) is int and type(q.get("limit")) is int and 0<=q["remaining"]<=q["limit"]<=1000000]})
except (OSError,ValueError,KeyError,TypeError,AttributeError):
    print("Previous public history unavailable")
known={t["run_id"] for t in samples}
new_count=0
for node,suffix in (("HUB",""),("A","-A"),("B","-B"),("C","-C")):
    repo="gattomarcomix/FloppyCert"+suffix
    try:
        runs=json.loads(gh(f"repos/{repo}/actions/workflows/floppycert-federated-poller.yml/runs?status=completed&per_page=12"))["workflow_runs"]
        if node=="HUB" and not any(r["id"]==53165944782 for r in runs):
            runs.append({"id":53165944782})
        for run in runs:
            if run["id"] in known: continue
            try:
                jobs=json.loads(gh(f"repos/{repo}/actions/runs/{run['id']}/jobs"))["jobs"]
                job=next(j for j in jobs if j["name"].split(" / ")[-1]=="discover-and-dispatch")
                try:
                    logs=gh(f"repos/{repo}/actions/jobs/{job['id']}/logs")
                except subprocess.CalledProcessError:
                    logs=subprocess.check_output(["gh","run","view",str(run["id"]),"--repo",repo,"--job",str(job["id"]),"--log"],text=True,timeout=45,stderr=subprocess.PIPE)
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
                samples.append({"time":job["completed_at"],"node":node,"requests":count,"quotas":list(quotas.values()),"run_id":run["id"]})
                new_count+=1
            except (ValueError,KeyError,StopIteration,IndexError,subprocess.SubprocessError) as e:
                print("Run skipped",run["id"],type(e).__name__,getattr(e,"returncode",""))
                continue
    except (ValueError,KeyError,subprocess.SubprocessError) as e:
        print("Collector discovery failed",node,type(e).__name__,getattr(e,"returncode",""))
if samples:
    d["telemetry"]=sorted({s["run_id"]:s for s in samples}.values(),key=lambda s:s["time"],reverse=True)[:720]
    d["mode"]="Telemetria da ricevute Actions; nodi e PATCH_EXEC storici"
else:
    d["mode"]="Snapshot storico; aggiornamento telemetria non disponibile"
d["collector_checked_at"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
# Public registry aggregates only; no request payloads, notes or evidence.
from collections import Counter
def counts(items,key,allowed):
    return dict(Counter(x.get(key) if x.get(key) in allowed else "OTHER" for x in items if isinstance(x,dict)))
registry={}
for name,filename,field,key,allowed in (
    ("blocks","blocks.json","blocks","status",("OPEN","ACTIVE","RESOLVED","CLOSED","HOLD")),
    ("fc011","fc011_requests.json","requests","state",("PASS","FAIL","PENDING","RUNNING","DISPATCHED","RECEIVED","HOLD","REJECTED","BUILD_VERIFIED","BUILD_FAIL_VERIFIED","CANCELLED")),
):
    try:
        raw=json.loads(pathlib.Path("registry",filename).read_text())
        items=raw[field]
        if isinstance(items,dict): items=list(items.values())
        if not isinstance(items,list): raise ValueError("registry shape")
        registry[name]={"total":len(items),"states":counts(items,key,allowed),"entries":[{"id":str(x.get("block_id" if name=="blocks" else "request_id",""))[:100],"state":x.get(key) if x.get(key) in allowed else "OTHER",**({"description":str(x.get("description",""))[:2000],"owner":str(x.get("owner",""))[:160],"release_condition":{str(k)[:80]:str(v)[:200] for k,v in x.get("release_condition",{}).items() if isinstance(v,(str,int,float,bool))}} if name=="blocks" else {"service":str(x.get("service",""))[:80],"test":str(x.get("test",""))[:120],"classification":str(x.get("classification",""))[:100]})} for x in items if isinstance(x,dict)]}
    except (OSError,ValueError,KeyError,TypeError):
        registry[name]={"status":"UNAVAILABLE"}
try:
    raw=json.loads(pathlib.Path("registry/qualified_baselines.json").read_text())
    registry["baselines"]={"total":len(raw["plans"]),"generation":raw.get("generation"),"plans":[{"plan":k,**{field:(v.get(field) if v.get(field) in ("PASS","FAIL","UNKNOWN","HOLD","QUALIFIED","PENDING","NOT_RUN","NOT_VERIFIED") else "OTHER") for field in ("r3","san","perf","qualification")}} for k,v in sorted(raw["plans"].items()) if re.fullmatch(r"[0-9]{3}\.[A-Z]",k) and isinstance(v,dict)]}
except (OSError,ValueError,KeyError,TypeError):
    registry["baselines"]={"status":"UNAVAILABLE"}
d["registries"]=registry
# Public FloppyChat reports: publish only report commit identity and timestamp.
# Do not read report bodies or infer runtime outcomes from report activity.
streams=["LINE-"+str(i) for i in range(8)]+["PLAN-001-"+x for x in "ABCD"]+["PLAN-002-"+x for x in "ABC"]
activity=[]
for stream in streams:
    try:
        commits=json.loads(gh("repos/gattomarcomix/FloppyChat/commits?sha=main&path=outbox/"+stream+"/&per_page=1"))
        if not commits:
            activity.append({"stream":stream,"status":"NO_REPORT"})
            continue
        item=commits[0]
        sha=item["sha"]
        stamp=item["commit"]["committer"]["date"]
        if not re.fullmatch(r"[0-9a-f]{40}",sha): raise ValueError("sha")
        datetime.datetime.fromisoformat(stamp.replace("Z","+00:00"))
        activity.append({"stream":stream,"status":"REPORT_FOUND","sha":sha,"time":stamp})
    except (ValueError,KeyError,IndexError,TypeError,subprocess.SubprocessError):
        activity.append({"stream":stream,"status":"UNAVAILABLE"})
d["activity"]=activity
print("FloppyMonitor activity reports:",sum(a["status"]=="REPORT_FOUND" for a in activity),"/",len(streams))
p.write_text(json.dumps(d,indent=2))
print("FloppyMonitor telemetry samples:",len(samples),"new:",new_count)
for node in ("HUB","A","B","C"):
    print("FloppyMonitor node",node,"samples",sum(t["node"]==node for t in samples))
