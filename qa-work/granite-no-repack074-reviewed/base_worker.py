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
    else:raise RuntimeError('offline only')
    install()
    emit({'phase':'READY','stage':phase,'nonce':nonce,**snapshot()})
    need(sys.stdin.buffer.readline(64)==('START '+nonce+'\n').encode(),'start permit')
def emit(o):
    b=json.dumps(o,separators=(',',':'),sort_keys=True)
    need(len(b.encode())<=131072,'bounded output');print(b,flush=True)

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

"""Nonexecuting exact base image ABI/copyright inventory only."""
import hashlib,json,os,re,struct
from pathlib import Path
PACKAGES={'ld-linux-x86-64.so.2':'libc6','libc.so.6':'libc6','libm.so.6':'libc6','libgcc_s.so.1':'libgcc-s1','libstdc++.so.6':'libstdc++6','libgomp.so.1':'libgomp1','libssl.so.3':'libssl3','libcrypto.so.3':'libssl3','libz.so.1':'zlib1g','libzstd.so.1':'libzstd1','libdl.so.2':'libc6','libpthread.so.0':'libc6','librt.so.1':'libc6'}
def defs(path):
    def need2(x):
        if not x:raise RuntimeError('invalid base ELF bounds')
    size=path.stat().st_size
    with path.open('rb') as f:
        def read(off,n):
            need2(0<=off<=size and 0<=n<=16*1024**2 and off+n<=size);f.seek(off);x=f.read(n);need2(len(x)==n);return x
        h=read(0,64);need2(h[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',h,18)[0]==62)
        phoff=struct.unpack_from('<Q',h,32)[0];esz,num=struct.unpack_from('<HH',h,54);need2(esz==56 and 0<num<=128)
        ph=read(phoff,esz*num);rows=[struct.unpack_from('<IIQQQQQQ',ph,i*esz) for i in range(num)]
        def va(v,n):
            maps=[r for r in rows if r[0]==1 and r[3]<=v and v+n<=r[3]+r[5]]
            need2(len(maps)==1);return read(maps[0][2]+v-maps[0][3],n)
        dyn=[r for r in rows if r[0]==2];need2(len(dyn)==1)
        raw=read(dyn[0][2],dyn[0][5]);need2(len(raw)%16==0)
        tags={}
        for i in range(0,len(raw),16):
            k,v=struct.unpack_from('<qQ',raw,i)
            if not k:break
            tags.setdefault(k,[]).append(v)
        one=lambda t:tags[t][0] if len(tags.get(t,[]))==1 else None
        a,b=one(5),one(10);need2(a is not None and b is not None);strings=va(a,b)
        def st(i):
            need2(0<=i<len(strings) and b'\0' in strings[i:]);s=strings[i:].split(b'\0',1)[0].decode('ascii');need2(bool(re.fullmatch(r'[A-Za-z0-9._+-]{1,150}',s)));return s
        needed=[st(v) for v in tags.get(1,[])]
        soname=one(14);need2(soname is not None);soname=st(soname)
        addr,count=one(0x6ffffffc),one(0x6ffffffd)
        if addr is None and count is None:return needed,soname,[]
        need2(addr is not None and count is not None and 0<count<=256)
        versions=[]
        for i in range(count):
            ver,flags,ndx,cnt,hashv,aux,nxt=struct.unpack('<HHHHIII',va(addr,20))
            need2(ver==1 and 0<cnt<=32 and aux>=20);vname,_=struct.unpack('<II',va(addr+aux,8));versions.append(st(vname))
            need2((i+1==count and nxt==0) or (i+1<count and nxt>=20));addr+=nxt
        return needed,soname,sorted(set(versions))
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dpkg():
    records={}
    for para in Path('/var/lib/dpkg/status').read_text().split('\n\n'):
        fields=dict(x.split(': ',1) for x in para.splitlines() if ': ' in x and not x.startswith((' ','\t')))
        name=fields.get('Package')
        if name in set(PACKAGES.values()) and fields.get('Architecture')=='amd64' and fields.get('Status')=='install ok installed':
            records[name]=fields.get('Version')
    return records
def inventory(req):
    records=dpkg();out={};required={k:set(v) for k,v in req.items()}
    pending=list(sorted(req));seen=set()
    while pending:
        lib=pending.pop(0)
        if lib in seen:continue
        seen.add(lib)
        # Exact set only. No path argument from model or user.
        if lib not in PACKAGES:
            out[lib]={'present':False,'reason':'unreviewed_transitive_dependency'};continue
        candidates=[Path('/lib/x86_64-linux-gnu')/lib,Path('/usr/lib/x86_64-linux-gnu')/lib]
        if lib=='ld-linux-x86-64.so.2':candidates.insert(0,Path('/lib64')/lib)
        paths={x.resolve() for x in candidates if x.is_file()}
        if len(paths)!=1:
            out[lib]={'present':False,'reason':'absent_or_ambiguous'};continue
        path=next(iter(paths))
        if not path.is_relative_to('/usr/lib') and not path.is_relative_to('/lib'):
            out[lib]={'present':False,'reason':'outside_base_libs'};continue
        needed,soname,versions=defs(path)
        with path.open('rb') as f:actual=elf_audit(f,path.stat().st_size)
        if actual['needed']!=needed:raise RuntimeError('base ELF parsers disagree')
        for dep,vs in actual['versions']:required.setdefault(dep,set()).update(vs)
        doc=(Path('/usr/share/doc')/PACKAGES[lib]/'copyright').resolve()
        copyright_sha=None
        if doc.is_relative_to('/usr/share/doc') and doc.is_file() and 0<doc.stat().st_size<=1024**2:copyright_sha=digest(doc)
        row={'present':True,'sha256':digest(path),'bytes':path.stat().st_size,'soname':soname,'required_missing':[],'needed':needed,'provided_versions':versions,'package':PACKAGES[lib],'package_version':records.get(PACKAGES[lib]),'copyright_sha256':copyright_sha}
        out[lib]=row;pending.extend(x for x in needed if x not in seen)
    for n,r in out.items():
        if r['present']:r['required_missing']=sorted(required.get(n,set())-set(r['provided_versions']))
    complete=all(x['present'] and x['soname']==n and not x['required_missing'] and x['package_version'] and x['copyright_sha256'] for n,x in out.items())
    return {'libraries':out,'required':{k:sorted(v) for k,v in required.items()},'complete':complete,'base_glibc':os.confstr('CS_GNU_LIBC_VERSION'),'license_closure':False,'native_executed':False}

REQ={'ld-linux-x86-64.so.2': ['GLIBC_2.3'], 'libc.so.6': ['GLIBC_2.10', 'GLIBC_2.14', 'GLIBC_2.15', 'GLIBC_2.16', 'GLIBC_2.17', 'GLIBC_2.2.5', 'GLIBC_2.29', 'GLIBC_2.3', 'GLIBC_2.3.2', 'GLIBC_2.3.4', 'GLIBC_2.32', 'GLIBC_2.33', 'GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.7', 'GLIBC_2.9'], 'libcrypto.so.3': ['OPENSSL_3.0.0'], 'libgcc_s.so.1': ['GCC_3.0', 'GCC_3.4'], 'libgomp.so.1': ['GOMP_1.0', 'GOMP_4.0', 'GOMP_4.5', 'OMP_1.0'], 'libm.so.6': ['GLIBC_2.2.5', 'GLIBC_2.27', 'GLIBC_2.29'], 'libssl.so.3': ['OPENSSL_3.0.0'], 'libstdc++.so.6': ['CXXABI_1.3', 'CXXABI_1.3.11', 'CXXABI_1.3.13', 'CXXABI_1.3.2', 'CXXABI_1.3.3', 'CXXABI_1.3.5', 'CXXABI_1.3.7', 'CXXABI_1.3.9', 'GLIBCXX_3.4', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.17', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.25', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.9']}

def main():
    stage,nonce=sys.argv[1:];need(stage=='offline' and re.fullmatch('[a-f0-9]{32}',nonce),'stage/nonce')
    start(stage,nonce)
    try: result=inventory(REQ)
    except Exception as x:
        emit({'phase':'HOLD','error_type':type(x).__name__});os._exit(42)
    emit({'phase':'CANDIDATE','stage':stage,'nonce':nonce,'proof':result,**snapshot()})
    need(sys.stdin.buffer.readline(64)==('ACK '+nonce+'\n').encode(),'missing exact ACK')
    os._exit(0)
if __name__=='__main__':main()
