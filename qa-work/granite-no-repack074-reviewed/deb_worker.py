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
"runtime":("libgomp1_12.2.0-14+deb12u1_amd64.deb",
"https://deb.debian.org/debian/pool/main/g/gcc-12/libgomp1_12.2.0-14+deb12u1_amd64.deb",
115772,"48fec46bda7f5b1638b9e959889bfbc20491247d402d120bb152687eb48143d7",
frozenset({"deb.debian.org"}))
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
NAME='libgomp1_12.2.0-14+deb12u1_amd64.deb'
SIZE=115772
SHA='48fec46bda7f5b1638b9e959889bfbc20491247d402d120bb152687eb48143d7'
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
    global MILESTONE
    MILESTONE='DEB_AR'
    if strict:need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and path.stat().st_size==DEB_SIZE,'deb exact stat')
    raw=path.read_bytes()
    if strict:need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1 and len(raw)==DEB_SIZE and hashlib.sha256(raw).hexdigest()==DEB_SHA,'deb exact')
    ar=ar_payload(raw)
    MILESTONE='DEB_CONTROL'
    c,control_rows=untar(ar['control.tar.xz'],2*1024**2)
    need('control' in c and c['control'][0]['type']=='file','deb control')
    control=c['control'][1].decode('utf-8')
    fields=dict(x.split(': ',1) for x in control.splitlines() if ': ' in x and not x.startswith((' ','\t')))
    need(fields.get('Package')=='libgomp1' and fields.get('Version')==VER and fields.get('Architecture')=='amd64' and 'gcc-12-base (= '+VER+')' in fields.get('Depends','') and 'libc6 (>= 2.34)' in fields.get('Depends',''),'deb package identity')
    MILESTONE='DEB_DATA'
    d,data_rows=untar(ar['data.tar.xz'],2*1024**2)
    actual={n for n,(r,v) in d.items() if r['type']!='directory'}
    need(actual=={LIB,LINK,DOC},'deb exact data inventory')
    need(d[LIB][0]['type']=='file' and d[LINK][0]['type']=='symlink' and d[LINK][1]==LIB and d[DOC][0]['type']=='symlink' and d[DOC][1]=='usr/share/doc/gcc-12-base','deb exact links')
    lib=d[LIB][1]
    # Existing base copyright is exact matched GCC package document target.
    doc=Path('/usr/share/doc/gcc-12-base/copyright');need(doc.is_file() and hashlib.sha256(doc.read_bytes()).hexdigest()==expected_base['libraries']['libgcc_s.so.1']['copyright_sha256'],'GCC base copyright')
    # Parse a temporary nonexecuting file only; do not extract control scripts.
    MILESTONE='DEB_ELF'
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
def action(stage):
    global MILESTONE
    if stage=='acquire':
        MILESTONE='ACQUIRE_RUNTIME'
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()):run('runtime')
        return {'sha256':SHA,'bytes':SIZE,'artifact':NAME}
    return inspect_deb(Path('/input')/NAME,EXPECTED_BASE)[0]
GUARD_CODES={'GCC base copyright': 'G001', 'GOMP required symbols': 'G002', 'GOMP soname': 'G003', 'GOMP transitive library': 'G004', 'GOMP transitive symbols': 'G005', 'PR_SET_NO_NEW_PRIVS failed': 'G006', 'acquisition gate': 'G007', 'archive exact': 'G008', 'artifact SHA/size mismatch': 'G009', 'artifact exceeded bound': 'G010', 'bounded output': 'G011', 'case collision': 'G012', 'deb ar exact structure': 'G013', 'deb ar magic': 'G014', 'deb ar member': 'G015', 'deb ar padding': 'G016', 'deb ar short header': 'G017', 'deb ar terminator': 'G018', 'deb control': 'G019', 'deb duplicate path': 'G020', 'deb duplicate root': 'G021', 'deb exact': 'G022', 'deb exact data inventory': 'G023', 'deb exact links': 'G024', 'deb exact stat': 'G025', 'deb link scope': 'G026', 'deb member count': 'G027', 'deb member under non-directory': 'G028', 'deb package identity': 'G029', 'deb root directory': 'G030', 'deb root literal': 'G031', 'deb symlink': 'G032', 'deb tar bytes': 'G033', 'deb tar member type': 'G034', 'deb tar path': 'G035', 'deb xz bound': 'G036', 'dedicated private output': 'G037', 'elf architecture': 'G038', 'elf bounds': 'G039', 'elf dependency name': 'G040', 'elf dynamic table': 'G041', 'elf exact read': 'G042', 'elf interp path': 'G043', 'elf interpreter': 'G044', 'elf phdr': 'G045', 'elf soname': 'G046', 'elf string index': 'G047', 'elf string shape': 'G048', 'elf strings': 'G049', 'elf unique program': 'G050', 'elf vaddr': 'G051', 'elf vernaux chain': 'G052', 'elf verneed': 'G053', 'elf verneed chain': 'G054', 'elf version count': 'G055', 'elf version table': 'G056', 'expanded size': 'G057', 'explicit acquisition review missing': 'G058', 'filter installation unproved': 'G059', 'fresh destination only': 'G060', 'hard cap': 'G061', 'link cycle': 'G062', 'link escapes archive': 'G063', 'link name': 'G064', 'link target missing/nonfile': 'G065', 'member name/count': 'G066', 'member overflow': 'G067', 'member short': 'G068', 'member size': 'G069', 'member stream': 'G070', 'member type': 'G071', 'member under non-directory': 'G072', 'memory bound/events': 'G073', 'memory events': 'G074', 'missing exact ACK': 'G075', 'network': 'G076', 'network route': 'G077', 'no Docker socket': 'G078', 'no privileges': 'G079', 'nonroot PID1': 'G080', 'nonroot private PID': 'G081', 'peak': 'G082', 'preexisting memory events': 'G083', 'private cgroup': 'G084', 'privileges': 'G085', 'read-only root/cgroup': 'G086', 'readonly': 'G087', 'response size': 'G088', 'server hash': 'G089', 'sole PID': 'G090', 'special member mode': 'G091', 'stage/nonce': 'G092', 'start permit': 'G093', 'unexpected encoding': 'G094', 'unexpected link count': 'G095', 'unreviewed URL': 'G096', 'unreviewed or excessive redirect': 'G097', 'unreviewed response': 'G098', 'x86_64 ABI only': 'G099'}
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
