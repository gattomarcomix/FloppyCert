"""Read-only diagnostic; no operational dispatcher calls."""
import json, hashlib, subprocess, re
from pathlib import Path
from fc_federated_identity import resolve_worker
WORKFLOW='.github/workflows/fc011-patch-diagnostic.yml'
def run(remote, env, root):
    node=resolve_worker(env.get('GITHUB_REPOSITORY'))
    if not node or env.get('GITHUB_ACTOR')!='gattomarcomix' or any(env.get(k)!=v for k,v in dict(GITHUB_EVENT_NAME='workflow_dispatch',GITHUB_REF='refs/heads/main',GITHUB_RUN_ATTEMPT='1',GITHUB_JOB='diagnostic').items()): raise ValueError('IDENTITY')
    if not all(env.get(k) for k in ('GITHUB_TOKEN','FC011_PIN_READ_TOKEN')): raise ValueError('CREDENTIALS')
    def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
    head=git('rev-parse','HEAD')
    if head!=env.get('GITHUB_SHA') or head!=env.get('GITHUB_WORKFLOW_SHA'): raise ValueError('CHECKOUT')
    rid=env['DIAGNOSTIC_REQUEST']; runid=int(env['GITHUB_RUN_ID'])
    if runid<1 or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',rid): raise ValueError('REQUEST')
    def read(suffix): return remote.checked(remote.api('GET','/repos/'+node+suffix,remote.token))
    def identity():
        r=read(f'/actions/runs/{runid}')
        if r.get('actor',{}).get('login') != env['GITHUB_ACTOR'] or r.get('head_repository',{}).get('full_name') != node: raise ValueError('RUN_SOURCE')
        if (r.get('id'),r.get('run_attempt'),r.get('head_sha'),r.get('head_branch'),r.get('event'),r.get('path'),r.get('repository',{}).get('full_name'))!=(runid,1,head,'main','workflow_dispatch',WORKFLOW,node): raise ValueError('RUN')
        j=read(f'/actions/runs/{runid}/attempts/1/jobs?per_page=100')
        jobs=j['jobs']; matches=[x for x in jobs if x.get('name')=='diagnostic']
        if j.get('total_count')!=len(jobs) or len(jobs)!=1 or len(matches)!=1: raise ValueError('JOBS')
        job=matches[0]; jid=job.get('id')
        if type(jid) is not int or jid<1 or (job.get('run_id'),job.get('run_attempt'),job.get('head_sha'))!=(runid,1,head): raise ValueError('JOB')
        steps=[x for x in job['steps'] if x.get('name')=='Set up job']
        if len(steps)!=1 or steps[0].get('conclusion')!='success' or steps[0].get('status')!='completed' or type(steps[0].get('number')) is not int or steps[0]['number']<1: raise ValueError('STEP')
        return jid,steps[0]['number']
    job,step=identity()
    rows=json.loads((root/'registry/fc011_requests.json').read_bytes())['requests']; matches=[r for r in rows if r.get('id')==rid]
    if len(matches)!=1: raise ValueError('REQUEST')
    row=matches[0]; ctx=remote.patch_g3_context(row)
    if ctx['expected_head']!=head: raise ValueError('HEAD')
    # Approval binds DEV_TEST at installation commit; diagnostic workflow must be identical there and now.
    pinned=read('/contents/'+WORKFLOW+'?ref='+ctx['authorized_workflow_sha'])
    if pinned.get('sha')!=git('rev-parse','HEAD:'+WORKFLOW): raise ValueError('DIAGNOSTIC_WORKFLOW_DRIFT')
    from fc011_patch_contract import resolve,SELECTOR
    from fc_blob_identity import git_blob_sha
    raw_registry=(root/'registry/authorized_branches.json').read_bytes()
    if git_blob_sha(raw_registry)!=row['patch_exec']['registry_blob']: raise ValueError('REGISTRY_DRIFT')
    resolve(row,SELECTOR,node,json.loads(raw_registry))
    raw=remote.download_patch_step_log(node,f'/actions/jobs/{job}/steps/{step}/logs')
    if raw.decode('utf-8-sig').count('Current runner version')!=1: raise ValueError('STEP_LOG')
    if identity()!=(job,step) or remote.patch_g3_context(row)!=ctx: raise ValueError('AUTHORITY_DRIFT')
    return dict(repository=node,head=head,run_id=runid,attempt=1,job_id=job,step=step,request_id=rid,log_sha256=hashlib.sha256(raw).hexdigest(),publication_authorized=False,fencing='HEAD_REOBSERVED_NOT_REMOTE_CAS',holds='REQUIRE_OFFLINE_BEHAVIORAL_EVIDENCE')
if __name__=='__main__':
    import os,fc011_remote_exec as remote
    remote.repo=os.environ['GITHUB_REPOSITORY']
    remote.root="/repos/"+remote.repo
    remote.token=os.environ.get("GITHUB_TOKEN")
    try:
        run(remote,os.environ,Path(__file__).resolve().parent.parent)
    except Exception:
        raise SystemExit(1) from None
