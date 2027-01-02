"""Research-only additive x86-64 seccomp for one Python inference PID.
No child process or exec; ordinary native threads remain allowed.
"""
import ctypes, errno, os, platform
from pathlib import Path
C=ctypes.CDLL(None,use_errno=True)
C.prctl.argtypes=[ctypes.c_int,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_ulong]
C.prctl.restype=ctypes.c_int
class Insn(ctypes.Structure):
    _fields_=[("code",ctypes.c_ushort),("jt",ctypes.c_ubyte),("jf",ctypes.c_ubyte),("k",ctypes.c_uint32)]
class Program(ctypes.Structure):
    _fields_=[("len",ctypes.c_ushort),("filter",ctypes.POINTER(Insn))]
def status(name):
    return next(s.split(":",1)[1].strip() for s in Path("/proc/self/status").read_text().splitlines() if s.startswith(name+":"))
def checked(v,msg):
    if not v:raise RuntimeError(msg)
def install():
    checked(platform.machine()=="x86_64" and ctypes.sizeof(ctypes.c_void_p)==8,"x86_64 ABI only")
    prior=int(status("Seccomp_filters"))
    # Linux classic BPF: load W absolute, jump EQ/JSET, RET K.
    # seccomp_data nr=0, arch=4, argv[0] low word=16 (little endian x86_64).
    # Bad architecture/x32 syscalls fail closed. Native thread clone has
    # CLONE_THREAD; kernel enforces required VM/SIGHAND semantics.
    LD=0x20; EQ=0x15; JS=0x45; RET=0x06
    KILL=0x80000000; ALLOW=0x7fff0000; ERR=0x00050000
    rows=[(LD,0,0,4),(EQ,1,0,0xc000003e),(RET,0,0,KILL),
          (LD,0,0,0),(JS,0,1,0x40000000),(RET,0,0,KILL)]
    for nr in (57,58,59,322): # fork, vfork, execve, execveat
        rows.extend([(EQ,0,1,nr),(RET,0,0,ERR|errno.EPERM)])
    # glibc's clone3 thread creation must fall back to clone.
    rows.extend([(EQ,0,1,435),(RET,0,0,ERR|errno.ENOSYS)])
    rows.extend([(EQ,0,3,56),(LD,0,0,16),(JS,1,0,0x00010000),
                 (RET,0,0,ERR|errno.EPERM),(RET,0,0,ALLOW)])
    filters=(Insn*len(rows))(*(Insn(*r) for r in rows))
    p=Program(len(rows),filters)
    # No root/CAP_SYS_ADMIN needed, monotonic additive kernel filter.
    checked(C.prctl(38,1,0,0,0)==0,"PR_SET_NO_NEW_PRIVS failed")
    if C.prctl(22,2,ctypes.addressof(p),0,0)!=0:
        raise OSError(ctypes.get_errno(),"PR_SET_SECCOMP failed")
    checked(status("NoNewPrivs")=="1" and int(status("Seccomp_filters"))==prior+1,"filter installation unproved")
    return prior+1


"""Inert distinct IBM Ollama registry transport, exact same expected GGUF bytes.
No inference, no tool authority, no authentication, no wildcard redirects."""
import urllib.request,urllib.error,urllib.parse,ssl,hashlib,os,json,re,stat,pathlib,http.client
REG='registry.ollama.ai'
R2='dd20bb891979d25aebc8bec07b2b3bbc.r2.cloudflarestorage.com'
REPO='ibm/granite4.2'
TAG='3b-q4_K_M'
NAME='granite-4.2-3b-Q4_K_M.gguf'
SIZE=2244011552
SHA='e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5'
CAP=3758096384
MANIFEST_SHA='7a65e6414ad66ecf95515ba9292530a168d6f97860044ada11809795dca5bdde'
LICENSE_SHA='58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd'
LICENSE_SIZE=11357
class TransferHold(RuntimeError):
    def __init__(self,code,trace):
        super().__init__(code);self.trace=dict(trace)
def exact_url(url,path,digest=None):
    try:
        u=urllib.parse.urlsplit(url)
        if u.scheme!='https' or u.port not in (None,443) or u.username is not None or u.password is not None or u.fragment:return None
    except ValueError:return None
    if u.hostname==REG and u.path==path and not u.query:return 'REGISTRY'
    # Only the historical precise storage account, exact digest path, HTTPS.
    # Presigned query retained solely by transport, never printed.
    if digest and u.hostname==R2 and u.path=='/ollama/docker/registry/v2/blobs/sha256/'+digest[:2]+'/'+digest+'/data' and 0<len(u.query)<=8192:return 'R2'
    return None
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
def opener():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()),NoRedirect())
def opened(path,digest,trace,accept):
    url='https://'+REG+path;op=opener()
    for i in range(4):
        host=exact_url(url,path,digest)
        if host is None:raise TransferHold('REDIRECT_SCOPE',trace)
        trace['host']=host;trace['redirects']=i
        req=urllib.request.Request(url,headers={'Accept':accept,'Accept-Encoding':'identity','User-Agent':'BobSyntheticResearch/0.73'})
        try:
            r=op.open(req,timeout=60)
            trace['http_status']=r.status
            if r.status!=200 or r.headers.get('Content-Encoding','identity')!='identity':
                r.close();raise TransferHold('HTTP_STATUS_OR_ENCODING',trace)
            return r
        except urllib.error.HTTPError as e:
            trace['http_status']=e.code
            try:
                if e.code not in (301,302,303,307,308):raise TransferHold('HTTP_ERROR',trace)
                location=e.headers.get('Location')
                if not location or i==3:raise TransferHold('REDIRECT_COUNT_OR_LOCATION',trace)
                url=urllib.parse.urljoin(url,location)
            finally:e.close()
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            raise TransferHold('OPEN_TRANSPORT',trace) from None
    raise TransferHold('REDIRECT_COUNT_OR_LOCATION',trace)
def read_small(path,digest,cap,trace,accept):
    with opened(path,digest,trace,accept) as r:
        try:b=r.read(cap+1)
        except (OSError,TimeoutError,http.client.HTTPException):raise TransferHold('SMALL_READ_TRANSPORT',trace) from None
    trace['bytes']=len(b)
    if len(b)>cap:raise TransferHold('SMALL_SIZE_BOUND',trace)
    return b
def parse_manifest(raw):
    # Tag is mutable; require exact previously measured full manifest SHA and immutable model
    # bytes. No unapproved layer (adapter/projector) may enter inference.
    h=hashlib.sha256(raw).hexdigest()
    if h!=MANIFEST_SHA:raise RuntimeError('manifest exact catalog prefix')
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise RuntimeError('manifest duplicate key')
            d[k]=v
        return d
    obj=json.loads(raw,object_pairs_hook=pairs)
    if obj.get('schemaVersion')!=2 or obj.get('mediaType')!='application/vnd.docker.distribution.manifest.v2+json':raise RuntimeError('manifest media type')
    layers=obj.get('layers')
    if not isinstance(layers,list) or not 1<=len(layers)<=16:raise RuntimeError('manifest layers')
    for l in layers:
        if not isinstance(l,dict) or not re.fullmatch(r'sha256:[0-9a-f]{64}',str(l.get('digest',''))) or type(l.get('size')) is not int or l['size']<0:raise RuntimeError('manifest layer fields')
    models=[l for l in layers if l.get('mediaType')=='application/vnd.ollama.image.model']
    licenses=[l for l in layers if l.get('mediaType')=='application/vnd.ollama.image.license']
    if len(models)!=1 or models[0]['digest']!='sha256:'+SHA or models[0]['size']!=SIZE:raise RuntimeError('manifest exact model')
    if len(licenses)!=1 or licenses[0]['digest'][7:]!=LICENSE_SHA or licenses[0]['size']!=LICENSE_SIZE:raise RuntimeError('manifest exact license')
    if any(l.get('mediaType') not in ('application/vnd.ollama.image.model','application/vnd.ollama.image.license','application/vnd.ollama.image.params','application/vnd.ollama.image.template','application/vnd.ollama.image.system') for l in layers):raise RuntimeError('manifest unexpected layer')
    return {'manifest_sha256':h,'manifest_bytes':len(raw),'model_sha256':SHA,'model_bytes':SIZE,'license_sha256':licenses[0]['digest'][7:],'license_bytes':licenses[0]['size'],'layer_types':[l['mediaType'] for l in layers]}
def metadata_preflight():
    trace={'host':None,'redirects':0,'http_status':None,'bytes':0,'phase':'MANIFEST'}
    raw=read_small('/v2/'+REPO+'/manifests/'+TAG,None,65536,trace,'application/vnd.docker.distribution.manifest.v2+json')
    proof=parse_manifest(raw);trace={'host':None,'redirects':0,'http_status':None,'bytes':0,'phase':'LICENSE'}
    digest=proof['license_sha256']
    lic=read_small('/v2/'+REPO+'/blobs/sha256:'+digest,digest,65536,trace,'application/octet-stream')
    if len(lic)!=proof['license_bytes'] or hashlib.sha256(lic).hexdigest()!=digest or b'Apache License' not in lic or b'Version 2.0' not in lic:raise RuntimeError('registry license exact bytes')
    proof.update(distribution='ibm/granite4.2:3b-q4_K_M',license='Apache-2.0',immutable_model_digest=SHA)
    return proof
def transfer(output,events,v):
    trace={'host':None,'redirects':0,'http_status':None,'bytes':0,'phase':'MODEL_OPEN'}
    final=output/NAME;part=output/(NAME+'.part')
    if final.exists() or part.exists():raise RuntimeError('fresh destination only')
    dig=hashlib.sha256();count=0
    fd=os.open(part,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        with os.fdopen(fd,'wb') as out,opened('/v2/'+REPO+'/blobs/sha256:'+SHA,SHA,trace,'application/octet-stream') as r:
            length=r.headers.get('Content-Length')
            if length is not None and (not length.isdecimal() or int(length)!=SIZE):raise TransferHold('MODEL_LENGTH_HEADER',trace)
            trace['phase']='MODEL_READ'
            while True:
                try:b=r.read(min(1024**2,SIZE-count+1))
                except (OSError,TimeoutError,urllib.error.URLError,http.client.HTTPException):raise TransferHold('MODEL_READ_TRANSPORT',trace) from None
                if not b:break
                count+=len(b);trace['bytes']=count
                if count>SIZE:raise TransferHold('MODEL_SIZE_BOUND',trace)
                try:out.write(b);dig.update(b)
                except OSError:raise TransferHold('MODEL_WRITE',trace) from None
            trace['phase']='MODEL_FSYNC'
            try:out.flush();os.fsync(out.fileno())
            except OSError:raise TransferHold('MODEL_FSYNC',trace) from None
        if count!=SIZE or dig.hexdigest()!=SHA:raise TransferHold('MODEL_SHA_SIZE',trace)
        if not all(x==0 for x in events().values()) or int(v('memory.peak'))>CAP:raise TransferHold('MODEL_MEMORY',trace)
        part.chmod(0o444);os.link(part,final);part.unlink()
        if final.stat().st_nlink!=1:raise RuntimeError('unexpected link count')
        return trace
    finally:
        if part.exists():part.unlink()

def gate():
    need(os.environ.get("REVIEWED_GRANITE_ACQUISITION_073")=="yes","explicit acquisition review missing")
    need(os.getpid()==1 and os.getuid()==os.geteuid()!=0,"nonroot private PID")
    c=pathlib.Path("/sys/fs/cgroup");v=lambda k:(c/k).read_text().strip()
    need(v("memory.max")==str(CAP) and v("memory.swap.max")=="0" and v("memory.oom.group")=="0","hard cap")
    need(os.statvfs("/").f_flag & os.ST_RDONLY and os.statvfs(c).f_flag & os.ST_RDONLY,"read-only root/cgroup")
    status=dict(s.split(":",1) for s in pathlib.Path("/proc/self/status").read_text().splitlines() if ":" in s)
    need(int(status["CapEff"].strip(),16)==0 and status["NoNewPrivs"].strip()=="1","no privileges")
    need(not pathlib.Path("/var/run/docker.sock").exists(),"no Docker socket")
    out=pathlib.Path("/acquire");st=out.stat()
    need(out.is_dir() and not out.is_symlink() and st.st_uid==os.getuid() and stat.S_IMODE(st.st_mode)==0o700,"dedicated private output")
    events=lambda:{k:int(x) for k,x in (s.split() for s in v("memory.events").splitlines())}
    need(all(x==0 for x in events().values()),"preexisting memory events")
    return out,events,v

# Combined with exact prior single_pid.py; no model argument or path.
import base64,csv,hashlib,importlib.metadata,inspect,io,json,os,re,socket,stat,struct,sys,zipfile
from pathlib import Path
CG=Path('/sys/fs/cgroup')
CAP=3758096384
NAME='granite-4.2-3b-Q4_K_M.gguf'
SIZE=2244011552
SHA='e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5'
MILESTONE='ACQUIRE_RUNTIME'
def need(v,m):
    if not v:raise RuntimeError(m)
def cv(n):return (CG/n).read_text().strip()
def snapshot():
    e={k:int(v) for k,v in (x.split() for x in cv('memory.events').splitlines())}
    need(set(e)=={'high','low','max','oom','oom_group_kill','oom_kill','sock_throttled'} and all(v==0 for v in e.values()),'memory events')
    peak=int(cv('memory.peak'));need(peak<=CAP,'peak')
    need({int(x) for x in cv('cgroup.procs').split()}=={1},'sole PID')
    return {'events':e,'peak':peak,'cap':CAP,'swap':0,'group':0,'pid':1,'filters':int(status('Seccomp_filters'))}
def start(phase,nonce):
    need(os.getpid()==1 and os.getuid()==os.geteuid()!=0,'nonroot PID1')
    need(Path('/proc/self/cgroup').read_text().strip()=='0::/','private cgroup')
    need(cv('memory.max')==str(CAP) and cv('memory.swap.max')=='0' and cv('memory.oom.group')=='0' and cv('pids.max')=='64','hard cap')
    need(os.statvfs('/').f_flag & os.ST_RDONLY and os.statvfs(CG).f_flag & os.ST_RDONLY,'readonly')
    need(int(status('CapEff'),16)==0 and status('NoNewPrivs')=='1' and not Path('/var/run/docker.sock').exists(),'privileges')
    if phase=='offline':
        need(set(p.name for p in Path('/sys/class/net').iterdir())=={'lo'},'network')
        with socket.socket() as s:
            s.settimeout(1);need(s.connect_ex(('192.0.2.1',443)) in (101,113),'network route')
    else:
        need(phase=='acquire' and os.environ.get('REVIEWED_GRANITE_ACQUISITION_073')=='yes','acquisition gate')
    install()
    emit({'phase':'READY','stage':phase,'nonce':nonce,**snapshot()})
    need(sys.stdin.buffer.readline(64)==('START '+nonce+'\n').encode(),'start permit')
def emit(o):
    b=json.dumps(o,separators=(',',':'),sort_keys=True)
    need(len(b.encode())<=131072,'bounded output');print(b,flush=True)

def action(stage):
    global MILESTONE
    need(stage=='acquire','registry stage only')
    MILESTONE='OLLAMA_METADATA'
    proof=metadata_preflight()
    MILESTONE='OLLAMA_TRANSFER'
    output,events,v=gate();trace=transfer(output,events,v)
    return {'sha256':SHA,'bytes':SIZE,'artifact':NAME,'publisher':proof,'transport':trace}
def main():
    stage,nonce=sys.argv[1:];need(stage=='acquire' and re.fullmatch('[a-f0-9]{32}',nonce),'stage/nonce')
    start(stage,nonce)
    try: result=action(stage)
    except TransferHold as x:
        emit({'phase':'HOLD','stage':stage,'milestone':MILESTONE,'guard_code':'REGISTRY_TRANSPORT','error_type':'TransferHold','transport_code':x.args[0],'transport':x.trace});os._exit(42)
    except Exception as x:
        emit({'phase':'HOLD','stage':stage,'milestone':MILESTONE,'guard_code':guard_code(x),'error_type':type(x).__name__});os._exit(42)
    emit({'phase':'CANDIDATE','stage':stage,'nonce':nonce,'proof':result,**snapshot()})
    need(sys.stdin.buffer.readline(64)==('ACK '+nonce+'\n').encode(),'missing exact ACK')
    os._exit(0)

GUARD_CODES={'PR_SET_NO_NEW_PRIVS failed': 'G001', 'acquisition gate': 'G002', 'bounded output': 'G003', 'dedicated private output': 'G004', 'explicit acquisition review missing': 'G005', 'filter installation unproved': 'G006', 'fresh destination only': 'G007', 'hard cap': 'G008', 'manifest duplicate key': 'G009', 'manifest exact catalog prefix': 'G010', 'manifest exact license': 'G011', 'manifest exact model': 'G012', 'manifest layer fields': 'G013', 'manifest layers': 'G014', 'manifest media type': 'G015', 'manifest unexpected layer': 'G016', 'memory events': 'G017', 'missing exact ACK': 'G018', 'network': 'G019', 'network route': 'G020', 'no Docker socket': 'G021', 'no privileges': 'G022', 'nonroot PID1': 'G023', 'nonroot private PID': 'G024', 'peak': 'G025', 'preexisting memory events': 'G026', 'private cgroup': 'G027', 'privileges': 'G028', 'read-only root/cgroup': 'G029', 'readonly': 'G030', 'registry license exact bytes': 'G031', 'registry stage only': 'G032', 'sole PID': 'G033', 'stage/nonce': 'G034', 'start permit': 'G035', 'unexpected link count': 'G036', 'x86_64 ABI only': 'G037'}
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
if __name__=='__main__':main()
