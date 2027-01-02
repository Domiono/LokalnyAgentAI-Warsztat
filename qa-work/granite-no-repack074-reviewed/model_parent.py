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

# Exact prior filter shape, only leave execve/execveat available for direct initial exec.
def install_child():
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
    for nr in (57,58): # fork/vfork blocked; exec allowed for trusted direct initial executable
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

"""Trusted Python PID1 + one exact trusted initial child exec; no model."""
import json,os,socket,subprocess,sys,time,select
from pathlib import Path
CG=Path('/sys/fs/cgroup')
CAP=3758096384
NEG=96*1024**2
# Fixed numeric-only diagnostic schema; normal all-zero acceptance unchanged.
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
def cv(n):return (CG/n).read_text().strip()
MEMORY_HOLD_ACK=None
def memory_hold(observation,pids,scope):
    global MEMORY_HOLD_ACK
    MEMORY_HOLD_ACK=False
    # The existing trusted direct parent must not expose any generated text.
    # A bounded acknowledgement is diagnostic only; every path still raises P092.
    need(scope is not None and set(scope)=={'nonce','mode','stage','identity'},'memory observation scope')
    row={'phase':'MEMORY_HOLD','nonce':scope['nonce'],'mode':scope['mode'],'subphase':scope['stage'],'guard_code':'P092','memory_observation':observation,'events':observation['events'],'peak':observation['peak'],'cap':observation['cap'],'swap':observation['swap'],'group':observation['group'],'pids':pids,'parent_filters':int(status('Seccomp_filters')),'trusted_child_identity':scope['identity']}
    emit(row)
    # Do not let a dead/malformed host delay child cleanup. No GENERATE/REAP/FINAL
    # is accepted by this branch. Existing main finally reaps the owned child.
    try:
        fd=sys.stdin.fileno()
        if select.select([fd],[],[],5)[0]:
            MEMORY_HOLD_ACK=os.read(fd,64)==('HOLD_ACK '+scope['nonce']+'\n').encode()
    finally:raise RuntimeError('memory events')
def snap(ids,cap,negative=False,scope=None):
    try:o=diag_capture(cv)
    except (ValueError,OSError):raise RuntimeError('memory observation malformed') from None
    ev=o['events'];peak=o['peak'];actual=sorted(int(x) for x in cv('cgroup.procs').split())
    if negative:need(ev['oom']>=1 and ev['oom_kill']>=1,'actual OOM event absent')
    elif any(ev.values()):memory_hold(o,actual,scope)
    else:need(all(x==0 for x in ev.values()),'memory events')
    need(peak<=cap,'peak bound')
    need(set(actual)==set(ids),'exact PID set')
    if not negative:need(diag_zero_accept(o),'memory observation limits')
    return {'events':ev,'peak':peak,'cap':cap,'swap':0,'group':0,'pids':sorted(ids),'parent_filters':int(status('Seccomp_filters')),'memory_observation':o}
def emit(o):print(json.dumps(o,separators=(',',':'),sort_keys=True),flush=True)
def permit(word,nonce):
    need(sys.stdin.buffer.readline(64)==(word+' '+nonce+'\n').encode(),'host permit')
def child_send(p,w,nonce):
    p.stdin.write((w+' '+nonce+'\n').encode());p.stdin.flush()
def child_read(p,timeout):
    ready=select.select([p.stdout],[],[],timeout)[0];need(bool(ready),'child timeout')
    b=p.stdout.readline(4097);need(b.endswith(b'\n') and len(b)<=4096,'bounded child output')
    return json.loads(b)
PHASE='PARENT_START'
def child_identity(p,child,mode,nonce,prior=None):
    # Trusted same-UID direct parent verifies the actual image executable and
    # exact immutable argv; no external cross-UID proc-exe dereference.
    global PHASE
    PHASE='PARENT_CHILD_IDENTITY'
    need(p.poll() is None,'child live')
    cp=Path('/proc')/str(p.pid)
    start=lambda:(cp/'stat').read_text().rsplit(')',1)[1].split()[19]
    st=start();fd=os.pidfd_open(p.pid,0)
    try:
        fields=dict(x.split(':',1) for x in (cp/'status').read_text().splitlines() if ':' in x)
        need(int(fields['PPid'])==os.getpid() and fields['Uid'].split()==[str(os.getuid())]*4 and fields['NoNewPrivs'].strip()=='1' and int(fields['Seccomp_filters'])>=2,'same owner child')
        args=(cp/'cmdline').read_bytes().split(b'\0')
        need(args==[sys.executable.encode(),b'-I',b'-c',child.encode(),mode.encode(),nonce.encode(),b''],'exact child argv')
        pe=Path('/proc/self/exe').stat();ce=(cp/'exe').stat()
        need((pe.st_dev,pe.st_ino)==(ce.st_dev,ce.st_ino),'exact image executable identity')
        need(start()==st and not select.select([fd],[],[],0)[0] and p.poll() is None,'child identity stable')
        proof={'inner_pid':p.pid,'start_ticks':st,'exact_argv':True,'same_executable_inode':True}
        need(prior is None or prior==proof,'child identity changed')
        return proof
    finally:os.close(fd)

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


SIZE=24501903
SHA="20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83"
EXPECTED={'abi_closure': False, 'archive_sha256': '20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83', 'base_glibc': 'glibc 2.36', 'executed': False, 'license_candidates': [{'bytes': 1078, 'matches_pinned_mit': True, 'path': 'llama-b13368/LICENSE', 'sha256': '94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d'}], 'license_closure': False, 'members': [{'bytes': 0, 'mode': '0o755', 'path': 'llama-b13368', 'type': 'directory'}, {'bytes': 7415160, 'mode': '0o755', 'path': 'llama-b13368/libllama-common.so.1.2.0', 'sha256': 'fcd41f3e8ee487af654396bb28123ebb09bb2e3724187b12510f2eb995ad0ab4', 'type': 'file'}, {'bytes': 101744, 'mode': '0o755', 'path': 'llama-b13368/llama-mtmd-cli', 'sha256': '5d7bba71e815a971bc57db2f067069d5ae50dd3ff66ca1294c2443e6d328edb4', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libllama-common.so', 'target': 'llama-b13368/libllama-common.so.1', 'type': 'symlink'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libmtmd.so', 'target': 'llama-b13368/libmtmd.so.1', 'type': 'symlink'}, {'bytes': 1511224, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-alderlake.so', 'sha256': 'e11749d92e874070a0c894d0eac27cb0a24aaba79e844606fe369d9119b32a34', 'type': 'file'}, {'bytes': 8516224, 'mode': '0o755', 'path': 'llama-b13368/libllama-server-impl.so', 'sha256': '84da8ebaaa8967e452366da89032c6b95b60a2d5c9fa85bf184119fb17f0609a', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libggml-base.so', 'target': 'llama-b13368/libggml-base.so.1', 'type': 'symlink'}, {'bytes': 1450752, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-piledriver.so', 'sha256': '3a83046639132db64093f1fc489647d427f7c41c9b7c3dfd8e11f54ce847f095', 'type': 'file'}, {'bytes': 156776, 'mode': '0o755', 'path': 'llama-b13368/llama', 'sha256': '2cf559d62e3ef27fb6f198f3cfa3dad1fe01e7a9b135a643a88ea40e24284fc1', 'type': 'file'}, {'bytes': 51040, 'mode': '0o755', 'path': 'llama-b13368/libggml.so.1.3.0', 'sha256': 'cfe565e41d23150d9ca766e40f915d1d6e0d8c45bce154ca53a2028dd39c8583', 'type': 'file'}, {'bytes': 9868336, 'mode': '0o755', 'path': 'llama-b13368/llama-connect', 'sha256': 'd4c647c6315f018ff4c0d74dc7cae824b60d8c43234a10bdf42154b70c9a507a', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libllama.so.1', 'target': 'llama-b13368/libllama.so.1.2.0', 'type': 'symlink'}, {'bytes': 54360, 'mode': '0o755', 'path': 'llama-b13368/llama-results', 'sha256': 'b99b513c50a2044a1914d21c9b1c3c32386c4929b558905230d076f2d781d927', 'type': 'file'}, {'bytes': 1698400, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-zen4.so', 'sha256': 'fcb1eb0149f3f6c1b603ecfb9a6a504564c953ffb913e876805cbcce073854eb', 'type': 'file'}, {'bytes': 111704, 'mode': '0o755', 'path': 'llama-b13368/libllama-quantize-impl.so', 'sha256': '44a7093e9782c4bd5b0571f15c9f243d5615443e6af66e375dc384788145b30a', 'type': 'file'}, {'bytes': 15976, 'mode': '0o755', 'path': 'llama-b13368/llama-batched-bench', 'sha256': '3b70e62c5c5cf43c8c436622a845ad4b80c01837d6ba3a10c90e39b219bbd2ab', 'type': 'file'}, {'bytes': 16952, 'mode': '0o755', 'path': 'llama-b13368/llama-llava-cli', 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'type': 'file'}, {'bytes': 1603752, 'mode': '0o755', 'path': 'llama-b13368/llama-cli', 'sha256': '1d59f6415eb55a4ac3a6b5fa6686bffa415e5f53baa769371f2c8271e5c2bd2a', 'type': 'file'}, {'bytes': 1031856, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-x64.so', 'sha256': 'a7320e83f7d55bd3b7cc105c94350ff0fb5f02a7b42a02d94da5954f8e13443b', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libmtmd.so.1', 'target': 'llama-b13368/libmtmd.so.1.2.0', 'type': 'symlink'}, {'bytes': 16952, 'mode': '0o755', 'path': 'llama-b13368/llama-gemma3-cli', 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'type': 'file'}, {'bytes': 1682240, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-cannonlake.so', 'sha256': '7f7e7b63f74af75243b198abbf9cddc78861b58772c12de4da6118f969bbd991', 'type': 'file'}, {'bytes': 17864, 'mode': '0o755', 'path': 'llama-b13368/llama-server', 'sha256': '83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006', 'type': 'file'}, {'bytes': 281232, 'mode': '0o755', 'path': 'llama-b13368/libllama-cli-impl.so', 'sha256': '3f495bcffb87ea9fa36bcdc9952a980a42c3ebf88e6131109595a342ee955956', 'type': 'file'}, {'bytes': 1682240, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-skylakex.so', 'sha256': '2d3a6b78d92e6caf958933a08f9fb1a28f6a68cf6fd62c138ae8ab05f115dbed', 'type': 'file'}, {'bytes': 1702424, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-icelake.so', 'sha256': '27d43f6901cd3331731a6d1607229cda13f07157c114e31295d16d201e4860a7', 'type': 'file'}, {'bytes': 345464, 'mode': '0o755', 'path': 'llama-b13368/libggml-rpc.so', 'sha256': '9749d41e1e0e45a056fa8c6fff3aa03a2629fdf49c0d5ee7dd4f3abb9e1887fb', 'type': 'file'}, {'bytes': 150832, 'mode': '0o755', 'path': 'llama-b13368/libllama-completion-impl.so', 'sha256': '7a798647c754ec4b934c985ffd676a24cc2a7b5d540b52380f8e668902db4904', 'type': 'file'}, {'bytes': 58472, 'mode': '0o755', 'path': 'llama-b13368/llama-mtmd-debug', 'sha256': '6c7297259857b91325814ea2af7cc368e0aa7a899f012772db71facf5eaadc93', 'type': 'file'}, {'bytes': 1964704, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-sapphirerapids.so', 'sha256': 'bc950abf5b1a0f3510999d50d4162becf860300e0e3f7fff57ce05998fc59887', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libggml.so.1', 'target': 'llama-b13368/libggml.so.1.3.0', 'type': 'symlink'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libllama.so', 'target': 'llama-b13368/libllama.so.1', 'type': 'symlink'}, {'bytes': 45168, 'mode': '0o755', 'path': 'llama-b13368/llama-tokenize', 'sha256': 'f3f045c777e3eb206689eb77ece93b2a0b1d0ad0cef7557a8ced62eb104bdf5b', 'type': 'file'}, {'bytes': 15968, 'mode': '0o755', 'path': 'llama-b13368/llama-completion', 'sha256': '7119bef261611b26f326f7c4da4dc3fdeb7bb28e2faf1ec392bda7b21215ef52', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libggml.so', 'target': 'llama-b13368/libggml.so.1', 'type': 'symlink'}, {'bytes': 1519200, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-haswell.so', 'sha256': '7ab1392367056d0cedb1295921cc2ede1008a1a09e737c9145587a2387d4b225', 'type': 'file'}, {'bytes': 491032, 'mode': '0o755', 'path': 'llama-b13368/libllama-bench-impl.so', 'sha256': '73fe4c939dbc6c54e633752595e12338999923315d485155e0e000bbd891c7f3', 'type': 'file'}, {'bytes': 195536, 'mode': '0o755', 'path': 'llama-b13368/ggml-rpc-server', 'sha256': 'a8a238a73da848562e08256364fe983b143e343beab89585981af2d56c8c9dde', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libggml-base.so.1', 'target': 'llama-b13368/libggml-base.so.1.3.0', 'type': 'symlink'}, {'bytes': 55072, 'mode': '0o755', 'path': 'llama-b13368/llama-tts', 'sha256': '83e01265b5bd9bca2b3d1dc5c9032174436f6bdc002a3421bb426946c71bfd58', 'type': 'file'}, {'bytes': 48904, 'mode': '0o755', 'path': 'llama-b13368/libllama-batched-bench-impl.so', 'sha256': '04c043c558cc6dbee6e6df5f515393f159a2221e0cb9bd6ce168b54bb04af329', 'type': 'file'}, {'bytes': 17864, 'mode': '0o755', 'path': 'llama-b13368/llama-bench', 'sha256': 'f181340cd1623bce3735073c42fc56eb025e15780cd0e4db721a4596c6dd907f', 'type': 'file'}, {'bytes': 44304, 'mode': '0o755', 'path': 'llama-b13368/libllama-fit-params-impl.so', 'sha256': '51a5332e9cd45d9e5d2e8b7138828e24be2e0f94f684d9af5445488185121da8', 'type': 'file'}, {'bytes': 15968, 'mode': '0o755', 'path': 'llama-b13368/llama-perplexity', 'sha256': '1c06240ed8594fd377d655aef2dab0865431e3e779c06638474c96b38e6d74a0', 'type': 'file'}, {'bytes': 3629824, 'mode': '0o755', 'path': 'llama-b13368/libmtmd.so.1.2.0', 'sha256': '46b73b0d12eb33fb598ebe1a3e2eb34306a844da90506a08c184cbbbdfdf58b4', 'type': 'file'}, {'bytes': 1698400, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-cooperlake.so', 'sha256': 'aaa4bd56e254dd91c4f7135a6524af4ff26113676e983e7280540c4c6aaba57e', 'type': 'file'}, {'bytes': 16952, 'mode': '0o755', 'path': 'llama-b13368/llama-qwen2vl-cli', 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'type': 'file'}, {'bytes': 1424096, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-sandybridge.so', 'sha256': '10fe98b6184d28e913357becfcef3b1bc51b30a9f8a19165399a2ee875eb8e1a', 'type': 'file'}, {'bytes': 1454848, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-ivybridge.so', 'sha256': 'a96fa8aec21e204d88b9808c027eab9519e1b701e6d2c64d59d9ce90837403f7', 'type': 'file'}, {'bytes': 1702424, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-cascadelake.so', 'sha256': 'aa204347a9064448cd5d1955efbd598a094ab90a141c109846d825fb92e97937', 'type': 'file'}, {'bytes': 17864, 'mode': '0o755', 'path': 'llama-b13368/llama-quantize', 'sha256': '0411df4e6f927a3e7350ee98f54e42d291e3f824eb5608d2b15053400dd6bf72', 'type': 'file'}, {'bytes': 969144, 'mode': '0o755', 'path': 'llama-b13368/libggml-base.so.1.3.0', 'sha256': '7fa0705384a118153ba04a9d8a4c46dc340b3acf18a562fa846df1e0853c2157', 'type': 'file'}, {'bytes': 16952, 'mode': '0o755', 'path': 'llama-b13368/llama-minicpmv-cli', 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'type': 'file'}, {'bytes': 48264, 'mode': '0o755', 'path': 'llama-b13368/llama-gguf-split', 'sha256': '3efc08121306b545b693c66017e1dff81e37bb9917d623bc95c4ad7bd88dd620', 'type': 'file'}, {'bytes': 6223760, 'mode': '0o755', 'path': 'llama-b13368/libllama.so.1.2.0', 'sha256': '464b1b49f8748b8408ac7500cce82712629c05467082b50f0c5fce991db1f33c', 'type': 'file'}, {'bytes': 0, 'mode': '0o777', 'path': 'llama-b13368/libllama-common.so.1', 'target': 'llama-b13368/libllama-common.so.1.2.0', 'type': 'symlink'}, {'bytes': 15968, 'mode': '0o755', 'path': 'llama-b13368/llama-fit-params', 'sha256': 'b2ad073a0c093706e5dfdfe2c9864d199ed921e49ea0383a7d0013e2ad8a81c8', 'type': 'file'}, {'bytes': 171912, 'mode': '0o755', 'path': 'llama-b13368/libllama-perplexity-impl.so', 'sha256': 'b016f4059b13e19a335663a7542553012914fd7b65bfe735384ac4037bcbc0a6', 'type': 'file'}, {'bytes': 225384, 'mode': '0o755', 'path': 'llama-b13368/llama-imatrix', 'sha256': '2966c9a9297cffc0a8e0cce4deb9afef61198094b68712dbe3f8c5197b05d40b', 'type': 'file'}, {'bytes': 1035840, 'mode': '0o755', 'path': 'llama-b13368/libggml-cpu-sse42.so', 'sha256': 'dbb6124f1d013927529bdd06ee5cb9079669f5c9c5d52efb386ee408d8fa41c1', 'type': 'file'}, {'bytes': 1078, 'mode': '0o644', 'path': 'llama-b13368/LICENSE', 'sha256': '94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d', 'type': 'file'}], 'native': [{'dynamic': True, 'interpreter': None, 'needed': ['libllama.so.1', 'libssl.so.3', 'libcrypto.so.3', 'libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libllama-common.so.1.2.0', 'runpath': ['$ORIGIN'], 'sha256': 'fcd41f3e8ee487af654396bb28123ebb09bb2e3724187b12510f2eb995ad0ab4', 'soname': 'libllama-common.so.1', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libm.so.6', ['GLIBC_2.27', 'GLIBC_2.29', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.16', 'GLIBC_2.32', 'GLIBC_2.15', 'GLIBC_2.29', 'GLIBC_2.3', 'GLIBC_2.9', 'GLIBC_2.10', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.3.4', 'GLIBC_2.7', 'GLIBC_2.33', 'GLIBC_2.14', 'GLIBC_2.3.2', 'GLIBC_2.2.5']], ['libcrypto.so.3', ['OPENSSL_3.0.0']], ['libssl.so.3', ['OPENSSL_3.0.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.17', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.30', 'CXXABI_1.3.5', 'GLIBCXX_3.4.29', 'CXXABI_1.3.11', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.9', 'CXXABI_1.3.7', 'CXXABI_1.3.3', 'CXXABI_1.3.13', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.18', 'CXXABI_1.3.9', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.20', 'CXXABI_1.3.2', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4', 'GLIBCXX_3.4.26']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libmtmd.so.1', 'libllama.so.1', 'libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-mtmd-cli', 'runpath': ['$ORIGIN'], 'sha256': '5d7bba71e815a971bc57db2f067069d5ae50dd3ff66ca1294c2443e6d328edb4', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.29', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4', 'GLIBCXX_3.4.20']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-alderlake.so', 'runpath': ['$ORIGIN'], 'sha256': 'e11749d92e874070a0c894d0eac27cb0a24aaba79e844606fe369d9119b32a34', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libmtmd.so.1', 'libllama.so.1', 'libggml.so.1', 'libggml-base.so.1', 'libssl.so.3', 'libcrypto.so.3', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libllama-server-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '84da8ebaaa8967e452366da89032c6b95b60a2d5c9fa85bf184119fb17f0609a', 'soname': 'libllama-server-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libm.so.6', ['GLIBC_2.2.5', 'GLIBC_2.27', 'GLIBC_2.29']], ['libc.so.6', ['GLIBC_2.16', 'GLIBC_2.32', 'GLIBC_2.15', 'GLIBC_2.29', 'GLIBC_2.3', 'GLIBC_2.9', 'GLIBC_2.10', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.3.4', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.3.2', 'GLIBC_2.2.5']], ['libcrypto.so.3', ['OPENSSL_3.0.0']], ['libssl.so.3', ['OPENSSL_3.0.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.17', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.30', 'CXXABI_1.3.5', 'GLIBCXX_3.4.29', 'CXXABI_1.3.11', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.9', 'CXXABI_1.3.7', 'CXXABI_1.3.3', 'CXXABI_1.3.13', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.18', 'CXXABI_1.3.9', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.20', 'CXXABI_1.3.2', 'GLIBCXX_3.4', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.26']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-piledriver.so', 'runpath': ['$ORIGIN'], 'sha256': '3a83046639132db64093f1fc489647d427f7c41c9b7c3dfd8e11f54ce847f095', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-cli-impl.so', 'libllama-completion-impl.so', 'libllama-bench-impl.so', 'libllama-batched-bench-impl.so', 'libllama-fit-params-impl.so', 'libllama-quantize-impl.so', 'libllama-perplexity-impl.so', 'libllama-server-impl.so', 'libllama-common.so.1', 'libllama.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama', 'runpath': ['$ORIGIN'], 'sha256': '2cf559d62e3ef27fb6f198f3cfa3dad1fe01e7a9b135a643a88ea40e24284fc1', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.9', 'GLIBC_2.15', 'GLIBC_2.29', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.14', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.29', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'GLIBCXX_3.4.26', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libggml.so.1.3.0', 'runpath': ['$ORIGIN'], 'sha256': 'cfe565e41d23150d9ca766e40f915d1d6e0d8c45bce154ca53a2028dd39c8583', 'soname': 'libggml.so.1', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'CXXABI_1.3.9', 'GLIBCXX_3.4', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.26']]]}, {'dynamic': True, 'interpreter': None, 'needed': [], 'path': 'llama-b13368/llama-connect', 'runpath': [], 'sha256': 'd4c647c6315f018ff4c0d74dc7cae824b60d8c43234a10bdf42154b70c9a507a', 'soname': None, 'versions': []}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-results', 'runpath': ['$ORIGIN'], 'sha256': 'b99b513c50a2044a1914d21c9b1c3c32386c4929b558905230d076f2d781d927', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-zen4.so', 'runpath': ['$ORIGIN'], 'sha256': 'fcb1eb0149f3f6c1b603ecfb9a6a504564c953ffb913e876805cbcce073854eb', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-quantize-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '44a7093e9782c4bd5b0571f15c9f243d5615443e6af66e375dc384788145b30a', 'soname': 'libllama-quantize-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'GLIBCXX_3.4.18', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.26', 'CXXABI_1.3.5', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5', 'GLIBC_2.3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-batched-bench-impl.so', 'libc.so.6'], 'path': 'llama-b13368/llama-batched-bench', 'runpath': ['$ORIGIN'], 'sha256': '3b70e62c5c5cf43c8c436622a845ad4b80c01837d6ba3a10c90e39b219bbd2ab', 'soname': None, 'versions': [['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-llava-cli', 'runpath': ['$ORIGIN'], 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['CXXABI_1.3', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-cli-impl.so', 'libssl.so.3', 'libcrypto.so.3', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/llama-cli', 'runpath': ['$ORIGIN'], 'sha256': '1d59f6415eb55a4ac3a6b5fa6686bffa415e5f53baa769371f2c8271e5c2bd2a', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libc.so.6', ['GLIBC_2.7', 'GLIBC_2.3.4', 'GLIBC_2.16', 'GLIBC_2.32', 'GLIBC_2.3', 'GLIBC_2.9', 'GLIBC_2.10', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.14', 'GLIBC_2.3.2', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.14', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.17', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.9', 'CXXABI_1.3.5', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.22', 'CXXABI_1.3.3', 'CXXABI_1.3.7', 'GLIBCXX_3.4.15', 'CXXABI_1.3.13', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.20', 'CXXABI_1.3.2', 'GLIBCXX_3.4']], ['libcrypto.so.3', ['OPENSSL_3.0.0']], ['libssl.so.3', ['OPENSSL_3.0.0']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libggml-cpu-x64.so', 'runpath': ['$ORIGIN'], 'sha256': 'a7320e83f7d55bd3b7cc105c94350ff0fb5f02a7b42a02d94da5954f8e13443b', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-gemma3-cli', 'runpath': ['$ORIGIN'], 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['CXXABI_1.3', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-cannonlake.so', 'runpath': ['$ORIGIN'], 'sha256': '7f7e7b63f74af75243b198abbf9cddc78861b58772c12de4da6118f969bbd991', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-server-impl.so', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-server', 'runpath': ['$ORIGIN'], 'sha256': '83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4', 'GLIBCXX_3.4.21', 'CXXABI_1.3', 'CXXABI_1.3.9']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-server-impl.so', 'libllama-common.so.1', 'libllama.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-cli-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '3f495bcffb87ea9fa36bcdc9952a980a42c3ebf88e6131109595a342ee955956', 'soname': 'libllama-cli-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.11', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.9', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.21']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-skylakex.so', 'runpath': ['$ORIGIN'], 'sha256': '2d3a6b78d92e6caf958933a08f9fb1a28f6a68cf6fd62c138ae8ab05f115dbed', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-icelake.so', 'runpath': ['$ORIGIN'], 'sha256': '27d43f6901cd3331731a6d1607229cda13f07157c114e31295d16d201e4860a7', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-rpc.so', 'runpath': ['$ORIGIN'], 'sha256': '9749d41e1e0e45a056fa8c6fff3aa03a2629fdf49c0d5ee7dd4f3abb9e1887fb', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'GLIBCXX_3.4.19', 'CXXABI_1.3.9', 'CXXABI_1.3.11', 'CXXABI_1.3.13', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.15', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4', 'CXXABI_1.3.5', 'GLIBCXX_3.4.22']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.14', 'GLIBC_2.3.4', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-completion-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '7a798647c754ec4b934c985ffd676a24cc2a7b5d540b52380f8e668902db4904', 'soname': 'libllama-completion-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.26', 'GLIBCXX_3.4.9', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4', 'GLIBCXX_3.4.19']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libmtmd.so.1', 'libllama.so.1', 'libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-mtmd-debug', 'runpath': ['$ORIGIN'], 'sha256': '6c7297259857b91325814ea2af7cc368e0aa7a899f012772db71facf5eaadc93', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libm.so.6', ['GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'GLIBCXX_3.4.29', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-sapphirerapids.so', 'runpath': ['$ORIGIN'], 'sha256': 'bc950abf5b1a0f3510999d50d4162becf860300e0e3f7fff57ce05998fc59887', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-tokenize', 'runpath': ['$ORIGIN'], 'sha256': 'f3f045c777e3eb206689eb77ece93b2a0b1d0ad0cef7557a8ced62eb104bdf5b', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'GLIBCXX_3.4.26', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-completion-impl.so', 'libc.so.6'], 'path': 'llama-b13368/llama-completion', 'runpath': ['$ORIGIN'], 'sha256': '7119bef261611b26f326f7c4da4dc3fdeb7bb28e2faf1ec392bda7b21215ef52', 'soname': None, 'versions': [['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-haswell.so', 'runpath': ['$ORIGIN'], 'sha256': '7ab1392367056d0cedb1295921cc2ede1008a1a09e737c9145587a2387d4b225', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-bench-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '73fe4c939dbc6c54e633752595e12338999923315d485155e0e000bbd891c7f3', 'soname': 'libllama-bench-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libm.so.6', ['GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'GLIBCXX_3.4.11', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.9', 'CXXABI_1.3', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5', 'GLIBC_2.3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/ggml-rpc-server', 'runpath': ['$ORIGIN'], 'sha256': 'a8a238a73da848562e08256364fe983b143e343beab89585981af2d56c8c9dde', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.17', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.9', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5', 'GLIBC_2.3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libmtmd.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-tts', 'runpath': ['$ORIGIN'], 'sha256': '83e01265b5bd9bca2b3d1dc5c9032174436f6bdc002a3421bb426946c71bfd58', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-batched-bench-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '04c043c558cc6dbee6e6df5f515393f159a2221e0cb9bd6ce168b54bb04af329', 'soname': 'libllama-batched-bench-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-bench-impl.so', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-bench', 'runpath': ['$ORIGIN'], 'sha256': 'f181340cd1623bce3735073c42fc56eb025e15780cd0e4db721a4596c6dd907f', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4', 'GLIBCXX_3.4.21', 'CXXABI_1.3', 'CXXABI_1.3.9']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-fit-params-impl.so', 'runpath': ['$ORIGIN'], 'sha256': '51a5332e9cd45d9e5d2e8b7138828e24be2e0f94f684d9af5445488185121da8', 'soname': 'libllama-fit-params-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'GLIBCXX_3.4', 'CXXABI_1.3']], ['libc.so.6', ['GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5', 'GLIBC_2.3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-perplexity-impl.so', 'libc.so.6'], 'path': 'llama-b13368/llama-perplexity', 'runpath': ['$ORIGIN'], 'sha256': '1c06240ed8594fd377d655aef2dab0865431e3e779c06638474c96b38e6d74a0', 'soname': None, 'versions': [['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama.so.1', 'libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libmtmd.so.1.2.0', 'runpath': ['$ORIGIN'], 'sha256': '46b73b0d12eb33fb598ebe1a3e2eb34306a844da90506a08c184cbbbdfdf58b4', 'soname': 'libmtmd.so.1', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libm.so.6', ['GLIBC_2.27', 'GLIBC_2.29', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.21', 'CXXABI_1.3.5', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.4', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.9', 'GLIBC_2.3.4', 'GLIBC_2.15', 'GLIBC_2.32', 'GLIBC_2.29', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-cooperlake.so', 'runpath': ['$ORIGIN'], 'sha256': 'aaa4bd56e254dd91c4f7135a6524af4ff26113676e983e7280540c4c6aaba57e', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-qwen2vl-cli', 'runpath': ['$ORIGIN'], 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['CXXABI_1.3', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-sandybridge.so', 'runpath': ['$ORIGIN'], 'sha256': '10fe98b6184d28e913357becfcef3b1bc51b30a9f8a19165399a2ee875eb8e1a', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-ivybridge.so', 'runpath': ['$ORIGIN'], 'sha256': 'a96fa8aec21e204d88b9808c027eab9519e1b701e6d2c64d59d9ce90837403f7', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libggml-cpu-cascadelake.so', 'runpath': ['$ORIGIN'], 'sha256': 'aa204347a9064448cd5d1955efbd598a094ab90a141c109846d825fb92e97937', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.4', 'GLIBC_2.34', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-quantize-impl.so', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-quantize', 'runpath': ['$ORIGIN'], 'sha256': '0411df4e6f927a3e7350ee98f54e42d291e3f824eb5608d2b15053400dd6bf72', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4', 'GLIBCXX_3.4.21', 'CXXABI_1.3', 'CXXABI_1.3.9']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libggml-base.so.1.3.0', 'runpath': ['$ORIGIN'], 'sha256': '7fa0705384a118153ba04a9d8a4c46dc340b3acf18a562fa846df1e0853c2157', 'soname': 'libggml-base.so.1', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libgomp.so.1', ['GOMP_4.0', 'GOMP_4.5', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'GLIBCXX_3.4.18', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'CXXABI_1.3.5', 'GLIBCXX_3.4']], ['libc.so.6', ['GLIBC_2.4', 'GLIBC_2.17', 'GLIBC_2.14', 'GLIBC_2.2.5', 'GLIBC_2.3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-minicpmv-cli', 'runpath': ['$ORIGIN'], 'sha256': '053ff1b820407b8a1836b0b05d1ffcc91e56b6531f08d9b00b8dfb97a41de294', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libstdc++.so.6', ['CXXABI_1.3', 'GLIBCXX_3.4.21', 'CXXABI_1.3.9']], ['libc.so.6', ['GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-gguf-split', 'runpath': ['$ORIGIN'], 'sha256': '3efc08121306b545b693c66017e1dff81e37bb9917d623bc95c4ad7bd88dd620', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.2.5', 'GLIBC_2.7', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.21', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6', 'ld-linux-x86-64.so.2'], 'path': 'llama-b13368/libllama.so.1.2.0', 'runpath': ['$ORIGIN'], 'sha256': '464b1b49f8748b8408ac7500cce82712629c05467082b50f0c5fce991db1f33c', 'soname': 'libllama.so.1', 'versions': [['ld-linux-x86-64.so.2', ['GLIBC_2.3']], ['libgcc_s.so.1', ['GCC_3.0', 'GCC_3.4']], ['libc.so.6', ['GLIBC_2.33', 'GLIBC_2.32', 'GLIBC_2.7', 'GLIBC_2.34', 'GLIBC_2.14', 'GLIBC_2.4', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libm.so.6', ['GLIBC_2.27', 'GLIBC_2.29', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.25', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.17', 'CXXABI_1.3.3', 'CXXABI_1.3.9', 'CXXABI_1.3.11', 'CXXABI_1.3.2', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.9', 'CXXABI_1.3', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.14', 'CXXABI_1.3.5', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.22', 'CXXABI_1.3.13', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-fit-params-impl.so', 'libc.so.6'], 'path': 'llama-b13368/llama-fit-params', 'runpath': ['$ORIGIN'], 'sha256': 'b2ad073a0c093706e5dfdfe2c9864d199ed921e49ea0383a7d0013e2ad8a81c8', 'soname': None, 'versions': [['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libllama-perplexity-impl.so', 'runpath': ['$ORIGIN'], 'sha256': 'b016f4059b13e19a335663a7542553012914fd7b65bfe735384ac4037bcbc0a6', 'soname': 'libllama-perplexity-impl.so', 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libm.so.6', ['GLIBC_2.27', 'GLIBC_2.29', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['GLIBCXX_3.4.20', 'GLIBCXX_3.4.17', 'CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.11', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.19']], ['libc.so.6', ['GLIBC_2.4', 'GLIBC_2.14', 'GLIBC_2.2.5']]]}, {'dynamic': True, 'interpreter': '/lib64/ld-linux-x86-64.so.2', 'needed': ['libllama-common.so.1', 'libllama.so.1', 'libggml-base.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/llama-imatrix', 'runpath': ['$ORIGIN'], 'sha256': '2966c9a9297cffc0a8e0cce4deb9afef61198094b68712dbe3f8c5197b05d40b', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libm.so.6', ['GLIBC_2.2.5', 'GLIBC_2.27', 'GLIBC_2.29']], ['libc.so.6', ['GLIBC_2.34', 'GLIBC_2.3.4', 'GLIBC_2.4', 'GLIBC_2.2.5', 'GLIBC_2.14']], ['libstdc++.so.6', ['GLIBCXX_3.4.17', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.19', 'CXXABI_1.3.5', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.11', 'CXXABI_1.3.9', 'CXXABI_1.3', 'GLIBCXX_3.4', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.21']]]}, {'dynamic': True, 'interpreter': None, 'needed': ['libggml-base.so.1', 'libgomp.so.1', 'libstdc++.so.6', 'libm.so.6', 'libgcc_s.so.1', 'libc.so.6'], 'path': 'llama-b13368/libggml-cpu-sse42.so', 'runpath': ['$ORIGIN'], 'sha256': 'dbb6124f1d013927529bdd06ee5cb9079669f5c9c5d52efb386ee408d8fa41c1', 'soname': None, 'versions': [['libgcc_s.so.1', ['GCC_3.0']], ['libgomp.so.1', ['OMP_1.0', 'GOMP_4.0', 'GOMP_1.0']], ['libm.so.6', ['GLIBC_2.29', 'GLIBC_2.27', 'GLIBC_2.2.5']], ['libc.so.6', ['GLIBC_2.32', 'GLIBC_2.34', 'GLIBC_2.4', 'GLIBC_2.33', 'GLIBC_2.7', 'GLIBC_2.14', 'GLIBC_2.29', 'GLIBC_2.3.4', 'GLIBC_2.2.5']], ['libstdc++.so.6', ['CXXABI_1.3.9', 'GLIBCXX_3.4.29', 'CXXABI_1.3', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4']]]}], 'server_sha256': '83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006', 'unpacked_bytes': 62608406}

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

"""Read-only .deb ar and tar data; execute no package code."""
import io,hashlib,lzma,posixpath,re,tarfile
DEB_NAME='libgomp1_12.2.0-14+deb12u1_amd64.deb'
DEB_SIZE=115772
DEB_SHA='48fec46bda7f5b1638b9e959889bfbc20491247d402d120bb152687eb48143d7'
VER='12.2.0-14+deb12u1'
LIB='usr/lib/x86_64-linux-gnu/libgomp.so.1.0.0'
LINK='usr/lib/x86_64-linux-gnu/libgomp.so.1'
DOC='usr/share/doc/libgomp1'
def ar_payload(raw):
    need(raw.startswith(b'!<arch>\n'),'deb ar magic');at=8;rows={}
    while at<len(raw):
        need(at+60<=len(raw),'deb ar short header');h=raw[at:at+60];at+=60
        need(h[58:60]==b'`\n','deb ar terminator')
        name=h[:16].decode('ascii').strip().rstrip('/');sz=int(h[48:58].decode('ascii').strip())
        need(name in {'debian-binary','control.tar.xz','data.tar.xz'} and name not in rows and 0<=sz<=DEB_SIZE and at+sz<=len(raw),'deb ar member')
        rows[name]=raw[at:at+sz];at+=sz
        if at%2:need(raw[at:at+1]==b'\n','deb ar padding');at+=1
    need(at==len(raw) and set(rows)=={'debian-binary','control.tar.xz','data.tar.xz'} and rows['debian-binary']==b'2.0\n','deb ar exact structure')
    return rows
def untar(blob,limit):
    # Bound expanded xz, and inspect all tar entries without extraction.
    dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64*1024**2)
    raw=dec.decompress(blob,max_length=limit+1);need(len(raw)<=limit and dec.eof and not dec.unused_data,'deb xz bound')
    files={};rows=[];root_seen=False
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
        for m in t:
            n=m.name
            if n in ('.','./'):
                # tarfile normalizes the ordinary './' directory to '.';
                # read the actual original header to reject aliases like './/'
                # and extended-name indirection. Only this inert root is new.
                hdr=raw[m.offset:m.offset+512]
                literal=hdr[:100].split(b'\0',1)[0]
                need(literal in (b'.',b'./') and len(hdr)==512 and hdr[156:157]==b'5' and m.offset_data==m.offset+512,'deb root literal')
                need(not root_seen,'deb duplicate root')
                need(m.isdir() and m.size==0 and not m.mode&0o7000 and not m.sparse,'deb root directory')
                root_seen=True;continue
            while n.startswith('./'):n=n[2:]
            n=n.rstrip('/')
            need(bool(re.fullmatch(r'[A-Za-z0-9._+/-]{1,250}',n)) and not n.startswith('/') and all(x not in ('','.','..') for x in n.split('/')),'deb tar path')
            need(n not in files,'deb duplicate path')
            need(len(files)<128,'deb member count')
            need((m.isfile() or m.isdir() or m.issym()) and not m.mode&0o7000 and not m.sparse and 0<=m.size<=limit,'deb tar member type')
            if m.isfile():
                f=t.extractfile(m);v=f.read(m.size+1);need(len(v)==m.size,'deb tar bytes')
                row={'path':n,'type':'file','bytes':m.size,'sha256':hashlib.sha256(v).hexdigest()}
            elif m.isdir():v=None;row={'path':n,'type':'directory'}
            else:
                target=m.linkname
                need(not target.startswith('/') and bool(re.fullmatch(r'[A-Za-z0-9._+/-]{1,250}',target)),'deb symlink')
                resolved=posixpath.normpath(posixpath.join(posixpath.dirname(n),target));need(resolved and not resolved.startswith(('../','/')) and resolved!='..','deb link scope')
                v=resolved;row={'path':n,'type':'symlink','target':resolved}
            files[n]=(row,v);rows.append(row)
    for n in files:
        parent=posixpath.dirname(n)
        while parent:
            need(parent not in files or files[parent][0]['type']=='directory','deb member under non-directory');parent=posixpath.dirname(parent)
    return files,rows
def inspect_deb(path,expected_base,strict=True):
    if strict:need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and path.stat().st_size==DEB_SIZE,'deb exact stat')
    raw=path.read_bytes()
    if strict:need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and len(raw)==DEB_SIZE and hashlib.sha256(raw).hexdigest()==DEB_SHA,'deb exact')
    ar=ar_payload(raw)
    c,control_rows=untar(ar['control.tar.xz'],2*1024**2)
    need('control' in c and c['control'][0]['type']=='file','deb control')
    control=c['control'][1].decode('utf-8')
    fields=dict(x.split(': ',1) for x in control.splitlines() if ': ' in x and not x.startswith((' ','\t')))
    need(fields.get('Package')=='libgomp1' and fields.get('Version')==VER and fields.get('Architecture')=='amd64' and 'gcc-12-base (= '+VER+')' in fields.get('Depends','') and 'libc6 (>= 2.34)' in fields.get('Depends',''),'deb package identity')
    d,data_rows=untar(ar['data.tar.xz'],2*1024**2)
    actual={n for n,(r,v) in d.items() if r['type']!='directory'}
    need(actual=={LIB,LINK,DOC},'deb exact data inventory')
    need(d[LIB][0]['type']=='file' and d[LINK][0]['type']=='symlink' and d[LINK][1]==LIB and d[DOC][0]['type']=='symlink' and d[DOC][1]=='usr/share/doc/gcc-12-base','deb exact links')
    lib=d[LIB][1]
    # Existing base copyright is exact matched GCC package document target.
    doc=Path('/usr/share/doc/gcc-12-base/copyright');need(doc.is_file() and hashlib.sha256(doc.read_bytes()).hexdigest()==expected_base['libraries']['libgcc_s.so.1']['copyright_sha256'],'GCC base copyright')
    # Parse a temporary nonexecuting file only; do not extract control scripts.
    import tempfile
    with tempfile.NamedTemporaryFile(dir='/work' if strict else None) as f:
        f.write(lib);f.flush();needed,soname,provided=defs(Path(f.name))
        with open(f.name,'rb') as binary:elf=elf_audit(binary,len(lib))
    need(soname=='libgomp.so.1' and elf['needed']==needed,'GOMP soname')
    need(set(expected_base['required']['libgomp.so.1'])<=set(provided),'GOMP required symbols')
    for dep in needed:need(expected_base['libraries'].get(dep,{}).get('present') is True,'GOMP transitive library')
    for dep,vs in elf['versions']:
        need(set(vs)<=set(expected_base['libraries'].get(dep,{}).get('provided_versions',[])),'GOMP transitive symbols')
    return {'deb_sha256':hashlib.sha256(raw).hexdigest(),'package_version':VER,'control_members':control_rows,'data_members':data_rows,'lib_sha256':hashlib.sha256(lib).hexdigest(),'lib_bytes':len(lib),'soname':soname,'provided_versions':provided,'needed':needed,'versions':elf['versions'],'copyright_sha256':expected_base['libraries']['libgcc_s.so.1']['copyright_sha256'],'package_installed':False,'native_executed':False},lib

EXPECTED_BASE={'base_glibc': 'glibc 2.36', 'complete': False, 'libraries': {'ld-linux-x86-64.so.2': {'bytes': 215000, 'copyright_sha256': '40c7e1f2118531f038ca22999bd976901254e1bc5cd1b0f0211bdd064c599987', 'needed': [], 'package': 'libc6', 'package_version': '2.36-9+deb12u15', 'present': True, 'provided_versions': ['GLIBC_2.2.5', 'GLIBC_2.3', 'GLIBC_2.34', 'GLIBC_2.35', 'GLIBC_2.4', 'GLIBC_PRIVATE', 'ld-linux-x86-64.so.2'], 'required_missing': [], 'sha256': 'd333bf967c0aeddd2acf189144c7adbfc0ebcc75e41a65309c94a6e4d2cf67cd', 'soname': 'ld-linux-x86-64.so.2'}, 'libc.so.6': {'bytes': 1922136, 'copyright_sha256': '40c7e1f2118531f038ca22999bd976901254e1bc5cd1b0f0211bdd064c599987', 'needed': ['ld-linux-x86-64.so.2'], 'package': 'libc6', 'package_version': '2.36-9+deb12u15', 'present': True, 'provided_versions': ['GLIBC_2.10', 'GLIBC_2.11', 'GLIBC_2.12', 'GLIBC_2.13', 'GLIBC_2.14', 'GLIBC_2.15', 'GLIBC_2.16', 'GLIBC_2.17', 'GLIBC_2.18', 'GLIBC_2.2.5', 'GLIBC_2.2.6', 'GLIBC_2.22', 'GLIBC_2.23', 'GLIBC_2.24', 'GLIBC_2.25', 'GLIBC_2.26', 'GLIBC_2.27', 'GLIBC_2.28', 'GLIBC_2.29', 'GLIBC_2.3', 'GLIBC_2.3.2', 'GLIBC_2.3.3', 'GLIBC_2.3.4', 'GLIBC_2.30', 'GLIBC_2.31', 'GLIBC_2.32', 'GLIBC_2.33', 'GLIBC_2.34', 'GLIBC_2.35', 'GLIBC_2.36', 'GLIBC_2.4', 'GLIBC_2.5', 'GLIBC_2.6', 'GLIBC_2.7', 'GLIBC_2.8', 'GLIBC_2.9', 'GLIBC_ABI_DT_RELR', 'GLIBC_PRIVATE', 'libc.so.6'], 'required_missing': [], 'sha256': '88070ddfe757b6cfbc03185317c49cae60028f4fca12d17a3fcc2a224ce8712b', 'soname': 'libc.so.6'}, 'libcrypto.so.3': {'bytes': 4742424, 'copyright_sha256': '6a7da622fe0637a334d2a8fc470852d2ffb77d9a2b2f930f854e32a41ad6ef35', 'needed': ['libc.so.6'], 'package': 'libssl3', 'package_version': '3.0.22-1~deb12u2', 'present': True, 'provided_versions': ['OPENSSL_3.0.0', 'OPENSSL_3.0.3', 'OPENSSL_3.0.8', 'OPENSSL_3.0.9', 'libcrypto.so.3'], 'required_missing': [], 'sha256': 'aa01e614af634bc7c8b678c9250b5c4f613c61989bacf0a5d6aed6570e7dcabd', 'soname': 'libcrypto.so.3'}, 'libgcc_s.so.1': {'bytes': 125312, 'copyright_sha256': 'da8191658b3452ce9caf31638ba61dab31a38c619fa39df119812e050f592fd3', 'needed': ['libc.so.6'], 'package': 'libgcc-s1', 'package_version': '12.2.0-14+deb12u1', 'present': True, 'provided_versions': ['GCC_12.0.0', 'GCC_3.0', 'GCC_3.3', 'GCC_3.3.1', 'GCC_3.4', 'GCC_3.4.2', 'GCC_3.4.4', 'GCC_4.0.0', 'GCC_4.2.0', 'GCC_4.3.0', 'GCC_4.7.0', 'GCC_4.8.0', 'GCC_7.0.0', 'libgcc_s.so.1'], 'required_missing': [], 'sha256': '2bd1552c47799ef67e701e81d4383061fd76059868e446e63560f0dd0d5ec14e', 'soname': 'libgcc_s.so.1'}, 'libgomp.so.1': {'present': False, 'reason': 'absent_or_ambiguous'}, 'libm.so.6': {'bytes': 911904, 'copyright_sha256': '40c7e1f2118531f038ca22999bd976901254e1bc5cd1b0f0211bdd064c599987', 'needed': ['libc.so.6', 'ld-linux-x86-64.so.2'], 'package': 'libc6', 'package_version': '2.36-9+deb12u15', 'present': True, 'provided_versions': ['GLIBC_2.15', 'GLIBC_2.18', 'GLIBC_2.2.5', 'GLIBC_2.23', 'GLIBC_2.24', 'GLIBC_2.25', 'GLIBC_2.26', 'GLIBC_2.27', 'GLIBC_2.28', 'GLIBC_2.29', 'GLIBC_2.31', 'GLIBC_2.32', 'GLIBC_2.35', 'GLIBC_2.4', 'libm.so.6'], 'required_missing': [], 'sha256': 'a0f8308a939c2ec794ad21a5994f1ae65109834e79ba96ddb2e4415091054fe2', 'soname': 'libm.so.6'}, 'libssl.so.3': {'bytes': 688160, 'copyright_sha256': '6a7da622fe0637a334d2a8fc470852d2ffb77d9a2b2f930f854e32a41ad6ef35', 'needed': ['libcrypto.so.3', 'libc.so.6'], 'package': 'libssl3', 'package_version': '3.0.22-1~deb12u2', 'present': True, 'provided_versions': ['OPENSSL_3.0.0', 'libssl.so.3'], 'required_missing': [], 'sha256': 'cab3f5b0a1febd4a80db5319f3bca4a9378c797dc6e5dc8bce36a575eaa77e78', 'soname': 'libssl.so.3'}, 'libstdc++.so.6': {'bytes': 2190440, 'copyright_sha256': 'da8191658b3452ce9caf31638ba61dab31a38c619fa39df119812e050f592fd3', 'needed': ['libm.so.6', 'libc.so.6', 'ld-linux-x86-64.so.2', 'libgcc_s.so.1'], 'package': 'libstdc++6', 'package_version': '12.2.0-14+deb12u1', 'present': True, 'provided_versions': ['CXXABI_1.3', 'CXXABI_1.3.1', 'CXXABI_1.3.10', 'CXXABI_1.3.11', 'CXXABI_1.3.12', 'CXXABI_1.3.13', 'CXXABI_1.3.2', 'CXXABI_1.3.3', 'CXXABI_1.3.4', 'CXXABI_1.3.5', 'CXXABI_1.3.6', 'CXXABI_1.3.7', 'CXXABI_1.3.8', 'CXXABI_1.3.9', 'CXXABI_FLOAT128', 'CXXABI_TM_1', 'GLIBCXX_3.4', 'GLIBCXX_3.4.1', 'GLIBCXX_3.4.10', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.12', 'GLIBCXX_3.4.13', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.16', 'GLIBCXX_3.4.17', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.2', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.23', 'GLIBCXX_3.4.24', 'GLIBCXX_3.4.25', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.27', 'GLIBCXX_3.4.28', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.3', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.4', 'GLIBCXX_3.4.5', 'GLIBCXX_3.4.6', 'GLIBCXX_3.4.7', 'GLIBCXX_3.4.8', 'GLIBCXX_3.4.9', 'libstdc++.so.6'], 'required_missing': [], 'sha256': 'e7848e32af4932840ba775169041759a2a8dd5a008af360e5c55bce506eebcf4', 'soname': 'libstdc++.so.6'}}, 'license_closure': False, 'native_executed': False, 'required': {'ld-linux-x86-64.so.2': ['GLIBC_2.2.5', 'GLIBC_2.3', 'GLIBC_2.35', 'GLIBC_PRIVATE'], 'libc.so.6': ['GLIBC_2.10', 'GLIBC_2.14', 'GLIBC_2.15', 'GLIBC_2.16', 'GLIBC_2.17', 'GLIBC_2.18', 'GLIBC_2.2.5', 'GLIBC_2.25', 'GLIBC_2.29', 'GLIBC_2.3', 'GLIBC_2.3.2', 'GLIBC_2.3.4', 'GLIBC_2.32', 'GLIBC_2.33', 'GLIBC_2.34', 'GLIBC_2.35', 'GLIBC_2.36', 'GLIBC_2.4', 'GLIBC_2.6', 'GLIBC_2.7', 'GLIBC_2.9', 'GLIBC_ABI_DT_RELR', 'GLIBC_PRIVATE'], 'libcrypto.so.3': ['OPENSSL_3.0.0', 'OPENSSL_3.0.3'], 'libgcc_s.so.1': ['GCC_3.0', 'GCC_3.3', 'GCC_3.4', 'GCC_4.2.0'], 'libgomp.so.1': ['GOMP_1.0', 'GOMP_4.0', 'GOMP_4.5', 'OMP_1.0'], 'libm.so.6': ['GLIBC_2.2.5', 'GLIBC_2.27', 'GLIBC_2.29'], 'libssl.so.3': ['OPENSSL_3.0.0'], 'libstdc++.so.6': ['CXXABI_1.3', 'CXXABI_1.3.11', 'CXXABI_1.3.13', 'CXXABI_1.3.2', 'CXXABI_1.3.3', 'CXXABI_1.3.5', 'CXXABI_1.3.7', 'CXXABI_1.3.9', 'GLIBCXX_3.4', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.17', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.25', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.29', 'GLIBCXX_3.4.30', 'GLIBCXX_3.4.9']}}
def prepare_runtime():
    global MILESTONE
    src=Path('/input/llama-b13368-bin-ubuntu-x64.tar.gz')
    proof=tar_inventory(src)
    need(proof==EXPECTED,'exact prior inventory')
    dest=Path('/work/runtime');dest.mkdir(mode=0o700)
    # Exact pinned archive already validated by parser and member hashes; still
    # use Python data filter. Reverify extracted paths, bytes and symlink targets.
    with tarfile.open(src,'r:gz') as t:t.extractall(dest,filter='data')
    expected={r['path']:r for r in EXPECTED['members']}
    actual={x.relative_to(dest).as_posix() for x in dest.rglob('*')}
    need(actual==set(expected),'exact extracted paths')
    for n,r in expected.items():
        x=dest/n
        if r['type']=='file':need(x.is_file() and not x.is_symlink() and x.stat().st_size==r['bytes'] and sha(x)==r['sha256'],'exact extracted regular')
        elif r['type']=='directory':need(x.is_dir() and not x.is_symlink(),'exact extracted dir')
        elif r['type']=='symlink':need(x.is_symlink() and x.resolve(strict=True)==(dest/r['target']).resolve(strict=True),'exact extracted symlink')
        else:raise RuntimeError('unexpected hardlink')
    # Only the single verified shared library; no package installation or script execution.
    gomp,data=inspect_deb(Path('/input')/DEB_NAME,EXPECTED_BASE)
    need(gomp==EXPECTED_GOMP,'exact reviewed GOMP inventory')
    target=dest/'llama-b13368'/'libgomp.so.1'
    with target.open('xb') as f:f.write(data)
    target.chmod(0o444);need(sha(target)==gomp['lib_sha256'],'GOMP extraction checksum')
    return proof['server_sha256']
# Exact offline model input, not a tool dispatcher.
import urllib.request,urllib.error,signal,math
MODEL=Path('/input/granite-4.2-3b-Q4_K_M.gguf')
MODEL_SIZE=2244011552
MODEL_SHA='e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5'
def file_stat():
    return dict((k,int(v)) for k,v in (x.split() for x in cv('memory.stat').splitlines()))
def model_charge():
    need(MODEL.is_file() and not MODEL.is_symlink() and MODEL.stat().st_nlink==1 and MODEL.stat().st_size==MODEL_SIZE,'model exact stat')
    fd=os.open(MODEL,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        st=os.fstat(fd)
        with os.fdopen(os.dup(fd),'rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        need(actual==MODEL_SHA and os.fstat(fd).st_ino==st.st_ino,'model exact SHA')
    finally:os.close(fd)
    return actual
def native_identity(p,prior,nonce):
    target=Path('/work/runtime/llama-b13368/llama-server');cp=Path('/proc')/str(p.pid)
    need(p.poll() is None,'native child live')
    st=(cp/'stat').read_text().rsplit(')',1)[1].split()[19];need(st==prior['start_ticks'],'native same start')
    a=(cp/'exe').stat();b=target.stat();need((a.st_dev,a.st_ino)==(b.st_dev,b.st_ino),'native executable')
    args=[str(target),'--model',str(MODEL),'--host','127.0.0.1','--port','18080','--api-key',nonce,'--ctx-size','2048','--threads','2','--threads-batch','2','--batch-size','64','--ubatch-size','64','--parallel','1','--n-gpu-layers','0','--cache-ram','0','--reasoning','off','--no-context-shift','--no-warmup','--no-webui','--jinja','--no-repack']
    need((cp/'cmdline').read_bytes().split(b'\0')==[x.encode() for x in args]+[b''],'native exact args')
    fields=dict(x.split(':',1) for x in (cp/'status').read_text().splitlines() if ':' in x)
    need(int(fields['PPid'])==1 and fields['Uid'].split()==['65534']*4 and fields['NoNewPrivs'].strip()=='1' and int(fields['Seccomp_filters'])>=2,'native child controls')
    need(p.poll() is None and (cp/'stat').read_text().rsplit(')',1)[1].split()[19]==st,'native same live PID')
    return {'inner_pid':p.pid,'start_ticks':st,'exact_argv':True,'same_executable_inode':True}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
class Local:
    def __init__(self,nonce,p,deadline):
        self.p=p;self.key=nonce;self.deadline=deadline
        self.op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def call(self,path,data=None,timeout=30):
        need(path in ('/health','/apply-template','/tokenize','/completion'),'fixed endpoint')
        need(self.p.poll() is None and time.monotonic()<self.deadline,'native time/owner')
        req=urllib.request.Request('http://127.0.0.1:18080'+path,data=None if data is None else json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json','Accept':'application/json'})
        with self.op.open(req,timeout=min(timeout,max(.25,self.deadline-time.monotonic()))) as r:
            need(r.status==200,'native HTTP status');raw=r.read(1024**2+1);need(len(raw)<=1024**2,'native API response bound')
        return json.loads(raw)
SCHEMA={'type':'object','additionalProperties':False,'required':['decision','steps'],'properties':{'decision':{'type':'string','enum':['PLAN','CHAT','ASK','HOLD']},'steps':{'type':'array','maxItems':3,'items':{'type':'object','additionalProperties':False,'required':['tool','target'],'properties':{'tool':{'type':'string','enum':['READ_LOCAL','PUBLIC_RESEARCH','PROPOSE_CODE','CREATE_SOURCE','DRAFT_3D']},'target':{'type':'string','maxLength':180}}}}}}
def complete(api,case):
    plan=case['kind']=='plan';m=case['messages'];n=192 if plan else 128
    need(2<=len(m)<=8 and m[0]['role']=='system' and m[-1]['role']=='user','message scope')
    for x in m:
        need(set(x)=={'role','content'} and x['role'] in ('system','user','assistant') and type(x['content']) is str and 0<len(x['content'].encode())<=8192 and not any(k in x['content'] for k in ('<|im_start|>','<|im_end|>','<think>','</think>')),'literal message')
    r=api.call('/apply-template',{'messages':m,'chat_template_kwargs':{'enable_thinking':False}},timeout=20)
    prompt=r.get('prompt');need(type(prompt) is str and 0<len(prompt.encode())<=32768,'native template')
    cursor=0
    for x in m:
        wanted='<|im_start|>'+x['role']+'\n'
        i=prompt.find(wanted,cursor);need(i>=0,'render role boundary');j=prompt.find(x['content'],i+len(wanted));need(j>=0 and prompt.find('<|im_start|>',i+len(wanted),j)==-1,'render exact ordered literal');cursor=j+len(x['content'])
    need(prompt.rstrip('\r\n').endswith('<|im_start|>assistant\n<think></think>'),'official nonthinking suffix')
    need(prompt.count('<|im_start|>')==len(m)+1 and prompt.count('<|im_end|>')==len(m),'no extra role boundaries')
    ids=api.call('/tokenize',{'content':prompt,'add_special':True,'parse_special':True},timeout=20).get('tokens')
    need(isinstance(ids,list) and 1<=len(ids)<=2048-n and all(type(x) is int and x>=0 for x in ids),'native context budget')
    request={'prompt':ids,'n_predict':n,'temperature':1.0,'top_p':.95,'seed':case['seed'],'top_k':0,'min_p':0.0,'repeat_penalty':1.0,'stream':False,'cache_prompt':False,'return_tokens':True,'stop':[]}
    if plan:request['json_schema']=SCHEMA
    started=time.monotonic();z=api.call('/completion',request,timeout=80);elapsed=time.monotonic()-started
    out=z.get('content');need(type(out) is str and len(out.encode())<=16384 and '<think>' not in out and '</think>' not in out,'bounded visible final output')
    need(type(z.get('tokens_predicted')) is int and 0<=z['tokens_predicted']<=n and z.get('tokens_evaluated')==len(ids),'native token accounting')
    need(z.get('stop') is True and z.get('truncated') is False and z.get('stop_type') in ('eos','limit','word'),'native stop')
    settings=z.get('generation_settings',{});need(settings.get('n_predict')==n,'native output cap')
    timings=z.get('timings',{});need(timings.get('cache_n')==0 and timings.get('prompt_n')==len(ids),'native cache accounting')
    grammar_sha=None
    if plan:
        grammar=settings.get('grammar');need(type(grammar) is str and 0<len(grammar.encode())<=512*1024 and 'root ::=' in grammar and settings.get('grammar_lazy') is False,'native schema grammar')
        need(all(t in grammar for t in ('decision','steps','READ_LOCAL','PUBLIC_RESEARCH','PROPOSE_CODE','CREATE_SOURCE','DRAFT_3D')),'native schema literals');grammar_sha=hashlib.sha256(grammar.encode()).hexdigest()
    return {'id':case['id'],'arm':case.get('arm'),'kind':case['kind'],'seed':case['seed'],'text':out,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'token_sha256':hashlib.sha256(json.dumps(ids,separators=(',',':')).encode()).hexdigest(),'prompt_tokens':len(ids),'predicted_tokens':z['tokens_predicted'],'max_output':n,'stop_type':z['stop_type'],'generation_seconds':round(elapsed,3),'grammar_sha256':grammar_sha}
def main():
    global PHASE
    mode,nonce,child,case_json=sys.argv[1:];need(mode=='model' and len(nonce)==32,'args');case=json.loads(case_json)
    deadline=time.monotonic()+120
    need(os.getpid()==1 and os.getuid()==os.geteuid()==65534,'PID1 owner')
    need(Path('/proc/self/cgroup').read_text().strip()=='0::/' and cv('memory.max')==str(CAP) and cv('memory.swap.max')=='0' and cv('memory.oom.group')=='0' and cv('pids.max')=='64','hard cap')
    need(os.statvfs('/').f_flag&os.ST_RDONLY and os.statvfs(CG).f_flag&os.ST_RDONLY,'readonly')
    need(set(x.name for x in Path('/sys/class/net').iterdir())=={'lo'},'network none')
    with socket.socket() as sock:sock.settimeout(1);need(sock.connect_ex(('192.0.2.1',443)) in (101,113),'no route')
    need(int(status('CapEff'),16)==0 and status('NoNewPrivs')=='1' and not Path('/var/run/docker.sock').exists(),'no privileges')
    hs=lambda stage,identity=None:{'nonce':nonce,'mode':mode,'stage':stage,'identity':identity}
    snap([1],CAP,scope=hs('PARENT_START'))
    PHASE='ARCHIVE_VERIFY';server=prepare_runtime();snap([1],CAP,scope=hs('ARCHIVE_VERIFY'))
    PHASE='INITIAL_EXEC'
    # Server stdout/stderr are bounded private tmpfs logs, never read as commands
    # or published. Limit file size before child exec to fail closed.
    import resource
    def before():
        resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024,256*1024));install_child()
    # Readiness is still on stdout; runtime stdout/stderr remain pipes. Drain both
    # with a bounded trusted thread after launch, rather than a log file.
    p=subprocess.Popen([sys.executable,'-I','-c',child,mode,nonce],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=before)
    install()
    stop=__import__('threading').Event();log_failure=[]
    def drain():
        import selectors
        total=0
        with selectors.DefaultSelector() as sel:
            for f in (p.stdout,p.stderr):sel.register(f,selectors.EVENT_READ)
            while sel.get_map() and not stop.is_set():
                for k,_ in sel.select(.25):
                    b=os.read(k.fileobj.fileno(),4096)
                    if not b:sel.unregister(k.fileobj);continue
                    total+=len(b)
                    if total>256*1024:log_failure.append('bounded native diagnostics');p.kill();return
    t=None
    try:
        PHASE='CHILD_READY';row=child_read(p,10);need(row['phase']=='CHILD_READY' and row['nonce']==nonce and row['pid']==p.pid and all(row[x] for x in ('threads','fork_denied','spawn_denied','no_new_privs')) and row['filters']>=2,'child bound checks')
        row.pop('nonce');identity=child_identity(p,child,mode,nonce)
        before_file=file_stat()['file']
        emit({'phase':'READY','nonce':nonce,'mode':mode,'child':row,'trusted_child_identity':identity,'file_before':before_file,**snap([1,p.pid],CAP,scope=hs('READY',identity))})
        permit('READ',nonce)
        PHASE='MODEL_CHARGE';model_sha=model_charge();after_file=file_stat()['file'];need(after_file-before_file>=MODEL_SIZE,'full file charge')
        emit({'phase':'LIVE','nonce':nonce,'mode':mode,'subphase':'CHARGED','trusted_child_identity':child_identity(p,child,mode,nonce,identity),'model_sha256':model_sha,'file_before':before_file,'file_after':after_file,'file_delta':after_file-before_file,**snap([1,p.pid],CAP,scope=hs('CHARGED',identity))})
        permit('START',nonce);need(child_identity(p,child,mode,nonce,identity)==identity,'same child before exec');child_send(p,'RUN',nonce)
        t=__import__('threading').Thread(target=drain,daemon=True);t.start();api=Local(nonce,p,deadline)
        PHASE='MODEL_LOAD';started=time.monotonic()
        while True:
            need(p.poll() is None and not log_failure and time.monotonic()<deadline,'offline model startup')
            try:
                health=api.call('/health',timeout=2)
                if health.get('status')=='ok':break
            except (urllib.error.URLError,urllib.error.HTTPError,TimeoutError):pass
            time.sleep(.25)
        loaded=time.monotonic()-started;ni=native_identity(p,identity,nonce)
        emit({'phase':'LIVE','nonce':nonce,'mode':mode,'subphase':'LOADED','trusted_child_identity':ni,'load_seconds':round(loaded,3),**snap([1,p.pid],CAP,scope=hs('LOADED',ni))})
        permit('GENERATE',nonce)
        PHASE='MODEL_COMPLETION';proof=complete(api,case);need(not log_failure,'native diagnostics cap')
        ri=native_identity(p,identity,nonce)
        emit({'phase':'LIVE','nonce':nonce,'mode':mode,'subphase':'RESULT','trusted_child_identity':ri,'result':proof,**snap([1,p.pid],CAP,scope=hs('RESULT',ri))})
        permit('REAP',nonce)
        PHASE='CHILD_REAP';p.send_signal(signal.SIGINT);rc=p.wait(timeout=10)
        need(rc==0 and not log_failure,'native clean shutdown');stop.set();t.join(2);need(not t.is_alive(),'drain reaped')
        emit({'phase':'REAPED','nonce':nonce,'mode':mode,'child_exit':0,'accepted':True,'id':case['id'],'arm':case.get('arm'),**snap([1],CAP,scope=hs('REAPED'))})
        permit('FINAL',nonce);os._exit(0)
    finally:
        if p.poll() is None:p.kill();p.wait()
        stop.set()
        if t is not None:t.join(2)
GUARD_CODES={'GCC base copyright': 'P001', 'GOMP extraction checksum': 'P002', 'GOMP required symbols': 'P003', 'GOMP soname': 'P004', 'GOMP transitive library': 'P005', 'GOMP transitive symbols': 'P006', 'PID1 owner': 'P007', 'PR_SET_NO_NEW_PRIVS failed': 'P008', 'actual OOM event absent': 'P009', 'archive exact': 'P010', 'args': 'P011', 'bounded child output': 'P012', 'bounded visible final output': 'P013', 'case collision': 'P014', 'child bound checks': 'P015', 'child identity changed': 'P016', 'child identity stable': 'P017', 'child live': 'P018', 'child timeout': 'P019', 'deb ar exact structure': 'P020', 'deb ar magic': 'P021', 'deb ar member': 'P022', 'deb ar padding': 'P023', 'deb ar short header': 'P024', 'deb ar terminator': 'P025', 'deb control': 'P026', 'deb duplicate path': 'P027', 'deb duplicate root': 'P028', 'deb exact': 'P029', 'deb exact data inventory': 'P030', 'deb exact links': 'P031', 'deb exact stat': 'P032', 'deb link scope': 'P033', 'deb member count': 'P034', 'deb member under non-directory': 'P035', 'deb package identity': 'P036', 'deb root directory': 'P037', 'deb root literal': 'P038', 'deb symlink': 'P039', 'deb tar bytes': 'P040', 'deb tar member type': 'P041', 'deb tar path': 'P042', 'deb xz bound': 'P043', 'drain reaped': 'P044', 'elf architecture': 'P045', 'elf bounds': 'P046', 'elf dependency name': 'P047', 'elf dynamic table': 'P048', 'elf exact read': 'P049', 'elf interp path': 'P050', 'elf interpreter': 'P051', 'elf phdr': 'P052', 'elf soname': 'P053', 'elf string index': 'P054', 'elf string shape': 'P055', 'elf strings': 'P056', 'elf unique program': 'P057', 'elf vaddr': 'P058', 'elf vernaux chain': 'P059', 'elf verneed': 'P060', 'elf verneed chain': 'P061', 'elf version count': 'P062', 'elf version table': 'P063', 'events schema': 'P064', 'exact PID set': 'P065', 'exact child argv': 'P066', 'exact extracted dir': 'P067', 'exact extracted paths': 'P068', 'exact extracted regular': 'P069', 'exact extracted symlink': 'P070', 'exact image executable identity': 'P071', 'exact prior inventory': 'P072', 'exact reviewed GOMP inventory': 'P073', 'expanded size': 'P074', 'filter installation unproved': 'P075', 'fixed endpoint': 'P076', 'full file charge': 'P077', 'hard cap': 'P078', 'host permit': 'P079', 'link cycle': 'P080', 'link escapes archive': 'P081', 'link name': 'P082', 'link target missing/nonfile': 'P083', 'literal message': 'P084', 'member name/count': 'P085', 'member overflow': 'P086', 'member short': 'P087', 'member size': 'P088', 'member stream': 'P089', 'member type': 'P090', 'member under non-directory': 'P091', 'memory events': 'P092', 'message scope': 'P093', 'model exact SHA': 'P094', 'model exact stat': 'P095', 'native API response bound': 'P096', 'native HTTP status': 'P097', 'native cache accounting': 'P098', 'native child controls': 'P099', 'native child live': 'P100', 'native clean shutdown': 'P101', 'native context budget': 'P102', 'native diagnostics cap': 'P103', 'native exact args': 'P104', 'native executable': 'P105', 'native output cap': 'P106', 'native same live PID': 'P107', 'native same start': 'P108', 'native schema grammar': 'P109', 'native schema literals': 'P110', 'native stop': 'P111', 'native template': 'P112', 'native time/owner': 'P113', 'native token accounting': 'P114', 'network none': 'P115', 'no extra role boundaries': 'P116', 'no privileges': 'P117', 'no route': 'P118', 'official nonthinking suffix': 'P119', 'offline model startup': 'P120', 'peak bound': 'P121', 'readonly': 'P122', 'render exact ordered literal': 'P123', 'render role boundary': 'P124', 'same child before exec': 'P125', 'same owner child': 'P126', 'server hash': 'P127', 'special member mode': 'P128', 'x86_64 ABI only': 'P129'}
GUARD_CODES.update({'memory observation malformed':'P130','memory observation limits':'P131','memory observation scope':'P132'})
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
EXPECTED_GOMP=None # HOST_BINDS_EXACT_GOMP_PROOF
def failure_row(x):
    row={'phase':'PARENT_HOLD','milestone':PHASE,'error_type':type(x).__name__,'guard_code':guard_code(x),'errno':x.errno if isinstance(x,OSError) else None}
    if row['guard_code']=='P092' and MEMORY_HOLD_ACK is not None:row['hold_acknowledged']=MEMORY_HOLD_ACK
    return row
if __name__=='__main__':
    try:main()
    except Exception as x:
        emit(failure_row(x));os._exit(42)
