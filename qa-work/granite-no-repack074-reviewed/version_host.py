"""One reviewed synthetic topology experiment only."""
import hashlib,json,os,pathlib,selectors,shutil,subprocess,sys,tempfile,time,uuid
IMAGE='docker.io/library/python@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7'
CONFIG='sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68'
CAP=3758096384
NEG=96*1024**2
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
def live(cid,row,cap,child_code,nonce,mode,owner=None,child_owner=None):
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
        ready=row['phase'] in ('READY','LIVE')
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
        events={k:int(n) for k,n in (s.split() for s in v('memory.events').splitlines())};peak=int(v('memory.peak'))
        need(events==row['events'] and set(events)=={'high','low','max','oom','oom_group_kill','oom_kill','sock_throttled'} and row['peak']<=peak<=cap,'actual events/peak')
        if row['phase']=='REJECTED':need(events['oom']>=1 and events['oom_kill']>=1,'actual kernel OOM kill')
        else:need(all(n==0 for n in events.values()),'no memory events')
        need(row['cap']==cap and row['swap']==row['group']==0 and row['parent_filters']>=2,'worker limits')
        reserve=available();need(reserve>=1024**3,'available reserve')
        again=inspect(cid)['State'];need(again['Running'] and again['Pid']==pid and start(p)==st and (owner is None or owner==(pid,st)),'owner changed')
        import select;need(not select.select([fd],[],[],0)[0],'parent exited')
        return (pid,st),child,{'peak':peak,'events':events,'available':reserve,'pids_count':len(ids),'same_cgroup_child_identity_verified':childproof,'exact_exec_verified_by_trusted_parent_bound_to_external_pid_start':childproof}
    finally:
        if cdf is not None:os.close(cdf)
        os.close(fd)
def first(p):
    until=time.monotonic()+25
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ,'stdout');s.register(p.stderr,selectors.EVENT_READ,'stderr')
        out=b'';err=b''
        while time.monotonic()<until:
            for k,_ in s.select(timeout=.25):
                b=os.read(k.fileobj.fileno(),4096)
                if not b:s.unregister(k.fileobj);continue
                if k.data=='stdout':out+=b
                else:err+=b
                need(len(out)<=8192 and len(err)<=16384,'bounded output')
            if b'\n' in out:
                row,rest=out.split(b'\n',1);need(not rest and not err,'unexpected output')
                o=json.loads(row)
                if o.get('phase')=='PARENT_HOLD':
                    phases={'PARENT_START','ARCHIVE_VERIFY','INITIAL_EXEC','CHILD_READY','PARENT_CHILD_IDENTITY','CHILD_LIVE','CHILD_REAP','CHILD_OOM_REAP'}
                    need(o.get('milestone') in phases,'parent diagnostic milestone')
                    typ=o.get('error_type');err=o.get('errno');code=o.get('guard_code')
                    need(isinstance(typ,str) and typ.isidentifier() and len(typ)<=60 and (err is None or type(err) is int) and isinstance(code,str) and (code=='UNKNOWN_FIXED_TYPE' or (len(code)==4 and code[0]=='P' and code[1:].isdigit())),'parent diagnostic type')
                    print(json.dumps({'status':'PARENT_HOLD','milestone':o['milestone'],'error_type':typ,'errno':err,'guard_code':code}),flush=True)
                return o
            need(p.poll() is None,'worker exited before handshake')
    raise RuntimeError('stage timeout')
def send(p,w,n):
    p.stdin.write((w+' '+n+'\n').encode());p.stdin.flush()

def stage(parent,child,artifact,deb,gomp):
    global MILESTONE
    host_gate();cap=CAP;mode='version';nonce=uuid.uuid4().hex;label='bob-granite-version-073-'+uuid.uuid4().hex;cid=None;p=None
    try:
        MILESTONE='HOST_CREATE'
        bind='type=bind,source='+str(artifact)+',target=/input/llama-b13368-bin-ubuntu-x64.tar.gz,readonly'
        dbind='type=bind,source='+str(deb)+',target=/input/libgomp1_12.2.0-14+deb12u1_amd64.deb,readonly'
        marker='EXPECTED_GOMP=None # HOST_BINDS_EXACT_GOMP_PROOF';need(parent.count(marker)==1,'host binding marker');parent=parent.replace(marker,'EXPECTED_GOMP='+repr(gomp))
        need(len(parent.encode())<120000,'bounded parent argv')
        cid=docker('create','--pull=never','--platform=linux/amd64','--name',label,'--label',label,'--network=none','--cgroupns=private','--ipc=none','--user=65534:65534','--cap-drop=ALL','--security-opt=no-new-privileges:true','--read-only','--memory',str(cap),'--memory-swap',str(cap),'--cpus=2','--pids-limit=64','--restart=no','--log-driver=none','--no-healthcheck','--mount',bind,'--mount',dbind,'--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777','--tmpfs','/work:rw,exec,nosuid,nodev,size=512m,mode=1777','--env','HOME=/tmp','--env','PYTHONDONTWRITEBYTECODE=1','-i','--entrypoint','/usr/local/bin/python',IMAGE,'-I','-c',parent,mode,nonce,child).stdout.strip()
        need(len(cid)==64 and all(t in '0123456789abcdef' for t in cid),'container ID')
        j=inspect(cid);h=j['HostConfig']
        need(j['Image']==CONFIG and j['Config']['User']=='65534:65534' and label in j['Config']['Labels'],'actual identity')
        need(h['Memory']==h['MemorySwap']==cap and h['NetworkMode']=='none' and h['CgroupnsMode']=='private' and h['ReadonlyRootfs'] and not h['Privileged'] and h['CapDrop']==['ALL'],'Docker limits')
        need(h['PidsLimit']==64 and h['NanoCpus']==2000000000 and not h.get('Binds') and not h.get('Devices') and not h.get('PortBindings') and not h.get('CapAdd'),'devices/ports')
        mounts=j['Mounts'];bs=[m for m in mounts if m['Type']=='bind']
        need(len(bs)==2 and {(m['Source'],m['Destination'],m['RW']) for m in bs}=={(str(artifact),'/input/llama-b13368-bin-ubuntu-x64.tar.gz',False),(str(deb),'/input/libgomp1_12.2.0-14+deb12u1_amd64.deb',False)},'exact archive binds')
        need(all(m['Type']=='bind' or (m['Type']=='tmpfs' and m['Destination'] in {'/tmp','/work'} and not m.get('Source')) for m in mounts),'no extra bind')
        keys={x.split('=',1)[0] for x in j['Config']['Env']};need(keys<={'PATH','LANG','GPG_KEY','PYTHON_VERSION','PYTHON_SHA256','HOME','PYTHONDONTWRITEBYTECODE'},'unexpected env')
        p=subprocess.Popen(['docker','start','-ai',cid],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        MILESTONE='READY_HANDSHAKE';ready=first(p)
        need(ready['phase']=='READY' and ready['nonce']==nonce and ready['mode']==mode and all(ready['child'][k] for k in ('threads','fork_denied','spawn_denied','no_new_privs')) and ready['server_sha256']=='83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006' and ready['gomp_sha256']==gomp['lib_sha256'],'ready binding')
        owner,cowner,ext0=live(cid,ready,cap,child,nonce,mode);send(p,'START',nonce)
        MILESTONE='REAP_HANDSHAKE';final=first(p)
        need(final['phase']=='REAPED' and final['nonce']==nonce and final['mode']==mode and final['child_exit']==0 and final['accepted'] is True and final['server_sha256']==ready['server_sha256'] and final['gomp_sha256']==ready['gomp_sha256'],'reaped proof')
        v=final['version'];need(v['version_tag']=='b13368' and v['commit_prefix']=='7b923e6' and 0<v['stdout_bytes']+v['stderr_bytes']<=32768,'version output')
        _,_,ext1=live(cid,final,cap,child,nonce,mode,owner)
        MILESTONE='TERMINAL_HANDSHAKE';send(p,'FINAL',nonce);out,err=p.communicate(timeout=10);end=inspect(cid)['State']
        need(not out and not err and p.returncode==0 and not end['Running'] and end['ExitCode']==0 and not end['OOMKilled'],'terminal acceptance')
    except Exception as x:
        end=inspect(cid)['State'] if cid else {}
        print(json.dumps({'status':'HOLD_VERSION','milestone':MILESTONE,'error_type':type(x).__name__,'guard_code':guard_code(x),'errno':x.errno if isinstance(x,OSError) else None,'terminal':{k:end.get(k) for k in ('Running','ExitCode','OOMKilled')}}),flush=True)
        raise RuntimeError('version gate failed; no retry') from None
    finally:
        if p is not None and p.poll() is None:p.kill();p.wait()
        clean(label,cid)
        print(json.dumps({'status':'OWNED_CONTAINER_CLEANUP_VERIFIED','mode':mode}),flush=True)
    ready.pop('nonce');final.pop('nonce')
    return {'ready':ready,'final':final,'external_ready':ext0,'external_final':ext1,'terminal_exit':0,'oom_killed':False,'cleanup':True}
GUARD_CODES={'Docker cgroup2 x64': 'H001', 'Docker limits': 'H002', 'actual cgroup': 'H003', 'actual child scope': 'H004', 'actual events/peak': 'H005', 'actual hard cap': 'H006', 'actual identity': 'H007', 'actual kernel OOM kill': 'H008', 'ambiguous cleanup': 'H009', 'available reserve': 'H010', 'bounded output': 'H011', 'cgroup v2': 'H012', 'child changed': 'H013', 'child exit/race': 'H014', 'child no longer live': 'H015', 'cleanup owner': 'H016', 'cleanup unverified': 'H017', 'container ID': 'H018', 'container identity': 'H019', 'devices/ports': 'H020', 'exact host PID set': 'H021', 'host reserve': 'H022', 'live proof': 'H023', 'namespace PID binding': 'H024', 'negative rejection': 'H025', 'no bind/volume': 'H026', 'no memory events': 'H027', 'not live': 'H028', 'owner changed': 'H029', 'parent diagnostic milestone': 'H030', 'parent diagnostic type': 'H031', 'parent exited': 'H032', 'parent sole after reap': 'H033', 'pinned image': 'H034', 'ready binding': 'H035', 'reaped proof': 'H036', 'reviewed hosted x64 only': 'H037', 'same exact cgroup': 'H038', 'scope owner': 'H039', 'terminal acceptance': 'H040', 'trusted direct parent exact exec bound to independently observed child PID/start': 'H041', 'unexpected env': 'H042', 'unexpected output': 'H043', 'worker exited before handshake': 'H044', 'worker limits': 'H045'}
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
