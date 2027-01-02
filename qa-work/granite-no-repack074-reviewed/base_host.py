"""Base-only isolated ABI inventory."""
import hashlib,json,os,pathlib,re,selectors,shutil,subprocess,sys,tempfile,time,uuid
IMAGE='docker.io/library/python@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7'
CONFIG='sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68'
CAP=3758096384
def need(v,m):
    if not v:raise RuntimeError(m)
def docker(*args,timeout=30,check=True):
    return subprocess.run(['docker',*args],text=True,capture_output=True,timeout=timeout,check=check)
def inspect(cid):
    x=json.loads(docker('inspect',cid).stdout);need(len(x)==1 and x[0]['Id']==cid,'container identity');return x[0]
def available():return int(next(x.split()[1] for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
def host_gate():
    need(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_OS')=='Linux' and os.environ.get('RUNNER_ARCH')=='X64' and os.environ.get('REVIEWED_GRANITE_BASE_ABI_073')=='yes','reviewed hosted x64 required')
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
    until=time.monotonic()+120
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ,'stdout');s.register(p.stderr,selectors.EVENT_READ,'stderr')
        out=b'';err=b''
        while time.monotonic()<until:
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

def stage(code):
    host_gate();nonce=uuid.uuid4().hex;label='bob-granite-base-073-'+uuid.uuid4().hex;cid=None;p=None
    try:
        cid=docker('create','--pull=never','--platform=linux/amd64','--name',label,'--label',label,
            '--network=none','--cgroupns=private','--ipc=none','--user=65534:65534',
            '--cap-drop=ALL','--security-opt=no-new-privileges:true','--read-only',
            '--memory',str(CAP),'--memory-swap',str(CAP),'--cpus=2','--pids-limit=64',
            '--restart=no','--log-driver=none','--no-healthcheck',
            '--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777','--env','HOME=/tmp','--env','PYTHONDONTWRITEBYTECODE=1',
            '-i','--entrypoint','/usr/local/bin/python',IMAGE,'-I','-c',code,'offline',nonce).stdout.strip()
        need(len(cid)==64 and all(t in '0123456789abcdef' for t in cid),'container ID')
        j=inspect(cid);h=j['HostConfig']
        need(j['Image']==CONFIG and j['Config']['User']=='65534:65534' and label in j['Config']['Labels'],'actual identity')
        need(h['Memory']==h['MemorySwap']==CAP and h['NetworkMode']=='none' and h['CgroupnsMode']=='private' and h['ReadonlyRootfs'] and not h['Privileged'] and h['CapDrop']==['ALL'],'Docker limits')
        need(h['PidsLimit']==64 and h['NanoCpus']==2000000000 and not h.get('Binds') and not h.get('Devices') and not h.get('PortBindings') and not h.get('CapAdd'),'devices/ports')
        need(all(m['Type']=='tmpfs' and m['Destination']=='/tmp' and not m.get('Source') for m in j['Mounts']),'no bind/volume')
        keys={x.split('=',1)[0] for x in j['Config']['Env']};need(keys<={'PATH','LANG','GPG_KEY','PYTHON_VERSION','PYTHON_SHA256','HOME','PYTHONDONTWRITEBYTECODE'},'unexpected env')
        p=subprocess.Popen(['docker','start','-ai',cid],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        ready=first(p);need(ready['phase']=='READY' and ready['nonce']==nonce,'READY binding')
        owner,before=live(cid,ready)
        p.stdin.write(('START '+nonce+'\n').encode());p.stdin.flush()
        result=first(p);need(result['phase']=='CANDIDATE' and result['nonce']==nonce,'candidate binding')
        _,after=live(cid,result,owner)
        need(result['proof']['license_closure'] is False and result['proof']['native_executed'] is False,'nonexecution')
        p.stdin.write(('ACK '+nonce+'\n').encode());p.stdin.flush()
        out,err=p.communicate(timeout=10);end=inspect(cid)['State']
        need(not out and not err and p.returncode==0 and not end['Running'] and end['ExitCode']==0 and not end['OOMKilled'],'terminal acceptance')
    except Exception as x:
        end=inspect(cid)['State'] if cid else {}
        print(json.dumps({'status':'HOLD_BASE','error_type':type(x).__name__,'terminal':{k:end.get(k) for k in ('Running','ExitCode','OOMKilled')}}),flush=True)
        raise RuntimeError('base inventory failed; no retry') from None
    finally:
        if p is not None and p.poll() is None:p.kill();p.wait()
        clean(label,cid)
        print(json.dumps({'status':'OWNED_CONTAINER_CLEANUP_VERIFIED'}),flush=True)
    ready.pop('nonce');result.pop('nonce')
    return {'worker':result,'baseline':ready,'external_before':before,'external_after':after,'terminal_exit':0,'oom_killed':False,'cleanup':True}
def main(code):
    host_gate()
    with tempfile.TemporaryDirectory(prefix='bob-granite-base-073-',dir=os.environ['RUNNER_TEMP']) as d:
        cfg=pathlib.Path(d)/'docker-config';cfg.mkdir();os.environ['DOCKER_CONFIG']=str(cfg)
        prior=docker('image','inspect',IMAGE,check=False).returncode==0
        try:
            docker('pull','--platform=linux/amd64',IMAGE,timeout=90)
            im=json.loads(docker('image','inspect',IMAGE).stdout)[0]
            need(im['Id']==CONFIG and im['Architecture']=='amd64' and im['Os']=='linux','image identity')
            proof=stage(code)
        finally:
            if not prior:docker('image','rm',IMAGE,check=False)
    print(json.dumps({'status':'BASE_ABI_INVENTORY_ONLY','proof':proof,'private_cleanup':not pathlib.Path(d).exists()},sort_keys=True))
if __name__=='__main__':main(pathlib.Path(sys.argv[1]).read_text())
