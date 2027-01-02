"""One reviewed synthetic topology experiment only."""
import hashlib,json,os,pathlib,selectors,shutil,subprocess,sys,tempfile,time,uuid
IMAGE='docker.io/library/python@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7'
CONFIG='sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68'
CAP=3758096384
NEG=96*1024**2
# Same fixed diagnostic schema as the trusted parent.
diag_EVENTS=frozenset(('high','low','max','oom','oom_group_kill','oom_kill','sock_throttled'))
diag_STATS=frozenset(('anon','file','shmem','kernel','slab'))
diag_MAX=(1<<63)-1

def diag_need(ok,code):
 if not ok:raise ValueError(code)
def diag_uint(s):
 diag_need(type(s) is str and 0<len(s)<=19 and s.isascii() and s.isdecimal(),'NUMERIC_FORMAT')
 n=int(s);diag_need(0<=n<=diag_MAX,'NUMERIC_RANGE');return n
def diag_records(raw,keys,exact):
 diag_need(type(raw) is str and len(raw)<=65536,'RECORD_BOUND');out={};seen=set()
 for line in raw.splitlines():
  xs=line.split();diag_need(len(xs)==2 and xs[0] not in seen,'RECORD_SCHEMA');k,v=xs;seen.add(k)
  if exact or k in keys:out[k]=diag_uint(v)
 diag_need(set(out)==keys,'RECORD_KEYS');return out

def diag_capture(read):
 """Trusted future in-scope reader supplies only these exact filenames.
 Read peak last among gauges; stats are independent estimates, not forced to sum.
 No raw string/exception is emitted. Nonzero events retain numeric facts."""
 limits={k:diag_uint(read(n).strip()) for k,n in [('cap','memory.max'),('swap','memory.swap.max'),('group','memory.oom.group'),('pids_max','pids.max')]}
 events=diag_records(read('memory.events'),diag_EVENTS,True)
 stat=diag_records(read('memory.stat'),diag_STATS,False)
 current=diag_uint(read('memory.current').strip());peak=diag_uint(read('memory.peak').strip())
 return dict(limits,events=events,stat=stat,current=current,peak=peak)

def diag_zero_accept(o):
 """Cannot authorize a result, only an accounting premise of original guards."""
 return o['cap']==CAP and o['swap']==o['group']==0 and o['pids_max']==64 and 0<=o['current']<=o['peak']<=CAP and all(x==0 for x in o['events'].values())

def diag_hold_external_binding(parent,host):
 """Separate diagnostic-only comparison after exact owner/PID/start/pidfd/cgroup proof.
 Never relax ordinary equality for successful phase. No positive permission.
 The counters and peak can increase while awaiting the fixed diagnostic host read;
 current and stat gauges may legitimately move in either direction."""
 limits=('cap','swap','group','pids_max');return (all(parent[k]==host[k] for k in limits) and parent['cap']==CAP and parent['swap']==parent['group']==0 and parent['pids_max']==64 and all(parent['events'][k]<=host['events'][k] for k in diag_EVENTS) and parent['peak']<=host['peak'] and any(parent['events'].values()))

def diag_classify(o):
 if diag_zero_accept(o):return 'ACCOUNTING_PREMISE_ONLY'
 if any(o['events'].values()):return 'HOLD_NONZERO_EVENT'
 return 'HOLD_LIMIT_OR_PEAK'

def diag_valid(o):
    if type(o) is not dict or set(o)!={'cap','swap','group','pids_max','events','stat','current','peak'}:return False
    scalar=[o[k] for k in ('cap','swap','group','pids_max','current','peak')]
    if not all(type(v) is int and 0<=v<=diag_MAX for v in scalar):return False
    for k,keys in (('events',diag_EVENTS),('stat',diag_STATS)):
        if type(o[k]) is not dict or set(o[k])!=keys or not all(type(v) is int and 0<=v<=diag_MAX for v in o[k].values()):return False
    return True

def need(v,m):
    if not v:raise RuntimeError(m)
def docker(*args,timeout=30,check=True):
    return subprocess.run(['docker',*args],text=True,capture_output=True,timeout=timeout,check=check)
def inspect(cid):
    x=json.loads(docker('inspect',cid).stdout);need(len(x)==1 and x[0]['Id']==cid,'container identity');return x[0]
def available():return int(next(x.split()[1] for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
def host_gate():
    need(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_OS')=='Linux' and os.environ.get('RUNNER_ARCH')=='X64' and os.environ.get('REVIEWED_GRANITE_TOPOLOGY_073')=='yes','reviewed hosted x64 only')
    need(pathlib.Path('/sys/fs/cgroup/cgroup.controllers').is_file(),'cgroup v2')
    need(available()>=CAP+1024**3 and shutil.disk_usage(os.environ['RUNNER_TEMP']).free>=6*1024**3,'host reserve')
    info=json.loads(docker('info','--format','{{json .}}').stdout);need(info['CgroupVersion']=='2' and info['OSType']=='linux' and info['Architecture']=='x86_64','Docker cgroup2 x64')
def clean(label,cid):
    q=docker('container','ls','-a','--no-trunc','--filter','label='+label,'--format','{{.ID}}')
    ids=[x for x in q.stdout.splitlines() if x];need(len(ids)<=1,'ambiguous cleanup')
    if ids:
        x=ids[0];j=inspect(x)
        need((cid is None or cid==x) and j['Name']=='/'+label and j['Image']==CONFIG and label in j['Config']['Labels'],'cleanup owner')
        docker('rm','-f',x)
    need(not docker('container','ls','-a','--no-trunc','--filter','label='+label,'--format','{{.ID}}').stdout.strip(),'cleanup unverified')
MILESTONE='HOST_START'
def live(cid,row,cap,child_code,nonce,mode,owner=None,child_owner=None,diagnostic=False):
    global MILESTONE
    MILESTONE='PARENT_STATE'
    state=inspect(cid)['State'];pid=state['Pid'];need(state['Running'] and type(pid) is int and pid>0,'not live')
    p=pathlib.Path('/proc')/str(pid)
    start=lambda f:(f/'stat').read_text().rsplit(')',1)[1].split()[19]
    MILESTONE='PARENT_PIDFD'
    st=start(p);fd=os.pidfd_open(pid,0);cdf=None
    try:
        MILESTONE='CGROUP_SCOPE'
        rel=(p/'cgroup').read_text().strip();need(rel.startswith('0::/') and '\n' not in rel,'actual cgroup')
        cg=(pathlib.Path('/sys/fs/cgroup')/rel[4:]).resolve(strict=True);need(cg.is_relative_to('/sys/fs/cgroup') and cg.name in {cid,'docker-'+cid+'.scope'},'scope owner')
        v=lambda n:(cg/n).read_text().strip()
        need(v('memory.max')==str(cap) and v('memory.swap.max')=='0' and v('memory.oom.group')=='0' and v('pids.max')=='64','actual hard cap')
        ids={int(x) for x in v('cgroup.procs').split()}
        need((diagnostic and row['phase']=='MEMORY_HOLD') or (not diagnostic and row['phase'] in ('READY','LIVE','REAPED','REJECTED')),'diagnostic phase isolation')
        ready=(len(row['pids'])==2 if diagnostic else row['phase'] in ('READY','LIVE'))
        need(pid in ids and len(ids)==(2 if ready else 1),'exact host PID set')
        child=None;childproof=False
        if ready:
            MILESTONE='CHILD_PIDFD'
            cpid=next(x for x in ids if x!=pid);cp=pathlib.Path('/proc')/str(cpid);cst=start(cp);cdf=os.pidfd_open(cpid,0)
            MILESTONE='CHILD_STATUS'
            fields=dict(s.split(':',1) for s in (cp/'status').read_text().splitlines() if ':' in s)
            need(int(fields['PPid'])==pid and fields['Uid'].split()==['65534']*4 and fields['NoNewPrivs'].strip()=='1' and int(fields['Seccomp_filters'])>=2,'actual child scope')
            ns=int(fields['NSpid'].split()[-1]);need(set(row['pids'])=={1,ns},'namespace PID binding')
            MILESTONE='CHILD_CGROUP'
            need((cp/'cgroup').read_text().strip()==rel,'same exact cgroup')
            MILESTONE='CHILD_PARENT_ATTESTATION'
            proof=row['trusted_child_identity']
            need(proof=={'inner_pid':ns,'start_ticks':cst,'exact_argv':True,'same_executable_inode':True},'trusted direct parent exact exec bound to independently observed child PID/start')
            # External independently checks child identity/liveness/cgroup and
            # binds trusted same-UID parent attestation; does not dereference
            # cross-UID executable or claim independent argv/exe inspection.
            child=(cpid,cst);need(child_owner is None or child_owner==child,'child changed')
            need(start(cp)==cst,'child exit/race');import select;need(not select.select([cdf],[],[],0)[0],'child no longer live')
            childproof=True
        else:need(row['pids']==[1],'parent sole after reap')
        MILESTONE='CGROUP_ACCOUNTING'
        try:obs=diag_capture(v)
        except (ValueError,OSError):raise RuntimeError('memory observation malformed') from None
        events=obs['events'];peak=obs['peak'];po=row['memory_observation']
        need(diag_valid(po) and row['events']==po['events'] and row['peak']==po['peak'] and row['cap']==po['cap'] and row['swap']==po['swap'] and row['group']==po['group'],'parent memory observation binding')
        need(row['cap']==cap and row['swap']==row['group']==0 and row['parent_filters']>=2,'worker limits')
        reserve=available();need(reserve>=1024**3,'available reserve')
        again=inspect(cid)['State'];need(again['Running'] and again['Pid']==pid and start(p)==st and (owner is None or owner==(pid,st)),'owner changed')
        import select;need(not select.select([fd],[],[],0)[0],'parent exited')
        proof={'peak':peak,'events':events,'available':reserve,'pids_count':len(ids),'same_cgroup_child_identity_verified':childproof,'file_bytes':obs['stat']['file'],'exact_exec_verified_by_trusted_parent_bound_to_external_pid_start':childproof,'memory_observation':obs}
        if diagnostic:
            # Never the ordinary live path. The caller must emit HOLD then terminate;
            # monotone comparison only captures independently observed counters.
            need(diag_hold_external_binding(po,obs),'diagnostic counter binding')
            return (pid,st),child,dict(proof,diagnostic_only=True)
        if any(events.values()) or not diag_zero_accept(obs):
            print(json.dumps({'status':'HOST_MEMORY_HOLD','phase':row['phase'],'subphase':row.get('subphase',row['phase']),'memory_observation':obs,'pids_count':len(ids),'same_owner_verified':True,'same_cgroup_child_identity_verified':childproof},sort_keys=True),flush=True)
        # Original exact zero/equality rule is NOT relaxed by diagnostic capture.
        need(events==row['events'] and set(events)==diag_EVENTS and row['peak']<=peak<=cap,'actual events/peak')
        if row['phase']=='REJECTED':need(events['oom']>=1 and events['oom_kill']>=1,'actual kernel OOM kill')
        else:need(all(n==0 for n in events.values()),'no memory events')
        need(diag_zero_accept(obs) and diag_zero_accept(po),'memory observation limits')
        return (pid,st),child,proof
    finally:
        if cdf is not None:os.close(cdf)
        os.close(fd)
def first(p,until):
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ,'stdout');s.register(p.stderr,selectors.EVENT_READ,'stderr')
        out=b'';err=b''
        while time.monotonic()<until:
            need(available()>=1024**3,'host reserve during model')
            for k,_ in s.select(timeout=.25):
                b=os.read(k.fileobj.fileno(),4096)
                if not b:s.unregister(k.fileobj);continue
                if k.data=='stdout':out+=b
                else:err+=b
                need(len(out)<=131072 and len(err)<=16384,'bounded output')
            if b'\n' in out:
                row,rest=out.split(b'\n',1);need(not rest and not err,'unexpected output')
                o=json.loads(row)
                if o.get('phase')=='PARENT_HOLD':
                    phases={'PARENT_START','ARCHIVE_VERIFY','INITIAL_EXEC','CHILD_READY','PARENT_CHILD_IDENTITY','CHILD_LIVE','CHILD_REAP','CHILD_OOM_REAP','MODEL_CHARGE','MODEL_LOAD','MODEL_COMPLETION'}
                    need(o.get('milestone') in phases,'parent diagnostic milestone')
                    typ=o.get('error_type');err=o.get('errno');code=o.get('guard_code')
                    need(isinstance(typ,str) and typ.isidentifier() and len(typ)<=60 and (err is None or type(err) is int) and isinstance(code,str) and (code=='UNKNOWN_FIXED_TYPE' or (len(code)==4 and code[0]=='P' and code[1:].isdigit())),'parent diagnostic type')
                    print(json.dumps({'status':'PARENT_HOLD','milestone':o['milestone'],'error_type':typ,'errno':err,'guard_code':code}),flush=True)
                return o
            need(p.poll() is None,'worker exited before handshake')
    raise RuntimeError('stage timeout')
def send(p,w,n):
    p.stdin.write((w+' '+n+'\n').encode());p.stdin.flush()

HOLD_STAGES={'READY':{'PARENT_START','ARCHIVE_VERIFY','READY'},'CHARGED':{'CHARGED'},'LOADED':{'LOADED'},'RESULT':{'RESULT'},'REAPED':{'REAPED'}}
def wait_phase(p,deadline,cid,expected,cap,child,nonce,mode,owner=None,cowner=None):
    row=first(p,deadline)
    if row.get('phase')!='MEMORY_HOLD':return row
    # Exact shape: neither model output, arbitrary extra strings, nor nonce is
    # printed. Malformed/late/foreign diagnostics can never be accepted.
    fields={'phase','nonce','mode','subphase','guard_code','memory_observation','events','peak','cap','swap','group','pids','parent_filters','trusted_child_identity'}
    need(set(row)==fields and row['nonce']==nonce and row['mode']==mode and row['subphase'] in HOLD_STAGES[expected] and row['guard_code']=='P092','memory hold binding')
    po=row['memory_observation'];need(diag_valid(po) and any(po['events'].values()),'memory hold numeric schema')
    stage_name=row['subphase'];print(json.dumps({'status':'PARENT_MEMORY_HOLD_OBSERVED','subphase':stage_name,'guard_code':'P092','memory_observation':po},sort_keys=True),flush=True)
    try:
        _,_,ext=live(cid,row,cap,child,nonce,mode,owner,cowner,diagnostic=True)
        need(ext['diagnostic_only'] is True,'diagnostic scope')
    except Exception as x:
        print(json.dumps({'status':'HOLD_EXTERNAL_UNAVAILABLE','subphase':stage_name,'guard_code':guard_code(x)},sort_keys=True),flush=True)
        raise RuntimeError('memory hold; no retry') from None
    print(json.dumps({'status':'BOUND_MEMORY_HOLD_DIAGNOSTIC','subphase':stage_name,'parent':po,'external':ext},sort_keys=True),flush=True)
    # A successful diagnostic is still a failure. Only acknowledge the fixed
    # hold and require the parent to reap its exact child and terminate42.
    send(p,'HOLD_ACK',nonce)
    try:
        out,err=p.communicate(timeout=10);end=inspect(cid)['State']
        need(len(out)<=4096 and not err,'memory hold terminal bound')
        final=json.loads(out);need(set(final)=={'phase','milestone','error_type','guard_code','errno','hold_acknowledged'} and final['hold_acknowledged'] is True and final['phase']=='PARENT_HOLD' and final['milestone'] in {'PARENT_START','ARCHIVE_VERIFY','PARENT_CHILD_IDENTITY','MODEL_LOAD','MODEL_COMPLETION','CHILD_REAP'} and final['error_type']=='RuntimeError' and final['guard_code']=='P092' and final['errno'] is None,'memory hold terminal proof')
        need(p.returncode==42 and not end['Running'] and end['ExitCode']==42 and type(end['OOMKilled']) is bool,'memory hold terminal state')
        print(json.dumps({'status':'MEMORY_HOLD_TERMINAL_VERIFIED','subphase':stage_name,'exit':42,'OOMKilled':end['OOMKilled'],'accepted_output':False},sort_keys=True),flush=True)
    except Exception as x:
        print(json.dumps({'status':'HOLD_TERMINAL_UNAVAILABLE','subphase':stage_name,'guard_code':guard_code(x)},sort_keys=True),flush=True)
    raise RuntimeError('memory hold; no retry')

def stage(parent,child,artifact,deb,gomp,model,case):
    global MILESTONE
    host_gate();cap=CAP;mode='model';nonce=uuid.uuid4().hex;label='bob-granite-model-073-'+uuid.uuid4().hex;cid=None;p=None
    try:
        MILESTONE='HOST_CREATE'
        bind='type=bind,source='+str(artifact)+',target=/input/llama-b13368-bin-ubuntu-x64.tar.gz,readonly'
        dbind='type=bind,source='+str(deb)+',target=/input/libgomp1_12.2.0-14+deb12u1_amd64.deb,readonly'
        mbind='type=bind,source='+str(model)+',target=/input/granite-4.2-3b-Q4_K_M.gguf,readonly'
        marker='EXPECTED_GOMP=None # HOST_BINDS_EXACT_GOMP_PROOF';need(parent.count(marker)==1,'host binding marker');parent=parent.replace(marker,'EXPECTED_GOMP='+repr(gomp))
        need(len(parent.encode())<120000,'bounded parent argv')
        cid=docker('create','--pull=never','--platform=linux/amd64','--name',label,'--label',label,'--network=none','--cgroupns=private','--ipc=none','--user=65534:65534','--cap-drop=ALL','--security-opt=no-new-privileges:true','--read-only','--memory',str(cap),'--memory-swap',str(cap),'--cpus=2','--pids-limit=64','--restart=no','--log-driver=none','--no-healthcheck','--mount',bind,'--mount',dbind,'--mount',mbind,'--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777','--tmpfs','/work:rw,exec,nosuid,nodev,size=512m,mode=1777','--env','HOME=/tmp','--env','PYTHONDONTWRITEBYTECODE=1','-i','--entrypoint','/usr/local/bin/python',IMAGE,'-I','-c',parent,mode,nonce,child,json.dumps(case,ensure_ascii=False,separators=(',',':'))).stdout.strip()
        need(len(cid)==64 and all(t in '0123456789abcdef' for t in cid),'container ID')
        j=inspect(cid);h=j['HostConfig']
        need(j['Image']==CONFIG and j['Config']['User']=='65534:65534' and label in j['Config']['Labels'],'actual identity')
        need(h['Memory']==h['MemorySwap']==cap and h['NetworkMode']=='none' and h['CgroupnsMode']=='private' and h['ReadonlyRootfs'] and not h['Privileged'] and h['CapDrop']==['ALL'],'Docker limits')
        need(h['PidsLimit']==64 and h['NanoCpus']==2000000000 and not h.get('Binds') and not h.get('Devices') and not h.get('PortBindings') and not h.get('CapAdd'),'devices/ports')
        mounts=j['Mounts'];bs=[m for m in mounts if m['Type']=='bind']
        need(len(bs)==3 and {(m['Source'],m['Destination'],m['RW']) for m in bs}=={(str(artifact),'/input/llama-b13368-bin-ubuntu-x64.tar.gz',False),(str(deb),'/input/libgomp1_12.2.0-14+deb12u1_amd64.deb',False),(str(model),'/input/granite-4.2-3b-Q4_K_M.gguf',False)},'exact archive binds')
        need(all(m['Type']=='bind' or (m['Type']=='tmpfs' and m['Destination'] in {'/tmp','/work'} and not m.get('Source')) for m in mounts),'no extra bind')
        keys={x.split('=',1)[0] for x in j['Config']['Env']};need(keys<={'PATH','LANG','GPG_KEY','PYTHON_VERSION','PYTHON_SHA256','HOME','PYTHONDONTWRITEBYTECODE'},'unexpected env')
        # Exact owner file SHA and all-page cold proof AFTER docker create, before start.
        from cold_residency import verify_and_cold
        MILESTONE='COLD_HOST';cold_start=time.monotonic()
        cold=verify_and_cold(model,2244011552,'e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5')
        cold_seconds=round(time.monotonic()-cold_start,3)
        print(json.dumps({'status':'COLD_MODEL_VERIFIED','case_id':case['id'],'arm':case.get('arm'),'cold':cold,'cold_seconds':cold_seconds},sort_keys=True),flush=True)
        p=subprocess.Popen(['docker','start','-ai',cid],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        deadline=time.monotonic()+120
        MILESTONE='READY_HANDSHAKE';ready=wait_phase(p,deadline,cid,'READY',cap,child,nonce,mode)
        need(ready['phase']=='READY' and ready['nonce']==nonce and ready['mode']==mode and all(ready['child'][k] for k in ('threads','fork_denied','spawn_denied','no_new_privs')),'ready binding')
        owner,cowner,ext0=live(cid,ready,cap,child,nonce,mode);send(p,'READ',nonce)
        MILESTONE='MODEL_CHARGE';charged=wait_phase(p,deadline,cid,'CHARGED',cap,child,nonce,mode,owner,cowner)
        need(charged['phase']=='LIVE' and charged['subphase']=='CHARGED' and charged['nonce']==nonce and charged['model_sha256']=='e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5' and charged['file_before']==ready['file_before'] and charged['file_delta']>=2244011552,'worker full model charge')
        _,_,ext1=live(cid,charged,cap,child,nonce,mode,owner,cowner)
        need(ext1['file_bytes']-ext0['file_bytes']>=2244011552,'external full model charge')
        print(json.dumps({'status':'MODEL_FILE_CHARGE_VERIFIED','case_id':case['id'],'arm':case.get('arm'),'internal_before':charged['file_before'],'internal_after':charged['file_after'],'internal_delta':charged['file_delta'],'external_before':ext0['file_bytes'],'external_after':ext1['file_bytes'],'external_delta':ext1['file_bytes']-ext0['file_bytes'],'parent':charged['memory_observation'],'external':ext1},sort_keys=True),flush=True)
        send(p,'START',nonce)
        MILESTONE='MODEL_LOAD';loaded=wait_phase(p,deadline,cid,'LOADED',cap,child,nonce,mode,owner,cowner)
        need(loaded['phase']=='LIVE' and loaded['subphase']=='LOADED' and loaded['nonce']==nonce,'loaded binding')
        _,_,ext2=live(cid,loaded,cap,child,nonce,mode,owner,cowner);send(p,'GENERATE',nonce)
        MILESTONE='MODEL_RESULT';result=wait_phase(p,deadline,cid,'RESULT',cap,child,nonce,mode,owner,cowner)
        need(result['phase']=='LIVE' and result['subphase']=='RESULT' and result['nonce']==nonce,'result binding')
        r=result['result'];need(r['id']==case['id'] and r['arm']==case.get('arm') and r['seed']==case['seed'] and r['kind']==case['kind'],'exact case output')
        _,_,ext3=live(cid,result,cap,child,nonce,mode,owner,cowner);send(p,'REAP',nonce)
        MILESTONE='REAP_HANDSHAKE';final=wait_phase(p,deadline,cid,'REAPED',cap,child,nonce,mode,owner,cowner)
        need(final['phase']=='REAPED' and final['nonce']==nonce and final['mode']==mode and final['child_exit']==0 and final['accepted'] is True and final['id']==case['id'] and final['arm']==case.get('arm'),'reaped proof')
        _,_,ext4=live(cid,final,cap,child,nonce,mode,owner)
        MILESTONE='TERMINAL_HANDSHAKE';send(p,'FINAL',nonce);out,err=p.communicate(timeout=10);end=inspect(cid)['State']
        need(not out and not err and p.returncode==0 and not end['Running'] and end['ExitCode']==0 and not end['OOMKilled'],'terminal acceptance')
    except Exception as x:
        end=inspect(cid)['State'] if cid else {}
        print(json.dumps({'status':'HOLD_MODEL_CASE','milestone':MILESTONE,'error_type':type(x).__name__,'guard_code':guard_code(x),'errno':x.errno if isinstance(x,OSError) else None,'terminal':{k:end.get(k) for k in ('Running','ExitCode','OOMKilled')}}),flush=True)
        raise RuntimeError('model case failed; no retry') from None
    finally:
        if p is not None and p.poll() is None:p.kill();p.wait()
        clean(label,cid)
        print(json.dumps({'status':'OWNED_CONTAINER_CLEANUP_VERIFIED','mode':mode}),flush=True)
    for row in (ready,charged,loaded,result,final):row.pop('nonce')
    return {'cold':cold,'cold_seconds':cold_seconds,'ready':ready,'charged':charged,'loaded':loaded,'result':result,'final':final,'external_ready':ext0,'external_charge':ext1,'external_loaded':ext2,'external_result':ext3,'external_final':ext4,'terminal_exit':0,'oom_killed':False,'cleanup':True}
GUARD_CODES={'Docker cgroup2 x64': 'H001', 'Docker limits': 'H002', 'actual cgroup': 'H003', 'actual child scope': 'H004', 'actual events/peak': 'H005', 'actual hard cap': 'H006', 'actual identity': 'H007', 'actual kernel OOM kill': 'H008', 'ambiguous cleanup': 'H009', 'available reserve': 'H010', 'bounded output': 'H011', 'cgroup v2': 'H012', 'child changed': 'H013', 'child exit/race': 'H014', 'child no longer live': 'H015', 'cleanup owner': 'H016', 'cleanup unverified': 'H017', 'container ID': 'H018', 'container identity': 'H019', 'devices/ports': 'H020', 'exact host PID set': 'H021', 'host reserve': 'H022', 'live proof': 'H023', 'namespace PID binding': 'H024', 'negative rejection': 'H025', 'no bind/volume': 'H026', 'no memory events': 'H027', 'not live': 'H028', 'owner changed': 'H029', 'parent diagnostic milestone': 'H030', 'parent diagnostic type': 'H031', 'parent exited': 'H032', 'parent sole after reap': 'H033', 'pinned image': 'H034', 'ready binding': 'H035', 'reaped proof': 'H036', 'reviewed hosted x64 only': 'H037', 'same exact cgroup': 'H038', 'scope owner': 'H039', 'terminal acceptance': 'H040', 'trusted direct parent exact exec bound to independently observed child PID/start': 'H041', 'unexpected env': 'H042', 'unexpected output': 'H043', 'worker exited before handshake': 'H044', 'worker limits': 'H045'}
GUARD_CODES.update({'diagnostic phase isolation':'H046','memory observation malformed':'H047','parent memory observation binding':'H048','diagnostic counter binding':'H049','memory observation limits':'H050','memory hold binding':'H051','memory hold numeric schema':'H052','diagnostic scope':'H053','memory hold terminal bound':'H054','memory hold terminal proof':'H055','memory hold terminal state':'H056','memory hold; no retry':'H057'})
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
