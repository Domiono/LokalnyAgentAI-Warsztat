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
def need(v,m):
    if not v:raise RuntimeError(m)
def cv(n):return (CG/n).read_text().strip()
def snap(ids,cap,negative=False):
    ev={k:int(v) for k,v in (s.split() for s in cv('memory.events').splitlines())}
    need(set(ev)=={'high','low','max','oom','oom_group_kill','oom_kill','sock_throttled'},'events schema')
    if negative:need(ev['oom']>=1 and ev['oom_kill']>=1,'actual OOM event absent')
    else:need(all(x==0 for x in ev.values()),'memory events')
    peak=int(cv('memory.peak'));need(peak<=cap,'peak bound')
    need({int(x) for x in cv('cgroup.procs').split()}==set(ids),'exact PID set')
    return {'events':ev,'peak':peak,'cap':cap,'swap':0,'group':0,'pids':sorted(ids),'parent_filters':int(status('Seccomp_filters'))}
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
def collect_version(p):
    import selectors
    data={'stdout':bytearray(),'stderr':bytearray()}
    end=time.monotonic()+15
    with selectors.DefaultSelector() as sel:
        for name,f in (('stdout',p.stdout),('stderr',p.stderr)):sel.register(f,selectors.EVENT_READ,name)
        while sel.get_map():
            remaining=end-time.monotonic();need(remaining>0,'version timeout')
            for k,_ in sel.select(timeout=min(.25,remaining)):
                b=os.read(k.fileobj.fileno(),4096)
                if not b:sel.unregister(k.fileobj);continue
                data[k.data].extend(b);need(len(data[k.data])<=16384,'version output limit')
    need(p.wait(timeout=2)==0,'native version exit')
    out=bytes(data['stdout'])+bytes(data['stderr'])
    matches=re.findall(rb'(?m)^version: ([A-Za-z0-9.+_-]{1,80}) \(build 13368, commit ([0-9a-f]{7,40})\)\r?$',out)
    need(len(matches)==1 and b'7b923e60af99239b876f33c192b736623ab573cf'.startswith(matches[0][1]),'native version identity')
    return {'version_tag':'b13368','commit_prefix':'7b923e6','stdout_bytes':len(data['stdout']),'stderr_bytes':len(data['stderr']),'stdout_sha256':hashlib.sha256(data['stdout']).hexdigest(),'stderr_sha256':hashlib.sha256(data['stderr']).hexdigest()}
def main():
    global PHASE
    mode,nonce,child=sys.argv[1:];need(mode=='version' and len(nonce)==32,'args')
    need(os.getpid()==1 and os.getuid()==os.geteuid()==65534,'PID1 owner')
    need(Path('/proc/self/cgroup').read_text().strip()=='0::/' and cv('memory.max')==str(CAP) and cv('memory.swap.max')=='0' and cv('memory.oom.group')=='0' and cv('pids.max')=='64','hard cap')
    need(os.statvfs('/').f_flag&os.ST_RDONLY and os.statvfs(CG).f_flag&os.ST_RDONLY,'readonly')
    need(set(x.name for x in Path('/sys/class/net').iterdir())=={'lo'},'network none')
    with socket.socket() as sock:
        sock.settimeout(1);need(sock.connect_ex(('192.0.2.1',443)) in (101,113),'no route')
    need(int(status('CapEff'),16)==0 and status('NoNewPrivs')=='1' and not Path('/var/run/docker.sock').exists(),'no privileges')
    snap([1],CAP)
    PHASE='ARCHIVE_VERIFY';server=prepare_runtime();snap([1],CAP)
    PHASE='INITIAL_EXEC'
    p=subprocess.Popen([sys.executable,'-I','-c',child,mode,nonce],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=install_child)
    install()
    try:
        PHASE='CHILD_READY'
        row=child_read(p,10);need(row['phase']=='CHILD_READY' and row['nonce']==nonce and row['pid']==p.pid and all(row[x] for x in ('threads','fork_denied','spawn_denied','no_new_privs')) and row['filters']>=2,'child bound checks')
        row.pop('nonce')
        identity=child_identity(p,child,mode,nonce)
        emit({'phase':'READY','nonce':nonce,'mode':mode,'child':row,'trusted_child_identity':identity,'server_sha256':server,'gomp_sha256':EXPECTED_GOMP['lib_sha256'],**snap([1,p.pid],CAP)})
        permit('START',nonce);need(child_identity(p,child,mode,nonce,identity)==identity,'same child before exec');child_send(p,'RUN',nonce)
        PHASE='CHILD_REAP';proof=collect_version(p)
        emit({'phase':'REAPED','nonce':nonce,'mode':mode,'child_exit':0,'accepted':True,'version':proof,'server_sha256':server,'gomp_sha256':EXPECTED_GOMP['lib_sha256'],**snap([1],CAP)})
        permit('FINAL',nonce);os._exit(0)
    finally:
        if p.poll() is None:p.kill();p.wait()
GUARD_CODES={'GCC base copyright': 'P001', 'GOMP extraction checksum': 'P002', 'GOMP required symbols': 'P003', 'GOMP soname': 'P004', 'GOMP transitive library': 'P005', 'GOMP transitive symbols': 'P006', 'PID1 owner': 'P007', 'PR_SET_NO_NEW_PRIVS failed': 'P008', 'actual OOM event absent': 'P009', 'archive exact': 'P010', 'args': 'P011', 'bounded child output': 'P012', 'case collision': 'P013', 'child bound checks': 'P014', 'child identity changed': 'P015', 'child identity stable': 'P016', 'child live': 'P017', 'child timeout': 'P018', 'deb ar exact structure': 'P019', 'deb ar magic': 'P020', 'deb ar member': 'P021', 'deb ar padding': 'P022', 'deb ar short header': 'P023', 'deb ar terminator': 'P024', 'deb control': 'P025', 'deb duplicate path': 'P026', 'deb duplicate root': 'P027', 'deb exact': 'P028', 'deb exact data inventory': 'P029', 'deb exact links': 'P030', 'deb exact stat': 'P031', 'deb link scope': 'P032', 'deb member count': 'P033', 'deb member under non-directory': 'P034', 'deb package identity': 'P035', 'deb root directory': 'P036', 'deb root literal': 'P037', 'deb symlink': 'P038', 'deb tar bytes': 'P039', 'deb tar member type': 'P040', 'deb tar path': 'P041', 'deb xz bound': 'P042', 'elf architecture': 'P043', 'elf bounds': 'P044', 'elf dependency name': 'P045', 'elf dynamic table': 'P046', 'elf exact read': 'P047', 'elf interp path': 'P048', 'elf interpreter': 'P049', 'elf phdr': 'P050', 'elf soname': 'P051', 'elf string index': 'P052', 'elf string shape': 'P053', 'elf strings': 'P054', 'elf unique program': 'P055', 'elf vaddr': 'P056', 'elf vernaux chain': 'P057', 'elf verneed': 'P058', 'elf verneed chain': 'P059', 'elf version count': 'P060', 'elf version table': 'P061', 'events schema': 'P062', 'exact PID set': 'P063', 'exact child argv': 'P064', 'exact extracted dir': 'P065', 'exact extracted paths': 'P066', 'exact extracted regular': 'P067', 'exact extracted symlink': 'P068', 'exact image executable identity': 'P069', 'exact prior inventory': 'P070', 'exact reviewed GOMP inventory': 'P071', 'expanded size': 'P072', 'filter installation unproved': 'P073', 'hard cap': 'P074', 'host permit': 'P075', 'link cycle': 'P076', 'link escapes archive': 'P077', 'link name': 'P078', 'link target missing/nonfile': 'P079', 'member name/count': 'P080', 'member overflow': 'P081', 'member short': 'P082', 'member size': 'P083', 'member stream': 'P084', 'member type': 'P085', 'member under non-directory': 'P086', 'memory events': 'P087', 'native version exit': 'P088', 'native version identity': 'P089', 'network none': 'P090', 'no privileges': 'P091', 'no route': 'P092', 'peak bound': 'P093', 'readonly': 'P094', 'same child before exec': 'P095', 'same owner child': 'P096', 'server hash': 'P097', 'special member mode': 'P098', 'version output limit': 'P099', 'version timeout': 'P100', 'x86_64 ABI only': 'P101'}
def guard_code(x):
    return GUARD_CODES.get(x.args[0],'UNKNOWN_FIXED_TYPE') if type(x) is RuntimeError and len(x.args)==1 and type(x.args[0]) is str else 'UNKNOWN_FIXED_TYPE'
EXPECTED_GOMP=None # HOST_BINDS_EXACT_GOMP_PROOF
if __name__=='__main__':
    try:main()
    except Exception as x:
        emit({'phase':'PARENT_HOLD','milestone':PHASE,'error_type':type(x).__name__,'guard_code':guard_code(x),'errno':x.errno if isinstance(x,OSError) else None});os._exit(42)
