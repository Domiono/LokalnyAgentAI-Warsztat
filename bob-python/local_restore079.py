"""One reviewed local stored-ZIP snapshot, restored only to a new directory."""
import ctypes, hashlib, hmac, io, json, os, re, secrets, shutil, stat, struct, tempfile, time, unicodedata, zipfile, zlib
from pathlib import Path
import local_bundle069 as bundle
import docx_review076

ACTIONS={"restore079_offer","restore079_commit","restore079_discard"}
CAP=bundle.ZIP_CAP
HOLD="Nie potwierdzono bezpiecznego zakresu przywrócenia. Wybierz ZIP i nowy katalog ponownie."
def need(ok):
    if not ok:raise ValueError(HOLD)
def sha(b):return hashlib.sha256(b).hexdigest()
HEX=re.compile(r"[0-9a-f]{64}")
# Untrusted application data remains inert; no archives within archives or
# executable programs beyond source text already allowed by the local bundle.
EXT=bundle.EXT-{".zip"}
def member_ok(s):
    if not bundle.valid_path(s) or Path(s).suffix.lower() not in EXT:return False
    # App-private/state/credential names are not a portable project schema.
    return not any(re.search(r"(?i)(?:^|[_. -])(?:keystore|credential|secret|password|token|private[_-]?key|chat[_-]?history|private[_-]?agent|memory\.sqlite)(?:$|[_. -])",p) for p in s.split("/"))

def inspect(raw):
    need(type(raw)is bytes and 22<=len(raw)<=CAP and raw[:4]==b"PK\x03\x04")
    from zip_metadata056 import inspect as metadata
    try:
        stats=metadata(lambda off,n:raw[off:off+n],len(raw))
        need(1<=stats[0]<=6 and stats[1]==0 and stats[2]==stats[3] and stats[3]<=bundle.CAP and not any(stats[4:]))
        need(raw[-22:-18]==b"PK\x05\x06" and raw[-2:]==b"\x00\x00")
        cd_offset=struct.unpack_from("<I",raw,len(raw)-6)[0]
        inventory=[];payload={};nodes={};offset=0
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist();need(not z.comment and len(infos)==stats[0] and bundle.exact([i.filename for i in infos]))
            for i in infos:
                n=i.filename;need(member_ok(n) and i.orig_filename==n and not i.comment and not i.extra and i.header_offset==offset)
                need(i.flag_bits in (0,0x800) and i.compress_type==zipfile.ZIP_STORED and 0<=i.file_size<=bundle.FILE_CAP and i.compress_size==i.file_size)
                need(stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG) and not (i.external_attr&0x410)) # DOS directory/reparse
                parts=n.split("/")
                for j in range(1,len(parts)+1):
                    p="/".join(parts[:j]);k=unicodedata.normalize("NFC",p).casefold();kind="file" if j==len(parts) else "dir"
                    need(k not in nodes or nodes[k]==(p,kind) and kind=="dir");nodes[k]=(p,kind)
                need(raw[offset:offset+4]==b"PK\x03\x04" and offset+30<=cd_offset)
                _,ver,flags,method,_,_,crc,cs,us,nl,xl=struct.unpack_from("<IHHHHHIIIHH",raw,offset)
                start=offset+30+nl+xl;end=start+cs
                encoded=n.encode("utf-8" if flags&0x800 else "ascii")
                need(flags==i.flag_bits and method==i.compress_type and crc==i.CRC and cs==us==i.file_size and xl==0 and raw[offset+30:offset+30+nl]==encoded and end<=cd_offset)
                b=z.read(i);need(b==raw[start:end] and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC)
                bundle.check_text(n,b)
                inventory.append({"path":n,"size":len(b),"crc32":f"{i.CRC:08x}","sha256":sha(b)})
                payload[n]=b;offset=end
            need(offset==cd_offset)
        marker={"kind":bundle.KEY,"project":"0"*64,"request_sha":"0"*64,"entries":[{"path":x["path"],"size":x["size"],"sha":x["sha256"]} for x in inventory],"archive_sha":sha(raw)}
        need(bundle.valid_archive(raw,marker))
        return inventory,payload
    except (OSError,ValueError,TypeError,UnicodeError,RuntimeError,zipfile.BadZipFile,struct.error,OverflowError):
        raise ValueError(HOLD) from None

def plain_dir(p):
    t=p.stat(follow_symlinks=False)
    need(stat.S_ISDIR(t.st_mode) and not p.is_symlink() and not (getattr(t,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400)))
    need(type(t.st_dev)is int and type(t.st_ino)is int and t.st_ino>0)
    return t.st_dev,t.st_ino

def parent_snapshot(value):
    need(type(value)is str and 1<=len(value)<=220 and value==value.strip() and not any(ord(c)<32 for c in value))
    p=Path(value);need(p.is_absolute() and p!=Path(p.anchor) and ".." not in p.parts)
    if os.name=="nt":
        need(re.fullmatch(r"[A-Za-z]:\\",p.anchor) is not None)
        need(ctypes.windll.kernel32.GetDriveTypeW(p.anchor)==3) # local fixed drive only
    else:need(os.name=="posix" and p.anchor=="/")
    need(p.resolve(strict=True)==p)
    return p,tuple((str(q),plain_dir(q)) for q in reversed((p,*p.parents)))

def dest_snapshot(value,name,state):
    need(type(name)is str and bundle.PART.fullmatch(name) is not None and name==name.strip(" .") and not re.fullmatch(r"(?i)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",name))
    need(bundle.valid_path(name+".txt"))
    parent,ids=parent_snapshot(value);destination=parent/name
    need(parent!=state.w.root and not parent.is_relative_to(state.w.root))
    private=Path.home()/"LocalAgent"
    need(not parent.is_relative_to(private) and not destination.is_relative_to(private))
    # No path reuse, even existing empty directories or symlinks.
    need(not os.path.lexists(destination))
    with os.scandir(parent) as entries:
        for i,x in enumerate(entries):
            need(i<2000 and bundle.norm_path(x.name)!=bundle.norm_path(name))
    return parent,ids,destination

def same_parent(p,ids):
    need(parent_snapshot(str(p))==(p,ids))

def no_replace(src,dst):
    if os.name=="nt":
        os.rename(src,dst) # Windows fails if destination already exists.
    elif os.name=="posix" and os.uname().sysname=="Linux":
        # Actual host-only proof, not a Linux product support promise.
        f=ctypes.CDLL(None,use_errno=True).renameat2
        f.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);f.restype=ctypes.c_int
        if f(-100,os.fsencode(src),-100,os.fsencode(dst),1)!=0:
            e=ctypes.get_errno();raise OSError(e,os.strerror(e))
    else:raise ValueError(HOLD)

def stage_publish(parent,ids,dst,inventory,payload):
    same_parent(parent,ids);need(not os.path.lexists(dst))
    stage=Path(tempfile.mkdtemp(prefix=".bob-restore079-",dir=parent)); stage_id=plain_dir(stage)
    published=False
    try:
        for i in inventory:
            same_parent(parent,ids);need(plain_dir(stage)==stage_id)
            p=stage.joinpath(*i["path"].split("/"));p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as f:f.write(payload[i["path"]]);f.flush();os.fsync(f.fileno())
        actual={};seen_dirs=set();want_dirs={str(q).replace(os.sep,"/") for i in inventory for q in Path(i["path"]).parents if q!=Path(".")}
        want={i["path"]:(i["size"],i["sha256"],i["crc32"]) for i in inventory}
        # Verify exact files and exact implicit directories; bounded walk,
        # no traversal of links or unexpected extra empty directories.
        todo=[stage];count=0
        while todo:
            d=todo.pop()
            with os.scandir(d) as scan:
                for e in scan:
                    count+=1;need(count<=len(want)+len(want_dirs))
                    p=Path(e.path);rel=p.relative_to(stage).as_posix()
                    # Windows DirEntry.stat reports zero st_dev/st_ino;
                    # obtain the fresh no-follow filesystem identity instead.
                    t=os.stat(p,follow_symlinks=False)
                    reparse=getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400)
                    need(not e.is_symlink() and not stat.S_ISLNK(t.st_mode) and not (getattr(t,"st_file_attributes",0)&reparse))
                    need(type(t.st_dev)is int and type(t.st_ino)is int and t.st_ino>0)
                    if stat.S_ISDIR(t.st_mode):
                        need(rel in want_dirs and rel not in seen_dirs);seen_dirs.add(rel);todo.append(p);continue
                    need(stat.S_ISREG(t.st_mode) and rel in want and t.st_size==want[rel][0])
                    identity=(t.st_dev,t.st_ino,t.st_size)
                    def same_file(st):
                        return stat.S_ISREG(st.st_mode) and not (getattr(st,"st_file_attributes",0)&reparse) and (st.st_dev,st.st_ino,st.st_size)==identity
                    with p.open("rb") as f:
                        need(same_file(os.fstat(f.fileno())))
                        b=f.read(bundle.FILE_CAP+1)
                        need(same_file(os.fstat(f.fileno())) and same_file(os.stat(p,follow_symlinks=False)))
                    actual[rel]=(len(b),sha(b),f"{zlib.crc32(b)&0xffffffff:08x}")
        need(actual==want and seen_dirs==want_dirs)
        same_parent(parent,ids);need(plain_dir(stage)==stage_id and not os.path.lexists(dst))
        no_replace(stage,dst);published=True
    finally:
        if not published:
            # Remove only our uniquely created, still-identical staging tree.
            same_parent(parent,ids);need(plain_dir(stage)==stage_id)
            shutil.rmtree(stage)

class Session:
    def __init__(self,state,clock=time.monotonic):
        self.state=state;self.clock=clock;self.active=None
    def retire_if_changed(self):
        a=self.active
        if a is None:return
        try:need(self.clock()<=a["expires"] and docx_review076.current(self.state)==a["scope"])
        except (ValueError,OSError):self.active=None
    def check(self,token,phase):
        a=self.active
        need(a is not None and type(token)is str and hmac.compare_digest(token,a["token"]))
        try:
            need(self.clock()<=a["expires"] and phase==a["phase"] and docx_review076.current(self.state)==a["scope"])
            need(dest_snapshot(str(a["parent"]),a["dest"].name,self.state)==(a["parent"],a["ids"],a["dest"]))
        except (ValueError,OSError):self.active=None;raise ValueError(HOLD) from None
        return a
    def offer(self,d):
        self.active=None
        need(set(d)=={"name","size","parent","folder","confirmation"} and d["confirmation"] is True)
        name=d["name"];size=d["size"]
        need(type(name)is str and "/" not in name and bundle.valid_path(name) and name.lower().endswith(".zip") and type(size)is int and 22<=size<=CAP)
        parent,ids,dest=dest_snapshot(d["parent"],d["folder"],self.state);scope=docx_review076.current(self.state)
        self.active={"phase":"offer","token":secrets.token_urlsafe(24),"expires":self.clock()+120,"scope":scope,"parent":parent,"ids":ids,"dest":dest,"name":name,"size":size}
        return {"phase":"offer","token":self.active["token"],"size":size,"name":name,"destination":str(dest),"notice":"Wybrana lokalna kopia. Następnie sprawdź dokładne pliki; jeszcze niczego nie zapisano."}
    def attachment_check(self,token,size,digest):
        a=self.check(token,"offer");need(size==a["size"] and type(digest)is str and HEX.fullmatch(digest))
    def attachment_bytes(self,token,size,digest,raw):
        self.attachment_check(token,size,digest);a=self.active;self.active=None
        need(type(raw)is bytes and len(raw)==size and hmac.compare_digest(sha(raw),digest))
        inventory,_=inspect(raw)
        need(docx_review076.current(self.state)==a["scope"])
        a.update(phase="review",token=secrets.token_urlsafe(24),expires=self.clock()+120,raw=raw,inventory=inventory,archive_sha=digest)
        review={"destination":str(a["dest"]),"archive_sha256":digest,"entries":inventory}
        a["review_sha"]=sha(json.dumps(review,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())
        self.active=a
        return {"phase":"review","token":a["token"],"review_sha":a["review_sha"],**review,"notice":"To wybrane bajty, nie podpis autentyczności. Nie uruchamiam kodu ani nie przenoszę ustawień. Zapis wymaga osobnego potwierdzenia."}
    def commit(self,d):
        need(set(d)=={"token","review_sha","confirmation"} and d["confirmation"] is True)
        a=self.check(d["token"],"review");self.active=None
        need(type(d["review_sha"])is str and hmac.compare_digest(d["review_sha"],a["review_sha"]))
        need(sha(a["raw"])==a["archive_sha"]);entries,payload=inspect(a["raw"]);need(entries==a["inventory"])
        need(docx_review076.current(self.state)==a["scope"])
        stage_publish(a["parent"],a["ids"],a["dest"],entries,payload)
        return {"phase":"done","destination":str(a["dest"]),"archive_sha256":a["archive_sha"],"entries":entries,"notice":"Zapisano zweryfikowane pliki w nowym katalogu. Nie otworzyłem projektu ani nie uruchomiłem kodu."}
    def discard(self,d):
        need(set(d)=={"token"});a=self.active
        need(a is not None and type(d["token"])is str and hmac.compare_digest(d["token"],a["token"]))
        self.active=None;return {"phase":"idle","notice":"Odrzucono. Niczego nie zapisano."}
def session(s):
    x=getattr(s,"_restore079",None)
    if x is None:x=s._restore079=Session(s)
    return x
def action(s,name,d):
    x=session(s)
    try:return {"restore079_offer":x.offer,"restore079_commit":x.commit,"restore079_discard":x.discard}[name](d)
    except (ValueError,OSError,AttributeError,TypeError):raise ValueError(HOLD) from None
