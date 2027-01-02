"""Runtime-only reviewed acquisition and offline nonexecuting inventory."""
import hashlib,json,os,pathlib,re,selectors,shutil,subprocess,sys,tempfile,time,uuid
IMAGE='docker.io/library/python@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7'
CONFIG='sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68'
CAP=3758096384
SIZE=2244011552
SHA='e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5'
NAME='granite-4.2-3b-Q4_K_M.gguf'
def publisher_exact(o):
    # Full pins independently matched by host before accepting acquisition.
    return (type(o) is dict and o.get('distribution')=='ibm/granite4.2:3b-q4_K_M'
        and o.get('immutable_model_digest')==SHA and o.get('model_sha256')==SHA
        and type(o.get('model_bytes')) is int and o['model_bytes']==SIZE
        and o.get('manifest_sha256')=='7a65e6414ad66ecf95515ba9292530a168d6f97860044ada11809795dca5bdde'
        and type(o.get('manifest_bytes')) is int and 0<o['manifest_bytes']<=65536
        and o.get('license')=='Apache-2.0' and o.get('license_sha256')=='58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd'
        and type(o.get('license_bytes')) is int and o['license_bytes']==11357)
def need(v,m):
    if not v:raise RuntimeError(m)
def docker(*args,timeout=30,check=True):
    return subprocess.run(['docker',*args],text=True,capture_output=True,timeout=timeout,check=check)
def inspect(cid):
    x=json.loads(docker('inspect',cid).stdout);need(len(x)==1 and x[0]['Id']==cid,'container identity');return x[0]
def available():return int(next(x.split()[1] for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
def host_gate():
    need(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_OS')=='Linux' and os.environ.get('RUNNER_ARCH')=='X64' and os.environ.get('REVIEWED_GRANITE_RUNTIME_073')=='yes','reviewed hosted x64 required')
    need(os.getuid()==os.geteuid()!=0,'host nonroot')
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
    need(not docker('container','ls','-a','--no-trunc','--filter','label='+label,'--format','{{.ID}}').stdout.strip(),'cleanup not proved')
def live(cid,row,owner=None):
    j=inspect(cid)['State'];pid=j['Pid'];need(j['Running'] and type(pid) is int and pid>0,'not live')
    p=pathlib.Path('/proc')/str(pid);start=lambda:(p/'stat').read_text().rsplit(')',1)[1].split()[19]
    st=start();fd=os.pidfd_open(pid,0)
    try:
        rel=(p/'cgroup').read_text().strip();need(rel.startswith('0::/') and '\n' not in rel,'actual cgroup')
        cg=(pathlib.Path('/sys/fs/cgroup')/rel[4:]).resolve(strict=True)
        need(cg.is_relative_to('/sys/fs/cgroup') and cg.name in {cid,'docker-'+cid+'.scope'},'scope owner')
        v=lambda n:(cg/n).read_text().strip()
        need(v('memory.max')==str(CAP) and v('memory.swap.max')=='0' and v('memory.oom.group')=='0' and v('pids.max')=='64','actual hard cap')
        need({int(x) for x in v('cgroup.procs').split()}=={pid},'actual sole PID')
        events={k:int(n) for k,n in (s.split() for s in v('memory.events').splitlines())};peak=int(v('memory.peak'))
        need(events==row['events'] and set(events)=={'high','low','max','oom','oom_group_kill','oom_kill','sock_throttled'} and all(n==0 for n in events.values()) and row['peak']<=peak<=CAP,'actual cap/events')
        need(row['cap']==CAP and row['swap']==row['group']==0 and row['pid']==1 and row['filters']>=2,'worker limits')
        reserve=available();need(reserve>=1024**3,'available reserve')
        again=inspect(cid)['State'];need(again['Running'] and again['Pid']==pid and start()==st and (owner is None or owner==(pid,st)),'owner changed')
        import select
        need(not select.select([fd],[],[],0)[0],'PID exit')
        return (pid,st),{'peak':peak,'events':events,'available':reserve,'sole_pid':True}
    finally:os.close(fd)
def first(p):
    until=time.monotonic()+900
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ,'stdout');s.register(p.stderr,selectors.EVENT_READ,'stderr')
        out=b'';err=b''
        while time.monotonic()<until:
            need(available()>=1024**3,'host reserve during acquisition')
            for k,_ in s.select(timeout=.25):
                b=os.read(k.fileobj.fileno(),4096)
                if not b:s.unregister(k.fileobj);continue
                if k.data=='stdout':out+=b
                else:err+=b
                need(len(out)<=131072 and len(err)<=16384,'bounded output')
            if b'\n' in out:
                row,rest=out.split(b'\n',1)
                if rest or err:print(json.dumps({'status':'HOLD_TRANSPORT','stdout_bytes':len(out),'stderr_bytes':len(err),'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()}),flush=True)
                need(not rest and not err,'unexpected output')
                return json.loads(row)
            need(p.poll() is None,'worker exited before handshake')
    raise RuntimeError('stage timeout')
def stage(kind,code,acq):
    need(kind=="acquire","model acquisition only");host_gate();nonce=uuid.uuid4().hex;label='bob-granite-runtime-073-'+uuid.uuid4().hex
    uid=os.getuid();gid=os.getgid();cid=None;p=None
    # Owner-owned private single directory only in network phase, exact fixed file only in offline phase.
    network='bridge' if kind=='acquire' else 'none'
    bind=f'type=bind,source={acq},target=/acquire' if kind=='acquire' else f'type=bind,source={acq/NAME},target=/input/{NAME},readonly'
    user=f'{uid}:{gid}' if kind=='acquire' else '65534:65534'
    env=['--env','REVIEWED_GRANITE_ACQUISITION_073=yes'] if kind=='acquire' else []
    tmp=['--tmpfs','/work:rw,noexec,nosuid,nodev,size=512m,mode=1777'] if kind=='offline' else []
    try:
        cid=docker('create','--pull=never','--platform=linux/amd64','--name',label,'--label',label,
            '--network='+network,'--cgroupns=private','--ipc=none','--user='+user,
            '--cap-drop=ALL','--security-opt=no-new-privileges:true','--read-only',
            '--memory',str(CAP),'--memory-swap',str(CAP),'--cpus=2','--pids-limit=64',
            '--restart=no','--log-driver=none','--no-healthcheck','--mount',bind,
            '--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777','--env','HOME=/tmp','--env','PYTHONDONTWRITEBYTECODE=1',
            *env,*tmp,'-i','--entrypoint','/usr/local/bin/python',IMAGE,'-I','-c',code,kind,nonce).stdout.strip()
        need(len(cid)==64 and all(t in '0123456789abcdef' for t in cid),'container ID')
        j=inspect(cid);h=j['HostConfig']
        need(j['Image']==CONFIG and j['Config']['User']==user and label in j['Config']['Labels'],'actual identity')
        need(h['Memory']==h['MemorySwap']==CAP and h['NetworkMode']==network and h['CgroupnsMode']=='private' and h['ReadonlyRootfs'] and not h['Privileged'] and h['CapDrop']==['ALL'],'Docker limits')
        need(h['PidsLimit']==64 and h['NanoCpus']==2000000000 and not h.get('Binds') and not h.get('Devices') and not h.get('PortBindings') and not h.get('CapAdd'),'devices/ports')
        mounts=j['Mounts'];bs=[m for m in mounts if m['Type']=='bind']
        expected_source=acq if kind=='acquire' else acq/NAME;expected_dest='/acquire' if kind=='acquire' else '/input/'+NAME
        need(len(bs)==1 and bs[0]['Source']==str(expected_source) and bs[0]['Destination']==expected_dest and bs[0]['RW']==(kind=='acquire'),'exact mount')
        allowed_tmp={'/tmp','/work'} if kind=='offline' else {'/tmp'}
        need(all(m['Type']=='bind' or (m['Type']=='tmpfs' and m['Destination'] in allowed_tmp and not m.get('Source')) for m in mounts),'extra mount')
        keys={x.split('=',1)[0] for x in j['Config']['Env']}
        expected={'PATH','LANG','GPG_KEY','PYTHON_VERSION','PYTHON_SHA256','HOME','PYTHONDONTWRITEBYTECODE'}
        if kind=='acquire':expected.add('REVIEWED_GRANITE_ACQUISITION_073')
        need(keys<=expected,'unexpected env key')
        p=subprocess.Popen(['docker','start','-ai',cid],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        ready=first(p);need(ready['phase']=='READY' and ready['stage']==kind and ready['nonce']==nonce,'READY binding')
        owner,before=live(cid,ready)
        p.stdin.write(('START '+nonce+'\n').encode());p.stdin.flush()
        result=first(p)
        if result.get('phase')=='HOLD':
            allowed_milestones={'OLLAMA_METADATA','OLLAMA_TRANSFER','MODEL_METADATA','ACQUIRE_RUNTIME','ARCHIVE_HASH','TAR_INVENTORY','MEMBER_HASH','ELF','LINK_SCOPE','SERVER_SHA'}
            code=result.get('guard_code');milestone=result.get('milestone');typ=result.get('error_type')
            need(milestone in allowed_milestones and isinstance(code,str) and (code in ('UNKNOWN_FIXED_TYPE','REGISTRY_TRANSPORT') or re.fullmatch(r'G[0-9]{3}',code)) and isinstance(typ,str) and re.fullmatch(r'[A-Za-z0-9_]{1,60}',typ),'worker diagnostic schema')
            if code=='REGISTRY_TRANSPORT':
                tr=result.get('transport');tc=result.get('transport_code')
                allowed_codes={'REDIRECT_SCOPE','HTTP_STATUS_OR_ENCODING','HTTP_ERROR','REDIRECT_COUNT_OR_LOCATION','OPEN_TRANSPORT','SMALL_READ_TRANSPORT','SMALL_SIZE_BOUND','MODEL_LENGTH_HEADER','MODEL_READ_TRANSPORT','MODEL_SIZE_BOUND','MODEL_WRITE','MODEL_FSYNC','MODEL_SHA_SIZE','MODEL_MEMORY'}
                need(tc in allowed_codes and isinstance(tr,dict) and set(tr)=={'host','redirects','http_status','bytes','phase'} and tr['host'] in (None,'REGISTRY','R2') and type(tr['redirects']) is int and 0<=tr['redirects']<=3 and (tr['http_status'] is None or type(tr['http_status']) is int and 100<=tr['http_status']<=599) and type(tr['bytes']) is int and 0<=tr['bytes']<=SIZE+1 and tr['phase'] in ('MANIFEST','LICENSE','MODEL_OPEN','MODEL_READ','MODEL_FSYNC'),'registry diagnostic schema')
                print(json.dumps({'status':'REGISTRY_TRANSFER_HOLD','code':tc,'trace':tr}),flush=True)
            out,err=p.communicate(timeout=10);terminal=inspect(cid)['State']
            print(json.dumps({'status':'HOLD_WORKER','stage':kind,'milestone':milestone,'guard_code':code,'error_type':typ,'terminal':{k:terminal[k] for k in ('Running','ExitCode','OOMKilled')},'client_exit':p.returncode,'stdout_bytes':len(out),'stderr_bytes':len(err),'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()}),flush=True)
            raise RuntimeError('worker HOLD')
        need(result['phase']=='CANDIDATE' and result['stage']==kind and result['nonce']==nonce,'candidate binding')
        _,after=live(cid,result,owner)
        if kind=='acquire':
            proof=result['proof'];need(proof['sha256']==SHA and proof['bytes']==SIZE and proof['artifact']==NAME and publisher_exact(proof['publisher']),'exact acquisition and publisher')
        else:need(result['proof']['server_sha256']=='83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006' and result['proof']['executed'] is False and result['proof']['license_closure'] is False,'exact nonexecuting inventory')
        p.stdin.write(('ACK '+nonce+'\n').encode());p.stdin.flush()
        out,err=p.communicate(timeout=10);end=inspect(cid)['State']
        need(not out and not err and p.returncode==0 and not end['Running'] and end['ExitCode']==0 and not end['OOMKilled'],'terminal acceptance')
    except Exception as x:
        # Fixed stage/type and actual terminal state where available; no stdout/URL/env.
        end=inspect(cid)['State'] if cid else {}
        print(json.dumps({'status':'HOLD_STAGE','stage':kind,'error_type':type(x).__name__,'terminal':{k:end.get(k) for k in ('Running','ExitCode','OOMKilled')}}),flush=True)
        raise RuntimeError('runtime-only stage failed; no retry') from None
    finally:
        if p is not None and p.poll() is None:p.kill();p.wait()
        clean(label,cid)
        print(json.dumps({'status':'OWNED_CONTAINER_CLEANUP_VERIFIED','stage':kind}),flush=True)
    result.pop('nonce');ready.pop('nonce')
    return {'stage':kind,'worker':result,'baseline':ready,'external_before':before,'external_after':after,'terminal_exit':0,'oom_killed':False,'cleanup':True}
def main(code):
    host_gate()
    d=None
    try:
        with tempfile.TemporaryDirectory(prefix='bob-granite-runtime-073-',dir=os.environ['RUNNER_TEMP']) as d:
            d=pathlib.Path(d);acq=d/'owned';acq.mkdir(mode=0o700)
            cfg=d/'docker-config';cfg.mkdir();os.environ['DOCKER_CONFIG']=str(cfg)
            prior=docker('image','inspect',IMAGE,check=False).returncode==0
            try:
                docker('pull','--platform=linux/amd64',IMAGE,timeout=90)
                im=json.loads(docker('image','inspect',IMAGE).stdout)[0]
                need(im['Id']==CONFIG and im['Architecture']=='amd64' and im['Os']=='linux','image identity')
                first=stage('acquire',code,acq)
                f=acq/NAME;need(set(p.name for p in acq.iterdir())=={NAME} and f.is_file() and not f.is_symlink(),'one exact artifact')
                st=f.stat();need(st.st_size==SIZE and st.st_nlink==1 and st.st_uid==os.getuid() and not st.st_mode&0o222,'artifact ownership')
                # No host streaming or loading the archive, only second worker reads exact file.
                print(json.dumps({'status':'PASS_EXACT_PINNED_RUNTIME_ACQUISITION','proof':first,'artifact_sha256':SHA,'artifact_bytes':SIZE},sort_keys=True),flush=True)
                second=stage('offline',code,acq)
                need(set(p.name for p in acq.iterdir())=={NAME} and f.stat().st_ino==st.st_ino,'artifact unchanged')
            finally:
                if not prior:docker('image','rm',IMAGE,check=False)
    finally:
        if d is not None:
            need(not d.exists(),'private cleanup missing')
            print(json.dumps({'status':'PRIVATE_ARTIFACT_CLEANUP_VERIFIED'}),flush=True)
    print(json.dumps({'status':'PASS_RUNTIME_INVENTORY_ONLY_NO_MODEL','acquisition':first,'offline':second,'private_artifact_cleanup':not d.exists()},sort_keys=True))
if __name__=='__main__':main(pathlib.Path(sys.argv[1]).read_text())
