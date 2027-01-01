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
previous={}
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
# Count only explicitly identified PATCH_EXEC requests in the public HUB registry.
try:
    raw=json.loads(pathlib.Path("registry/fc011_requests.json").read_text())
    requests=raw["requests"]
    if not isinstance(requests,list) or any(not isinstance(x,dict) for x in requests): raise ValueError("request shape")
    patches=[x for x in requests if isinstance(x.get("patch_exec"),dict)]
    states=dict(Counter(x.get("state") if x.get("state") in ("PASS","FAIL","INFRA_FAIL","CANCELLED","PENDING","RUNNING","HOLD","DISPATCHED","RECEIVED") else "OTHER" for x in patches))
    registry["patch_exec"]={"total":len(patches),"states":states,"verified_pass":sum(x.get("state")=="PASS" and x.get("classification")=="RECEIPT_VERIFIED" for x in patches),"scope":"HUB_REGISTRY"}
except (OSError,ValueError,KeyError,TypeError):
    registry["patch_exec"]={"status":"UNAVAILABLE"}
# No canonical public PICK/PACK registry identified: never infer a zero from absence.
registry["pick_pack"]={"status":"UNAVAILABLE"}
# Federated owner receipts: public evidence, not proof of patch application.
owner_receipts={}
old_receipts={(x.get('node'),x.get('blob')):x for x in previous.get('registries',{}).get('owner_devtest',{}).get('receipts',[]) if isinstance(x,dict) and x.get('node') in ('HUB','A','B','C') and re.fullmatch(r'[0-9a-f]{40}',str(x.get('blob',''))) and type(x.get('run_id')) is int and x.get('build') in ('PASS','FAIL','OTHER')}
owner_coverage={}
for node,suffix in (("HUB",""),("A","-A"),("B","-B"),("C","-C")):
    repo="gattomarcomix/FloppyCert"+suffix
    try:
        root=json.loads(gh(f"repos/{repo}/contents/registry/fc011-owner-receipts"))
        if not isinstance(root,list): raise ValueError("directory")
        dirs=[x for x in root if x.get("type")=="dir" and re.fullmatch(r"(LINE-[0-7]|PLAN-00[12]-[A-D])",x.get("name",""))]
        partial=len(root)>=1000 or len(dirs)!=len(root) or len(dirs)>15
        observed=0
        for directory in dirs[:15]:
            files=json.loads(gh(f"repos/{repo}/contents/registry/fc011-owner-receipts/{directory['name']}"))
            if not isinstance(files,list): raise ValueError("directory")
            partial|=len(files)>=1000
            for file in files:
                name=file.get("name","")
                if file.get("type")!="file" or not re.fullmatch(r"[A-Za-z0-9_-]+\.json",name):
                    partial=True
                    continue
                if observed>=20:
                    partial=True
                    break
                observed+=1
                try:
                    cached=old_receipts.get((node,file["sha"]))
                    if cached:
                        owner_receipts[(node,cached["run_id"])]=dict(cached)
                        continue
                    blob=json.loads(gh(f"repos/{repo}/git/blobs/{file['sha']}"))
                    import base64
                    receipt=json.loads(base64.b64decode(blob["content"]))
                    if receipt.get("service")!="DEV_TEST" or type(receipt.get("run_id")) is not int or not isinstance(receipt.get("request_id"),str) or not re.fullmatch(r"[0-9a-f]{64}",receipt.get("request_sha256","")): raise ValueError("receipt")
                    key=(node,receipt["run_id"])
                    owner_receipts[key]={"node":node,"blob":file["sha"],"run_id":receipt["run_id"],"build":receipt.get("build") if receipt.get("build") in ("PASS","FAIL") else "OTHER"}
                except (ValueError,KeyError,TypeError,subprocess.SubprocessError):
                    partial=True
            if observed>=20:
                partial=True
                break
        owner_coverage[node]="PARTIAL" if partial else "COMPLETE"
    except (ValueError,KeyError,TypeError,subprocess.SubprocessError):
        owner_coverage[node]="UNAVAILABLE"
registry["owner_devtest"]={"receipts":list(owner_receipts.values()),"coverage":owner_coverage}
d["registries"]=registry
# FloppyChat is private. Never probe or export private report metadata from this public workflow.
streams=["LINE-"+str(i) for i in range(8)]+["PLAN-001-"+x for x in "ABCD"]+["PLAN-002-"+x for x in "ABC"]
activity=[{"stream":stream,"status":"PRIVATE_SOURCE"} for stream in streams]
d["activity"]=activity
print("FloppyMonitor activity reports:",sum(a["status"]=="REPORT_FOUND" for a in activity),"/",len(streams))

# Bounded public Actions census: workflow runs, not individual compiler invocations.
# Four requests per refresh; pagination limits are explicitly reported.
now=datetime.datetime.now(datetime.timezone.utc)
cutoff=now-datetime.timedelta(days=7)
census=[]
coverage={}
for node,suffix in (("HUB",""),("A","-A"),("B","-B"),("C","-C")):
    repo="gattomarcomix/FloppyCert"+suffix
    try:
        page=json.loads(gh(f"repos/{repo}/actions/runs?per_page=100&created=%3E%3D{cutoff.strftime('%Y-%m-%dT%H:%M:%SZ')}"))
        runs=page["workflow_runs"]
        coverage[node]={"status":"COMPLETE" if page["total_count"]<=len(runs) else "PARTIAL","observed":len(runs)}
        for run in runs:
            path=run.get("path","").split("@")[0].rsplit("/",1)[-1]
            kind={"fc011-private-build-check.yml":"build","floppyc-perf-gate-experimental.yml":"perf","floppyc-san-gate-experimental.yml":"san","fc014-full-regression.yml":"functional","b011-functional-exact-sha.yml":"functional","line4-r101-functional.yml":"functional"}.get(path)
            if kind is None: continue
            census.append({"node":node,"id":run["id"],"kind":kind,"time":run["created_at"],"state":run.get("conclusion") if run.get("status")=="completed" else "pending"})
    except (ValueError,KeyError,TypeError,subprocess.SubprocessError):
        coverage[node]={"status":"UNAVAILABLE"}
d["execution_census"]={"as_of":now.isoformat(),"coverage":coverage,"runs":list({(x["node"],x["id"]):x for x in census}.values())}

# Read the actual poller dispatch lease, not the unrelated coordination bootstrap.
d["leadership"]={"status":"UNAVAILABLE"}
try:
    import base64, hashlib
    item=json.loads(gh("repos/gattomarcomix/FloppyCert/contents/authority.json?ref=r5-poller"))
    raw=base64.b64decode(item["content"])
    if hashlib.sha1(b"blob %d\\0"%len(raw)+raw).hexdigest()!=item["sha"]: raise ValueError("blob")
    authority=json.loads(raw)
    import sys
    sys.path.insert(0,str(pathlib.Path("tools").resolve()))
    from fc_r5_leader import validate, FLEET
    validate(authority)
    observed=datetime.datetime.now(datetime.timezone.utc)
    owner=authority["owner"]
    d["leadership"]={"status":"OBSERVED","node":dict(zip(FLEET,("HUB","A","B","C"))).get(owner),"epoch":authority["epoch"],"expires_at":authority["until"],"observed_at":observed.isoformat()}
except (OSError,ValueError,KeyError,TypeError,RuntimeError,subprocess.SubprocessError):
    pass
p.write_text(json.dumps(d,indent=2))
print("FloppyMonitor telemetry samples:",len(samples),"new:",new_count)
for node in ("HUB","A","B","C"):
    print("FloppyMonitor node",node,"samples",sum(t["node"]==node for t in samples))
