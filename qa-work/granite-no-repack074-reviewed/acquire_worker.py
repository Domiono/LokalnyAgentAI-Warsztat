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

"""Research-only source proposal. No execution before separate root approval,
actual synthetic cold-charge PASS and actual fresh isolated acquisition gate.
"""
import hashlib,os,pathlib,ssl,stat,sys,urllib.request,urllib.parse
CAP=3758096384
TARGETS={
"runtime":("llama-b13368-bin-ubuntu-x64.tar.gz",
"https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-ubuntu-x64.tar.gz",
24501903,"20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83",
frozenset({"github.com","release-assets.githubusercontent.com"}))
}
def need(v,what):
    if not v:raise RuntimeError(what)
def allowed(url,hosts):
    u=urllib.parse.urlsplit(url)
    return u.scheme=="https" and u.hostname in hosts and u.port in (None,443) and u.username is None and u.password is None and not u.fragment
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,hosts):super().__init__();self.hosts=hosts;self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        need(self.count<=3 and allowed(newurl,self.hosts),"unreviewed or excessive redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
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
def run(which):
    output,events,v=gate();name,url,size,expected,hosts=TARGETS[which]
    need(allowed(url,hosts),"unreviewed URL")
    final=output/name;part=output/(name+".part")
    need(not final.exists() and not part.exists(),"fresh destination only")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()),Redirect(hosts))
    req=urllib.request.Request(url,headers={"Accept-Encoding":"identity","User-Agent":"BobSyntheticResearch/0.73"})
    dig=hashlib.sha256();count=0
    fd=os.open(part,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        # Never log exception strings containing signed URLs; host sees fixed rejection.
        with os.fdopen(fd,"wb") as out:
            try:
                with opener.open(req,timeout=30) as r:
                    need(r.status==200 and allowed(r.geturl(),hosts),"unreviewed response")
                    length=r.headers.get("Content-Length")
                    need(length is None or int(length)==size,"response size")
                    need(r.headers.get("Content-Encoding","identity")=="identity","unexpected encoding")
                    while True:
                        b=r.read(min(1024**2,size-count+1))
                        if not b:break
                        count+=len(b);need(count<=size,"artifact exceeded bound");out.write(b);dig.update(b)
                out.flush();os.fsync(out.fileno())
            except Exception:
                raise RuntimeError("exact artifact transfer failed; do not retry") from None
        need(count==size and dig.hexdigest()==expected,"artifact SHA/size mismatch")
        need(all(x==0 for x in events().values()) and int(v("memory.peak"))<=CAP,"memory bound/events")
        part.chmod(0o444);os.link(part,final);part.unlink()
        need(final.stat().st_nlink==1,"unexpected link count")
        print("PASS exact pinned public artifact",which,count,expected,flush=True)
    finally:
        if part.exists():part.unlink()

# Combined with exact prior single_pid.py; no model argument or path.
import base64,csv,hashlib,importlib.metadata,inspect,io,json,os,re,socket,stat,struct,sys,zipfile
from pathlib import Path
CG=Path('/sys/fs/cgroup')
CAP=3758096384
NAME='llama-b13368-bin-ubuntu-x64.tar.gz'
SIZE=24501903
SHA='20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83'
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
def exact_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
"""Offline inspection, never executes archive files or trusts names as license closure."""
import hashlib,io,os,re,posixpath,struct,tarfile
from pathlib import Path
SERVER='83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006'
MIT='94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d'
def safe(n):
    return bool(re.fullmatch(r'[A-Za-z0-9._+/-]{1,250}',n)) and not n.startswith('/') and all(x not in ('','.','..') for x in n.split('/'))
def canonical(n):
    while n.startswith('./'):n=n[2:]
    return n.rstrip('/')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def elf_audit(f,length):
    def read(o,n):
        need(type(o) is int and o>=0 and 0<=n<=16*1024**2 and o+n<=length,'elf bounds')
        f.seek(o);b=f.read(n);need(len(b)==n,'elf exact read');return b
    h=read(0,64)
    need(h[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',h,18)[0]==62,'elf architecture')
    off=struct.unpack_from('<Q',h,32)[0];esz,num=struct.unpack_from('<HH',h,54)
    need(esz==56 and 0<num<=128,'elf phdr')
    data=read(off,esz*num);rows=[struct.unpack_from('<IIQQQQQQ',data,i*esz) for i in range(num)]
    def va(addr,n):
        maps=[x for x in rows if x[0]==1 and x[3]<=addr and addr+n<=x[3]+x[5]]
        need(len(maps)==1,'elf vaddr');return read(maps[0][2]+addr-maps[0][3],n)
    dyn=[x for x in rows if x[0]==2];inter=[x for x in rows if x[0]==3]
    need(len(dyn)<=1 and len(inter)<=1,'elf unique program')
    interpreter=None
    if inter:
        raw=read(inter[0][2],inter[0][5]);need(0<len(raw)<=250 and raw.endswith(b'\0'),'elf interpreter')
        interpreter=raw[:-1].decode('ascii');need(interpreter=='/lib64/ld-linux-x86-64.so.2','elf interp path')
    if not dyn:return {'needed':[],'runpath':[],'soname':None,'versions':[],'interpreter':interpreter,'dynamic':False}
    raw=read(dyn[0][2],dyn[0][5]);need(len(raw)%16==0 and len(raw)<=1024**2,'elf dynamic table')
    tags={}
    for i in range(0,len(raw),16):
        t,v=struct.unpack_from('<qQ',raw,i)
        if t==0:break
        tags.setdefault(t,[]).append(v)
    need(len(tags.get(5,[]))==len(tags.get(10,[]))==1,'elf strings')
    strings=va(tags[5][0],tags[10][0])
    def st(i):
        need(i<len(strings) and b'\0' in strings[i:],'elf string index')
        s=strings[i:].split(b'\0',1)[0].decode('ascii')
        need(len(s)<=250 and bool(re.fullmatch(r'[A-Za-z0-9_.$+/:{}-]+',s)),'elf string shape');return s
    def names(t):return [st(x) for x in tags.get(t,[])]
    sn=names(14);need(len(sn)<=1,'elf soname')
    needed=names(1);need(all('/' not in x for x in needed),'elf dependency name')
    versions=[]
    if 0x6ffffffe in tags or 0x6fffffff in tags:
        need(len(tags.get(0x6ffffffe,[]))==len(tags.get(0x6fffffff,[]))==1,'elf version table')
        addr=tags[0x6ffffffe][0];count=tags[0x6fffffff][0];need(0<count<=128,'elf version count')
        for k in range(count):
            ver,cnt,filename,aux,nxt=struct.unpack('<HHIII',va(addr,16))
            need(ver==1 and 0<cnt<=256 and aux>=16,'elf verneed')
            loc=addr+aux;vs=[]
            for j in range(cnt):
                _,_,_,name,step=struct.unpack('<IHHII',va(loc,16));vs.append(st(name))
                need((j+1==cnt and step==0) or (j+1<cnt and step>=16),'elf vernaux chain')
                loc+=step
            versions.append([st(filename),vs])
            need((k+1==count and nxt==0) or (k+1<count and nxt>=16),'elf verneed chain');addr+=nxt
    return {'needed':needed,'runpath':names(15)+names(29),'soname':sn[0] if sn else None,'versions':versions,'interpreter':interpreter,'dynamic':True}
def tar_inventory(path,strict=True):
    global MILESTONE
    MILESTONE='ARCHIVE_HASH'
    if strict:need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and path.stat().st_size==SIZE and sha(path)==SHA,'archive exact')
    MILESTONE='TAR_INVENTORY'
    members={};rows=[];native=[];licenses=[];total=0
    with tarfile.open(path,'r|gz') as t:
        for m in t:
            n=canonical(m.name)
            if n=='' and m.isdir():continue
            need(safe(n) and n not in members and len(members)<512,'member name/count')
            need(m.isfile() or m.isdir() or m.issym() or m.islnk(),'member type')
            need(not m.mode&0o7000 and not m.sparse,'special member mode')
            need(m.size>=0 and m.size<=300*1024**2,'member size')
            total+=m.size;need(total<=400*1024**2,'expanded size')
            members[n]=m;row={'path':n,'bytes':m.size,'mode':oct(m.mode&0o777)}
            if m.isfile():
                MILESTONE='MEMBER_HASH'
                f=t.extractfile(m);need(f is not None,'member stream')
                # One bounded file at a time; no arbitrary archive extraction, no execution.
                import tempfile
                with tempfile.TemporaryFile(dir='/work' if strict else None) as tmp:
                    count=0;d=hashlib.sha256()
                    while True:
                        b=f.read(1024**2)
                        if not b:break
                        count+=len(b);need(count<=m.size,'member overflow');d.update(b);tmp.write(b)
                    need(count==m.size,'member short')
                    row.update(type='file',sha256=d.hexdigest());tmp.seek(0)
                    if tmp.read(4)==b'\x7fELF':
                        MILESTONE='ELF'
                        native.append({'path':n,'sha256':row['sha256'],**elf_audit(tmp,count)})
                if re.search(r'(?i)(?:^|/)(license[^/]*|notice[^/]*|copying[^/]*|copyright[^/]*)$',n) or '/licenses/' in n.lower():
                    licenses.append({'path':n,'bytes':count,'sha256':row['sha256'],'matches_pinned_mit':row['sha256']==MIT})
            elif m.isdir():row['type']='directory'
            else:
                MILESTONE='LINK_SCOPE'
                target=m.linkname
                need(not target.startswith('/') and bool(re.fullmatch(r'[A-Za-z0-9._+/-]{1,250}',target)),'link name')
                resolved=posixpath.normpath(posixpath.join(posixpath.dirname(n),target) if m.issym() else canonical(target))
                need(safe(resolved),'link escapes archive');row.update(type='symlink' if m.issym() else 'hardlink',target=resolved)
            rows.append(row)
    MILESTONE='LINK_SCOPE'
    by={r['path']:r for r in rows}
    need(len({n.casefold() for n in by})==len(by),'case collision')
    for n,r in by.items():
        parent=posixpath.dirname(n)
        while parent:
            need(parent not in by or by[parent]['type']=='directory','member under non-directory')
            parent=posixpath.dirname(parent)
        if 'target' in r:
            x=r['target'];seen={n}
            while x in by and 'target' in by[x]:
                need(x not in seen,'link cycle');seen.add(x);x=by[x]['target']
            need(x in by and by[x]['type']=='file','link target missing/nonfile')
    MILESTONE='SERVER_SHA'
    servers=[r for r in native if r['path'].split('/')[-1]=='llama-server']
    if strict:need(len(servers)==1 and servers[0]['sha256']==SERVER,'server hash')
    return {'archive_sha256':sha(path),'server_sha256':servers[0]['sha256'] if len(servers)==1 else None,'members':rows,'native':native,'license_candidates':licenses,'unpacked_bytes':total,'base_glibc':os.confstr('CS_GNU_LIBC_VERSION'),'executed':False,'license_closure':False,'abi_closure':False}

def action(stage):
    global MILESTONE
    if stage=='acquire':
        MILESTONE='ACQUIRE_RUNTIME'
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):run('runtime')
        return {'sha256':SHA,'bytes':SIZE,'artifact':NAME}
    return tar_inventory(Path('/input')/NAME)
GUARD_CODES={'PR_SET_NO_NEW_PRIVS failed': 'G001', 'acquisition gate': 'G002', 'archive exact': 'G003', 'artifact SHA/size mismatch': 'G004', 'artifact exceeded bound': 'G005', 'bounded output': 'G006', 'case collision': 'G007', 'dedicated private output': 'G008', 'elf architecture': 'G009', 'elf bounds': 'G010', 'elf dependency name': 'G011', 'elf dynamic table': 'G012', 'elf exact read': 'G013', 'elf interp path': 'G014', 'elf interpreter': 'G015', 'elf phdr': 'G016', 'elf soname': 'G017', 'elf string index': 'G018', 'elf string shape': 'G019', 'elf strings': 'G020', 'elf unique program': 'G021', 'elf vaddr': 'G022', 'elf vernaux chain': 'G023', 'elf verneed': 'G024', 'elf verneed chain': 'G025', 'elf version count': 'G026', 'elf version table': 'G027', 'expanded size': 'G028', 'explicit acquisition review missing': 'G029', 'filter installation unproved': 'G030', 'fresh destination only': 'G031', 'hard cap': 'G032', 'link cycle': 'G033', 'link escapes archive': 'G034', 'link name': 'G035', 'link target missing/nonfile': 'G036', 'member name/count': 'G037', 'member overflow': 'G038', 'member short': 'G039', 'member size': 'G040', 'member stream': 'G041', 'member type': 'G042', 'member under non-directory': 'G043', 'memory bound/events': 'G044', 'memory events': 'G045', 'missing exact ACK': 'G046', 'network': 'G047', 'network route': 'G048', 'no Docker socket': 'G049', 'no privileges': 'G050', 'nonroot PID1': 'G051', 'nonroot private PID': 'G052', 'peak': 'G053', 'preexisting memory events': 'G054', 'private cgroup': 'G055', 'privileges': 'G056', 'read-only root/cgroup': 'G057', 'readonly': 'G058', 'response size': 'G059', 'server hash': 'G060', 'sole PID': 'G061', 'special member mode': 'G062', 'stage/nonce': 'G063', 'start permit': 'G064', 'unexpected encoding': 'G065', 'unexpected link count': 'G066', 'unreviewed URL': 'G067', 'unreviewed or excessive redirect': 'G068', 'unreviewed response': 'G069', 'x86_64 ABI only': 'G070'}
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
def main():
    stage,nonce=sys.argv[1:];need(stage in ('acquire','offline') and re.fullmatch('[a-f0-9]{32}',nonce),'stage/nonce')
    start(stage,nonce)
    try: result=action(stage)
    except Exception as x:
        emit({'phase':'HOLD','stage':stage,'milestone':MILESTONE,'guard_code':guard_code(x),'error_type':type(x).__name__});os._exit(42)
    emit({'phase':'CANDIDATE','stage':stage,'nonce':nonce,'proof':result,**snapshot()})
    need(sys.stdin.buffer.readline(64)==('ACK '+nonce+'\n').encode(),'missing exact ACK')
    os._exit(0)
if __name__=='__main__':main()
