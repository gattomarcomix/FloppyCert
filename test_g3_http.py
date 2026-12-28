"""Run as a standalone script. All GitHub HTTP is synthetic and unauthenticated."""
import difflib, subprocess
import base64, hashlib, io, json, os, runpy, shutil, sys, tempfile, time
from pathlib import Path
from unittest.mock import patch
from urllib.request import OpenerDirector

sys.dont_write_bytecode = True
base = Path(__file__).resolve().parent
node = 'gattomarcomix/FloppyCert'
pin = 'FC011_APPROVAL_INDEX_SHA256'
index = 'config/fc011_approval_index.json'
queue = 'registry/fc011_requests.json'
registry = 'registry/authorized_branches.json'
workflow = '.github/workflows/fc011-devtest.yml'
target = 'tools/test_fc_alignment_guard.py'
manifest = 'inbox/LINE-0/local-g3.json'
def raw(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':')).encode()
def digest(x):
    return hashlib.sha256(x).hexdigest()
def blob(x):
    return hashlib.sha1(b'blob %d\0'%len(x)+x).hexdigest()
def encode(x):
    return base64.b64encode(x).decode()
def item(x):
    return dict(sha=blob(x), encoding='base64', content=encode(x))

import zipfile, yaml
def worker(inputs, revision, tmp):
    steps=yaml.safe_load((root/workflow).read_text())['jobs']['dev-test']['steps']
    scripts={step.get('name'):step.get('run') for step in steps}
    gh=tmp/'gh'
    gh.write_text("""#!/bin/bash
case "$2" in
repos/gattomarcomix/FloppyCert) echo true;;
*/git/ref/heads/main) echo "$GITHUB_SHA";;
*/actions/runs/17) echo "$TITLE";;
*/actions/runs/17/attempts/1/jobs*) echo 19;;
*) exit 7;;
esac
""")
    gh.chmod(0o700)
    env=dict(PATH=str(tmp)+':'+os.defpath,GITHUB_REPOSITORY=node,GITHUB_SHA=revision,
        GITHUB_WORKFLOW_SHA=revision,GITHUB_REF='refs/heads/main',GITHUB_JOB='dev-test',
        GITHUB_RUN_ID='17',GITHUB_RUN_ATTEMPT='1',GITHUB_EVENT_NAME='workflow_dispatch',
        TEST=inputs['test'],RID=inputs['request_id'],SHA=inputs['source_sha'],TITLE=inputs['fce_correlation'],
        RUNNER_TEMP=str(tmp),MARKER='FLOPPYC',GITHUB_OUTPUT=str(tmp/'output'),GITHUB_ENV=str(tmp/'env'),
        PYTHONDONTWRITEBYTECODE='1',PATCH_ARTIFACT_ID='31',GH_TOKEN='synthetic')
    def run(name):
        script=scripts[name].replace('${{ github.event.repository.private }}','false').replace('${{ github.event.repository.fork }}','false')
        return subprocess.check_output(['bash','-ec',script],cwd=root,env=env)
    run('Validate authorized FC011 request and resolve selector')
    pre=run('Validate PATCH_EXEC dispatch identity')
    run('Run admitted PATCH_EXEC fixture')
    data=io.BytesIO()
    with zipfile.ZipFile(data,'w') as archive:
        archive.write(tmp/'patch-exec-receipt.json','patch-exec-receipt.json')
    env['PATCH_ARTIFACT_DIGEST']=digest(data.getvalue())
    final=run('Validate PATCH_EXEC final evidence')
    print('worker admission, preflight, fixture, receipt, final OK')
    return pre,final,data.getvalue()

def git(*args):
    return subprocess.check_output(['git',*args],cwd=root,env=dict(PATH=os.defpath),text=True).strip()

def save():
    git('add','-f','.')
    git('-c','user.name=fixture','-c','user.email=test@example.invalid','commit','-qm','synthetic')
    return git('rev-parse','HEAD')

def case(name):
    files = {p:(base/p).read_bytes() for p in (registry,workflow,target)}
    for k,v in files.items():
        (root/k).parent.mkdir(exist_ok=True,parents=True)
        (root/k).write_bytes(v)
    (root/queue).write_bytes(raw(dict(requests=[])))
    head=save()
    posts,recorded=[],[]
    before = files[target].decode().splitlines(True)
    after = before.copy()
    start = before.index('        reader, writer = guard.local_remote_adapters(repo, "token",\n')
    stop = before.index('                "fc_remote_cas.remote_file_transaction") as transact:\n', start)
    after[start:stop+1] = before[start+2:stop+1] + ['    '+line for line in before[start:start+2]]
    delta = ''.join(difflib.unified_diff(before,after,'a/'+target,'b/'+target)).encode()
    subprocess.run(['git','apply','--check','-'],cwd=root,input=delta,check=True)
    assert subprocess.check_output(['git','apply','--numstat','-'],cwd=root,input=delta).decode().strip()=='2\t2\t'+target
    m = dict(repository=node, branch='main', actor='FLOPPYCERT-ALIGNMENT',
        request_id='local-g3', expected_head=head, registry_blob=blob(files[registry]),
        path=target, preimage=blob(files[target]), expected_postimage=blob(''.join(after).encode()),
        patch_size=len(delta), patch_base64=encode(delta), patch_sha256=digest(delta),
        publication_authorized=False)
    if name=='foreign_patch':
        m.update(patch_base64=encode(b'other'),patch_size=5,patch_sha256=digest(b'other'))
    if name=='extra_field': m['extra']='forbidden'
    row = dict(id=m['request_id'], service='DEV_TEST', test='patch_exec_alignment_fixture',
               requester=m['actor'],sha=head,patch_exec=m)
    scope = dict(request_id=row['id'],repository=node,branch='main',candidate=head,
        request_digest=digest(raw(row)),config_digest=digest(raw(dict(request_id=row['id'],patch_exec=m))),
        workflow_sha=head,workflow_blob=blob(files[workflow]))
    approval = dict(schema_version=1,authority='LINE 0',decision='APPROVED',revoked=name=='revoked',
        expires_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()+600)),scope=scope)
    files[index] = raw(dict(schema_version=1,approvals=[]))
    files[queue] = raw(dict(requests=[dict(row,state='PENDING')]))
    (root/index).write_bytes(files[index])
    (root/queue).write_bytes(files[queue])
    head=save()
    env = dict(GITHUB_REPOSITORY=node,GITHUB_REF='refs/heads/main',GITHUB_TOKEN='local-only',
               GITHUB_ACTIONS='true',FC011_QUEUE_SCOPE='patch',FC011_PIN_READ_TOKEN='local-pin',GITHUB_SHA=head)
    env[pin] = digest(files[index])
    staged=[]
    if name=='missing': del env['FC011_PIN_READ_TOKEN']
    writes, calls, errors, results, unexpected = [], [], [], [], []
    def endpoint(req):
        nonlocal head
        path = req.full_url.removeprefix('https://api.github.com')
        if not (path=='/graphql' or path=='/repos/'+node or path.startswith('/repos/'+node+'/')):
            unexpected.append(path)
            raise AssertionError('unexpected destination')
        if req.get_method()=='POST' and path=='/graphql':
            inp=json.loads(req.data)['variables']['input']
            assert inp['branch']==dict(repositoryNameWithOwner=node,branchName='main')
            if (name=='race' and staged) or name=='manifest_race' or (name=='race_reconcile' and len(writes)==3) or (name=='race_queue' and len(writes)==2) or (name=='race_finish' and len(writes)==4): head='f'*40
            if inp['expectedHeadOid']!=head:
                return dict(errors=[dict(type='STALE_DATA',path=['createCommitOnBranch'])])
            additions = inp['fileChanges']['additions']
            if len(additions)==2:
                values={e['path']:base64.b64decode(e['contents']) for e in additions}
                key,=[k for k in values if k.startswith('registry/work_leases/')]
                assert json.loads(values[key])['state']=='TERMINAL'
                assert json.loads(values[queue])['requests'][0]['state']=='PASS'
                for k,v in values.items():
                    files[k]=v
                    (root/k).write_bytes(v)
                writes.extend(['TERMINAL','QUEUE'])
                head=save()
                return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid=head))))
            add,=inp['fileChanges']['additions']
            key=add['path']
            if key==manifest:
                assert not staged and key not in files
                value=base64.b64decode(add['contents'])
                assert value==raw(m)
                (root/key).parent.mkdir(exist_ok=True,parents=True)
                (root/key).write_bytes(value)
                files[key]=value
                head=save()
                staged.append(head)
                return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid=head))))
            assert key==queue or key.startswith('registry/work_leases/')
            value=base64.b64decode(add['contents'])
            files[key]=value
            writes.append('QUEUE' if key==queue else json.loads(value)['state'])
            (root/key).parent.mkdir(exist_ok=True,parents=True)
            (root/key).write_bytes(value)
            head=save()
            if name=='lease_revoked' and len(writes)==1:
                del files[key]
                head='d'*40
            return dict(data=dict(createCommitOnBranch=dict(commit=dict(oid=head))))
        if req.get_method()=='POST' and path=='/repos/'+node+'/actions/workflows/fc011-devtest.yml/dispatches':
            body=json.loads(req.data)
            assert body['ref']=='main' and not posts
            posts.append(body['inputs'])
            assert json.loads(files[queue])['requests'][0]['dispatched_at']
            if name in ('lost','absent'): raise TimeoutError('synthetic')
            return None
        if '/actions/' in path and '/variables/' not in path:
            p=path.split('/actions/')[1]
            repo=dict(full_name=node)
            run=dict(id=17,run_attempt=1,repository=repo,head_repository=repo,head_sha=revision,
                head_branch='main',path=workflow,event='workflow_dispatch',status='completed',
                conclusion='success',display_title=posts[0]['fce_correlation'])
            labels=['Validate PATCH_EXEC dispatch identity','Run admitted PATCH_EXEC fixture',
                    'Upload PATCH_EXEC receipt (not WESTA attested)','Validate PATCH_EXEC final evidence']
            job=dict(id=19,run_id=17,run_attempt=1,head_sha=revision,name='dev-test',
                status='completed',conclusion='success',steps=[dict(name=x,number=i+1,
                status='completed',conclusion='success') for i,x in enumerate(labels)])
            if name=='wrong_job': job['run_attempt']=2
            if p=='workflows/fc011-devtest.yml/runs?per_page=100&page=1':
                runs=[] if name=='absent' else [run]
                if name=='duplicate': runs.append(dict(run,id=18))
                return dict(total_count=len(runs),workflow_runs=runs)
            if p=='runs/17/attempts/1/jobs?per_page=100': return dict(total_count=1,jobs=[job])
            if p=='runs/17': return run
            if p=='jobs/19': return job
            if p=='jobs/19/steps/1/logs': return pre
            if p=='jobs/19/steps/4/logs': return final
            if p=='artifacts/31': return dict(id=31,workflow_run=dict(id=17,head_branch='main'),
                expired=False,digest='sha256:'+digest(archive),name='fc011-patch-local-g3-1',size_in_bytes=len(archive))
            if p=='artifacts/31/zip': return archive if name!='tamper' else archive+b'x'
        if req.get_method()!='GET': unexpected.append(path); raise AssertionError(path)
        if not path.startswith('/repos/'+node+'/') and path!='/repos/'+node:
            unexpected.append(path)
            raise AssertionError('cross repository')
        p=path.removeprefix('/repos/'+node)
        if not p: return dict(full_name=node if name!='identity' else node+'-A',private=False,fork=name=='fork')
        if p.startswith('/commits/'):
            oid=p.split('/')[-1]
            parents=git('show','-s','--format=%P',oid).split()
            changes=[]
            for line in git('diff','--name-status',parents[0],oid).splitlines():
                status,k=line.split('\t')
                changes.append(dict(filename=k,status={'A':'added','M':'modified'}[status],
                                    sha=git('rev-parse',oid+':'+k)))
            if name=='merge': parents.append('f'*40)
            return dict(sha=oid,parents=[dict(sha=x) for x in parents],files=changes,
                        author=dict(login='other' if name=='foreign_actor' else 'github-actions[bot]'),
                        commit=dict(verification=dict(verified=name!='unsigned')))
        if p.startswith('/compare/'):
            old,new=p[9:].split('...')
            return dict(status='ahead',merge_base_commit=dict(sha=git('merge-base',old,new)),
                files=[dict(filename=k,status='modified') for k in git('diff','--name-only',old,new).splitlines()])
        if p=='/actions/variables/'+pin:
            return dict(name=pin,value='0'*64 if writes and name=='pin_change' else env[pin])
        if p.startswith('/contents/'):
            k,ref=p[10:].split('?ref=')
            if k==target and name=='foreign_candidate':
                return dict(item(b'foreign'),type='file',path=k)
            if k==manifest:
                assert ref==staged[0] and req.get_header('Authorization')=='Bearer local-only'
                if name=='noncanonical': return dict(item(raw(m)+b' '),type='file',path=k)
                if name=='no_manifest': return {'_error':True}
                if name=='tampered_manifest': return dict(item(raw(m)),content=encode(b'{}'),type='file',path=k)
                if name=='other_request' or (name=='changed_reconcile' and posts):
                    return dict(item(raw(dict(m,request_id='other'))),type='file',path=k)
            if ref=='main': data=files[k]
            else: data=subprocess.check_output(['git','show',ref+':'+k],cwd=root,env=dict(PATH=os.defpath))
            return dict(item(data),type='file',path=k)
        if p=='/git/ref/heads/main': return dict(ref='refs/heads/main',object=dict(type='commit',sha=head))
        trees={}
        def tree(prefix):
            entries=[]
            for part in sorted({k[len(prefix):].split('/')[0] for k in files if k.startswith(prefix)}):
                key=prefix+part
                leaf=key in files
                entries.append(dict(path=part,type='blob' if leaf else 'tree',mode='100644' if leaf else '040000',
                    sha=blob(files[key]) if leaf else tree(key+'/')))
            oid=hashlib.sha1(raw(entries)).hexdigest()
            trees[oid]=dict(sha=oid,truncated=False,tree=entries)
            return oid
        top=tree('')
        if p=='/git/commits/'+head: return dict(sha=head,tree=dict(sha=top))
        if p.startswith('/git/trees/'): return trees[p.split('/')[-1]]
        if p.startswith("/git/blobs/"):
            return item(subprocess.check_output(["git","cat-file","blob",p.split("/")[-1]],cwd=root,env=dict(PATH=os.defpath)))
        for x in files.values():
            if p=='/git/blobs/'+blob(x): return item(x)
        unexpected.append(p)
        raise AssertionError(p)
    def http(self,req,*args,**kwargs):
        value=endpoint(req)
        response=io.BytesIO(value if isinstance(value,bytes) else raw(value))
        response.status=204 if value is None else 200
        return response
    def trace(f,event,arg):
        n=f.f_code.co_name
        if n=='execution_revision' and event=='exception': print('line',f.f_lineno,arg[1])
        if n in ('execution_revision','read_public_patch','process','reconcile','persist_attested_reconciliation','read_preflight_evidence','validate_patch_receipt','dispatch_dev','patch_g3_context','acquire_patch_authority','dispatch','prepare_patch_dispatch',
                 'acquire_initial_lease','persist_lease_transition','graphql_execute','acquire_authenticated_operation','build_context'):
            if event=='call': calls.append(n)
            if event=='exception': errors.append(str(arg[1])); recorded.append(str(arg[1]))
            if event=='return' and n in ('prepare_patch_dispatch','dispatch','reconcile') and arg: results.append(arg[0])
        return trace
    def exercise():
        with patch.dict(os.environ,env,clear=True),patch.object(OpenerDirector,'open',http):
            sys.settrace(trace)
            try: runpy.run_path(sys.argv[0],run_name='__main__')
            finally: sys.settrace(None)
        print(name, calls,results,writes,'POST',len(posts),errors)
        assert not unexpected
        calls.clear(); errors.clear()
    with patch.dict(os.environ,env,clear=True),patch.object(OpenerDirector,'open',http):
        from fc011_manifest_acquisition import stage_public_patch
        failures={'foreign_candidate':'PATCH_EXEC_PUBLIC_CANDIDATE','identity':'PATCH_EXEC_REPOSITORY_IDENTITY','fork':'PATCH_EXEC_WORKFLOW_VISIBILITY_HOLD',
            'foreign_patch':'public fixture mismatch','extra_field':'PATCH_EXEC_PUBLIC_FIELDS',
            'manifest_race':'PATCH_EXEC_MANIFEST_CAS_CONFLICT'}
        try:
            binding=stage_public_patch(row['id'],head)
        except ValueError as exc:
            assert failures[name]==str(exc) and not staged and not posts and not unexpected
            print(name,exc)
            return
        assert name not in failures and binding==dict(manifest_path=manifest,manifest_revision=head)
        print(name,'staged',head)
        if name=='replay_manifest':
            try: stage_public_patch(row['id'],head)
            except ValueError as exc:
                assert str(exc)=='PATCH_EXEC_MANIFEST_CAS_HOLD_PRECONDITION' and len(staged)==1
                return
            raise AssertionError('restaged')
    scope.update(binding)
    if name=='wrong_path': scope['manifest_path']='inbox/LINE-0/other.json'
    if name=='live_drift':
        files[manifest]=b'{}'
        (root/manifest).write_bytes(files[manifest])
    files[index]=raw(dict(schema_version=1,approvals=[approval]))
    (root/index).write_bytes(files[index])
    env[pin]=digest(files[index])
    head=save()
    if name=='ordinary': env['FC011_QUEUE_SCOPE']='ordinary'
    if name=='mixed_credentials': env['FLOPPYC_REPO_TOKEN']='forbidden-synthetic'
    original_pin = env[pin]
    original_scope = raw(scope)
    exercise()
    if name in ('unsigned','merge','foreign_actor'):
        assert len(writes)==3 and not posts and 'PATCH_EXEC_CAS_LINEAGE' in recorded
        return
    if name=='ordinary':
        assert not writes and not posts and not results and not recorded
        return
    denied={'mixed_credentials':'PATCH_EXEC_PRIVATE_CREDENTIAL_PRESENT','noncanonical':'PATCH_EXEC_AUTHORITY_MANIFEST','no_manifest':'manifest_unavailable','tampered_manifest':'manifest_blob_mismatch',
            'other_request':'PATCH_EXEC_AUTHORITY_MANIFEST','wrong_path':'PATCH_EXEC_MANIFEST_SCOPE',
            'live_drift':'PATCH_EXEC_MANIFEST_DRIFT'}
    if name in denied:
        assert denied[name] in recorded and not posts and not writes
        return
    if name in ('lease_revoked','pin_change'):
        assert writes==['CLAIMED'] and not posts and results[0].startswith('HOLD')
    elif name=='race_queue':
        assert writes==['CLAIMED','DISPATCH_UNKNOWN'] and not posts and results[-1]=='CONFLICT'
    elif name=='race': assert results==['CONFLICT','CONFLICT'] and not writes and not posts
    elif name in ('missing','revoked'):
        assert not writes and not posts and not results and dict(missing='G3_PIN_TOKEN_ABSENT',
            revoked='PATCH_EXEC_AUTHORITY_APPROVAL')[name] in recorded
    else:
        assert results[0]=='PREPARED_NOT_DISPATCHED' and writes==['CLAIMED','DISPATCH_UNKNOWN','QUEUE']
        assert len(posts)==1 and results[1]==('DISPATCH_UNKNOWN' if name in ('lost','absent') else 'SUBMITTED')
        revision=head
        if name!='absent':
            pre,final,archive=worker(posts[0],revision,root.parent)
        if name=='stale':
            (root/'unrelated.txt').write_text('drift')
            head=save()
        assert env[pin]==original_pin and raw(scope)==original_scope
        exercise()
        if name in ('positive','lost','race_finish'):
            assert writes[-1]=='RUN_BOUND'
            assert env[pin]==original_pin and raw(scope)==original_scope
            exercise()
            assert env[pin]==original_pin and raw(scope)==original_scope
            if name=='race_finish':
                assert writes[-1]=='RUN_BOUND' and results[-1]=='CONFLICT'
                assert json.loads(files[queue])['requests'][0]['state']=='PENDING'
            else:
                assert writes[-2:]==['TERMINAL','QUEUE'] and results[-2:]==['RECONCILED']*2
                assert json.loads(files[queue])['requests'][0]['state']=='PASS'
                exercise()
                assert len(writes)==6
        elif name=='changed_reconcile':
            assert len(writes)==3 and 'PATCH_EXEC_AUTHORITY_MANIFEST' in recorded
        elif name=='stale':
            assert len(writes)==3 and 'PATCH_EXEC_CAS_LINEAGE' in recorded
        elif name=='race_reconcile':
            assert len(writes)==3 and results[-1]=='CONFLICT'
        else:
            assert len(writes)==3 and results[-1].startswith('HOLD')
        assert len(posts)==1

poller=yaml.safe_load((base/'.github/workflows/floppycert-federated-poller.yml').read_text())
scopes={step['env']['FC011_QUEUE_SCOPE']:step['env'] for job in poller['jobs'].values()
        for step in job['steps'] if step.get('run','').strip()=='python3 tools/fc011_remote_exec.py process'}
assert set(scopes)=={'patch','ordinary'}
assert set(scopes['patch'])=={'GITHUB_TOKEN','FC011_QUEUE_SCOPE','FC011_PIN_READ_TOKEN',pin}
assert 'FLOPPYC_REPO_TOKEN' in scopes['ordinary'] and 'FC011_PIN_READ_TOKEN' not in scopes['ordinary']
for name in ('positive','unsigned','merge','foreign_actor','ordinary','mixed_credentials','foreign_candidate','noncanonical','foreign_patch','missing','identity','fork','revoked','race','lease_revoked','pin_change',
             'race_queue','race_reconcile','race_finish','no_manifest','other_request','tampered_manifest','wrong_path',
             'live_drift','extra_field','manifest_race','replay_manifest','changed_reconcile','lost','absent','stale','wrong_job','duplicate','tamper'):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/'repo'
        for folder in ('config','tools'):
            shutil.copytree(base/folder,root/folder,ignore=shutil.ignore_patterns('__pycache__'))
        git('init','-q','-b','main')
        sys.path.insert(0,str(root/'tools'))
        sys.argv=[str(root/'tools/fc011_remote_exec.py'),'process']
        case(name)
        sys.path.pop(0)
        for key in list(sys.modules):
            if key.startswith("fc"): del sys.modules[key]
        print('OK',name)
