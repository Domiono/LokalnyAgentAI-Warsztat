"""Rebuilt isolated offline retrieval, HOLD. No model, no answer, no execution."""
from dataclasses import dataclass
from pathlib import Path
import hashlib, json, os, re, sqlite3, stat, unicodedata

MAX_FILES=24; MAX_BYTES=128*1024; MAX_SECTIONS=128
def sha(data): return hashlib.sha256(data).hexdigest()
def canonical(value): return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def norm(s): return ''.join(c for c in unicodedata.normalize("NFD",s.casefold().replace("ł","l")) if unicodedata.category(c)!="Mn")
STOP=set(norm("a ale bo by czy co do gdzie i ile jak jaka jaki jakie jest jeżeli lub ma na o od oraz po pod przez są sie się to w we z za ze że który która które").split())
def keys(s): return tuple(dict.fromkeys(w[:4] for w in re.findall("[a-z0-9]+",norm(s)) if len(w)>=2 and w not in STOP))
def checked_path(p):
    if not isinstance(p,str) or len(p)>240 or re.search(r'[\\:\x00]',p): raise ValueError("path")
    parts=p.split('/')
    if any(not x or x.startswith('.') for x in parts) or Path(p).suffix.lower() not in {'.md','.txt','.py','.gd'}: raise ValueError("path")
    return parts

class LocalReader:
    """Host-owned POSIX descriptor-confined reader; no native Android/Windows claim."""
    def __init__(self,root):self.root=Path(root).absolute()
    def root_fd(self):
        if not hasattr(os,"O_NOFOLLOW") or os.open not in os.supports_dir_fd:raise ValueError("no safe reader")
        # Walk absolute path using nofollow directory descriptors rather than trust symlink resolution.
        fd=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
        try:
            for part in self.root.parts[1:]:
                nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                os.close(fd);fd=nxt
            return fd
        except BaseException:
            os.close(fd);raise
    def identity(self):
        fd=self.root_fd()
        try:
            s=os.fstat(fd);return sha(canonical([s.st_dev,s.st_ino,str(self.root)]))
        finally:os.close(fd)
    def read(self,p):
        parts=checked_path(p);fd=self.root_fd()
        try:
            for part in parts[:-1]:
                nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                os.close(fd);fd=nxt
            f=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
            try:
                before=os.fstat(f)
                if not stat.S_ISREG(before.st_mode) or before.st_size>MAX_BYTES:raise ValueError("source bound")
                with os.fdopen(f,'rb',closefd=False) as handle:b=handle.read(MAX_BYTES+1)
                after=os.fstat(f);current=os.stat(parts[-1],dir_fd=fd,follow_symlinks=False)
                ident=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
                if len(b)>MAX_BYTES or len(b)!=before.st_size or ident(before)!=ident(after) or ident(after)!=ident(current):raise ValueError("changed during read")
                if '\x00' in b.decode('utf-8','strict'):raise ValueError("binary")
                return b
            finally:os.close(f)
        finally:os.close(fd)

@dataclass(frozen=True)
class Scope:
    # Internal trusted host object, not deserializable model/provider arguments.
    project:str
    reader:LocalReader
    manifest:tuple[str,...]
    authorized:bool

def scope_key(s):
    if type(s) is not Scope or s.authorized is not True or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',s.project) or type(s.manifest) is not tuple or not 1<=len(s.manifest)<=MAX_FILES or len(set(s.manifest))!=len(s.manifest): raise ValueError("scope")
    for p in s.manifest:checked_path(p)
    return sha(canonical([s.project,s.reader.identity(),list(s.manifest)]))

def split_sections(p,b):
    # Source byte and one-based line ranges; no newline normalization.
    lines=b.splitlines(keepends=True)
    offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    heads=[]
    if Path(p).suffix.lower() in {'.md','.py','.gd'}:
        for i,line in enumerate(lines):
            m=re.fullmatch(r'#{1,6}\s+(.{1,160})',line.decode('utf-8').rstrip('\r\n'))
            if m:heads.append((i,m.group(1)))
    if not heads or heads[0][0]!=0:heads.insert(0,(0,"Początek"))
    if len(heads)>MAX_SECTIONS:raise ValueError("section bound")
    for j,(i,title) in enumerate(heads):
        end=heads[j+1][0] if j+1<len(heads) else len(lines)
        raw=b[offsets[i]:offsets[end]]
        if raw:yield dict(section=title,line_start=i+1,line_end=end,byte_start=offsets[i],byte_end=offsets[end],span_sha=sha(raw),text=raw.decode('utf-8'))

class Index:
    def __init__(self,db):
        self.db=sqlite3.connect(db)
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.execute("CREATE TABLE IF NOT EXISTS scopes(project TEXT PRIMARY KEY,manifest_sha TEXT,reader_sha TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS source(project TEXT,ordinal INT,digest TEXT,PRIMARY KEY(project,ordinal))")
        self.db.execute("CREATE TABLE IF NOT EXISTS section(id INTEGER PRIMARY KEY,project TEXT,ordinal INT,first_line INT,last_line INT,start_byte INT,end_byte INT,span_sha TEXT)")
        self.db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS terms USING fts4(tokens,tokenize=unicode61)")
    def close(self):self.db.close()
    def snapshot(self,s):
        docs={};sections={}
        for i,p in enumerate(s.manifest):
            b=s.reader.read(p);docs[i]=sha(b)
            for section in split_sections(p,b):
                k=(i,section["byte_start"],section["byte_end"])
                if k in sections:raise ValueError("duplicate span")
                sections[k]=section
        if len(sections)>MAX_SECTIONS:raise ValueError("section bound")
        return docs,sections
    def rebuild(self,s):
        identity=scope_key(s);reader_id=s.reader.identity()
        previous=self.db.execute("SELECT reader_sha FROM scopes WHERE project=?",(s.project,)).fetchone()
        if previous is not None and previous!=(reader_id,):raise ValueError("foreign root")
        docs,sections=self.snapshot(s)
        if scope_key(s)!=identity:raise ValueError("root changed")
        with self.db:
            self.db.execute("DELETE FROM terms WHERE docid IN (SELECT id FROM section WHERE project=?)",(s.project,))
            self.db.execute("DELETE FROM section WHERE project=?",(s.project,))
            self.db.execute("DELETE FROM source WHERE project=?",(s.project,))
            self.db.execute("INSERT OR REPLACE INTO scopes VALUES (?,?,?)",(s.project,identity,reader_id))
            self.db.executemany("INSERT INTO source VALUES (?,?,?)",[(s.project,i,h) for i,h in docs.items()])
            for (i,start,end),rec in sections.items():
                cur=self.db.execute("INSERT INTO section(project,ordinal,first_line,last_line,start_byte,end_byte,span_sha) VALUES(?,?,?,?,?,?,?)",(s.project,i,rec['line_start'],rec['line_end'],start,end,rec['span_sha']))
                self.db.execute("INSERT INTO terms(docid,tokens) VALUES(?,?)",(cur.lastrowid,' '.join(keys(rec['text']))))
        return len(sections)
    def lookup(self,s,question):
        held=lambda why:dict(status=why,candidates=[],truth_verified=False,execution_authority=False)
        if type(s) is not Scope or s.authorized is not True:return held("hold")
        try:
            identity=scope_key(s)
            if self.db.execute("SELECT manifest_sha FROM scopes WHERE project=?",(s.project,)).fetchone()!=(identity,):return held("hold")
            if not isinstance(question,str) or len(question)>500:return held("hold")
            kt=set(keys(question))
            if not 2<=len(kt)<=32:return held("none")
            # Independently complete current manifest, source/read/span verification.
            # The index is a disposable candidate accelerator, never a trusted historical receipt.
            docs,sections=self.snapshot(s)
            if scope_key(s)!=identity:return held("stale")
            if dict(self.db.execute("SELECT ordinal,digest FROM source WHERE project=?",(s.project,)))!=docs:return held("stale")
            seen={}
            rows=self.db.execute("SELECT c.id,c.ordinal,c.first_line,c.last_line,c.start_byte,c.end_byte,c.span_sha,f.tokens FROM section c LEFT JOIN terms f ON f.docid=c.id WHERE c.project=?",(s.project,)).fetchall()
            byid={}
            for id,i,l,r,start,end,d,found in rows:
                k=(i,start,end);rec=sections.get(k)
                if not rec or k in seen or (l,r,d,found)!=(rec['line_start'],rec['line_end'],rec['span_sha'],' '.join(keys(rec['text']))):return held("stale")
                seen[k]=id;byid[id]=k
            if set(seen)!=set(sections):return held("stale")
            query=' OR '.join('"'+w+'"' for w in sorted(kt))
            hits={r[0] for r in self.db.execute("SELECT c.id FROM terms f JOIN section c ON c.id=f.docid WHERE terms MATCH ? AND c.project=?",(query,s.project))}
            expected={id for id,k in byid.items() if kt&set(keys(sections[k]['text']))}
            if hits!=expected:return held("stale")
        except (OSError,ValueError,TypeError,sqlite3.Error):return held("stale")
        scored=[];related=[]
        for id in hits:
            k=byid[id];rec=sections[k];n=len(kt&set(keys(rec['text'])))
            item=(n,k,rec)
            related.append(item)
            if n>=2 and n*5>=3*len(kt):scored.append(item)
        if not scored:return held("none")
        scored.sort(key=lambda t:(-t[0],t[1]))
        top=scored[0];top_title=set(keys(top[2]['section']));shared=kt&top_title
        amb=len(scored)>1 and scored[1][0]==top[0]
        for item in sorted(related,key=lambda t:(-t[0],t[1])):
            title=set(keys(item[2]['section']))
            if item!=top and shared and title!=top_title and kt&title==shared:
                amb=True
                if item not in scored:scored.append(item)
        out=[]
        for n,k,rec in scored[:3]:
            out.append(dict(path=s.manifest[k[0]],source_sha=docs[k[0]],matched=n,total=len(kt),**rec))
        return dict(status="ambiguous" if amb else "candidate",candidates=out,truth_verified=False,execution_authority=False)
    def clear(self,s):
        identity=scope_key(s)
        if self.db.execute("SELECT manifest_sha FROM scopes WHERE project=?",(s.project,)).fetchone()!=(identity,):raise ValueError("scope")
        with self.db:
            self.db.execute("DELETE FROM terms WHERE docid IN (SELECT id FROM section WHERE project=?)",(s.project,))
            self.db.execute("DELETE FROM section WHERE project=?",(s.project,))
            self.db.execute("DELETE FROM source WHERE project=?",(s.project,))
            self.db.execute("DELETE FROM scopes WHERE project=?",(s.project,))
    def summary(self,s):
        identity=scope_key(s)
        if self.db.execute("SELECT manifest_sha FROM scopes WHERE project=?",(s.project,)).fetchone()!=(identity,):raise ValueError("scope")
        return dict(files=self.db.execute("SELECT COUNT(*) FROM source WHERE project=?",(s.project,)).fetchone()[0],sections=self.db.execute("SELECT COUNT(*) FROM section WHERE project=?",(s.project,)).fetchone()[0],exported_content=False)
