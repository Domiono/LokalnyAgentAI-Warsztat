"""Small user-authorized exact local file bundle, no scan, extract or remote effect."""
import base64,hashlib,io,re,zipfile,unicodedata,stat
from pathlib import Path
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path,clean_part
KEY="local_bundle069"
CAP=4*1024*1024;FILE_CAP=2*1024*1024;ZIP_CAP=CAP+65536
HOLD="Nie potwierdziłem dokładnego lokalnego zakresu kopii ZIP. Wskaż 1–6 dostępnych plików lub zakończ ich sprawdzanie. Nie tworzę kopii całego folderu, nie usuwam ani nie wysyłam plików."
BAD="Nie potwierdziłem bezpiecznego odczytu wszystkich wskazanych plików lub zawartości ZIP. Nie udostępniam częściowej kopii."
EXT={".csv",".json",".png",".wav",".glb",".zip",".txt",".md",".py",".gd",".js",".ts",".html",".css",".xml",".ini",".cfg",".godot",".tscn",".tres",".obj",".gltf",".jpg",".jpeg",".webp",".docx",".xlsx",".pdf"}
TEXT={".csv",".json",".txt",".md",".py",".gd",".js",".ts",".html",".css",".xml",".ini",".cfg",".godot",".tscn",".tres",".obj",".gltf"}
PRIVATE=re.compile(r"hasl|kod[yi]?[_ .-]*dostep|klucz[_ .-]*prywatn|dane[_ .-]*logowania|secret|credential|password|token|private[_ .-]*key|api[_ .-]*key|id[_ .-]*rsa|keystore|certificat")
PART=re.compile(r"[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ -][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]{0,119}")
CONTEXT=re.compile(r"(?:(?:a |to |teraz |prosze )?(?:spakuj|zapakuj|skompresuj) (?:tylko )?(?:te|sprawdzone|te sprawdzone|poprzednio sprawdzone) pliki(?: (?:do|w) zip)?|(?:a |to |teraz |prosze )?(?:zrob|przygotuj|utworz) (?:mi )?(?:kopie zapasowa|archiwum zip|kopie zip) (?:tych|sprawdzonych|tych sprawdzonych|poprzednio sprawdzonych) plikow)")
LEAD=re.compile(r"^(?:(?:a |to |teraz |prosze )?(?:spakuj|zapakuj|skompresuj)\b|(?:a |to |teraz |prosze )?(?:zrob|przygotuj|utworz) (?:mi )?(?:kopie zapasowa|archiwum zip|kopie zip)\b)")
FILE_HEAD=re.compile(r"(?iu)^(?:a |to |teraz |proszę |prosze )?(?:(?:spakuj|zapakuj|skompresuj) (?:tylko )?|(?:zrób|zrob|przygotuj|utwórz|utworz) (?:mi )?(?:kopię zapasową|kopie zapasowa|archiwum ZIP|kopię ZIP|kopie ZIP) (?:z )?)(?:pliki? )?")
TOKEN=re.compile(r'(?:"([^"\r\n]{1,160})"|„([^”\r\n]{1,160})”|([A-Za-z0-9_./-]{1,160}))')
JOIN=re.compile(r"(?iu)\s*(?:,\s*|\s+(?:i|oraz)\s+)")
HEX=re.compile(r"[a-f0-9]{64}")
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode()).hexdigest()
def valid_path(path):
    if not isinstance(path,str) or not 1<=len(path)<=160 or Path(path).suffix.lower() not in EXT or sensitive(path) or scrub(path)!=path or PRIVATE.search(fold(path)):return False
    parts=path.split("/")
    return len(parts)<=6 and all(PART.fullmatch(p) and p==p.strip(" .") and clean_part(p) and not re.fullmatch(r"(?i)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",p) for p in parts)
def norm_path(p):return unicodedata.normalize("NFC",p).casefold()
def exact(paths):return isinstance(paths,(tuple,list)) and 1<=len(paths)<=6 and all(valid_path(p) for p in paths) and len({norm_path(p) for p in paths})==len(paths)
def request(text,a=None):
    if not isinstance(text,str) or len(text)>800:return None
    raw=text.strip().rstrip(" .!?");t=" ".join(fold(raw).split())
    if not LEAD.match(t):return None
    # Do not replace unrelated image/model compression or zip metadata.
    if "zip" not in t and "kopie zapasowa" not in t and not CONTEXT.match(t) and not re.search(r'\.[a-z0-9]{2,5}(?:$|[ ,”"])',t):return None
    if sensitive(text) or scrub(text)!=text:return ("hold",())
    # The existing exact ORM channel-pack grammar is not ZIP creation.
    import pbr_pack057
    if pbr_pack057.request(text) is not None:return None
    if CONTEXT.fullmatch(t):return ("context",())
    m=FILE_HEAD.match(raw)
    if not m:return ("hold",())
    body=raw[m.end():];body=re.sub(r"(?iu) (?:do|w) ZIP$","",body)
    out=[];pos=0
    while pos<len(body):
        match=TOKEN.match(body,pos)
        if not match:return ("hold",())
        out.append(next(x for x in match.groups() if x is not None));pos=match.end()
        if pos==len(body):break
        j=JOIN.match(body,pos)
        if not j:return ("hold",())
        pos=j.end()
        if pos==len(body):return ("hold",())
    return ("paths",tuple(out)) if exact(out) else ("hold",())
def context_paths(chat,a):
    import goal_flow068 as g
    if not isinstance(a,dict) or a.get("project")!=chat.project_key():return None
    e=None
    if a.get("goal_flow068") is True and a.get("phase068")=="done":e=g.saved_evidence(chat,a)
    elif a.get("kind")=="goal_selective_recheck069":
        from goal_selective_recheck069 import evidence
        e=evidence(chat,a)
    if not e or len(e[0])!=len(e[1]):return None
    paths=list(dict.fromkeys(s.path for s in e[0]))
    return paths if exact(paths) else None
def check_text(path,raw):
    if Path(path).suffix.lower() in TEXT:
        text=raw.decode("utf-8","strict")
        if sensitive(text) or scrub(text)!=text or "\x00" in text:raise ValueError(BAD)
def metadata(a):
    try:
        if not isinstance(a,dict) or set(a)!={"kind","project","request_sha","entries","archive_sha"} or a["kind"]!=KEY or not all(HEX.fullmatch(a[k]) for k in ("project","request_sha","archive_sha")):return False
        entries=a["entries"]
        if not isinstance(entries,list) or not exact([e["path"] for e in entries]):return False
        return all(isinstance(e,dict) and set(e)=={"path","size","sha"} and type(e["size"]) is int and 0<=e["size"]<=FILE_CAP and HEX.fullmatch(e["sha"]) for e in entries) and sum(e["size"] for e in entries)<=CAP
    except (ValueError,TypeError,KeyError,AttributeError):return False
def valid_archive(raw,a):
    if not metadata(a) or not isinstance(raw,bytes) or not 22<=len(raw)<=ZIP_CAP or sha(raw)!=a["archive_sha"]:return False
    try:
        from zip_metadata056 import inspect
        stats=inspect(lambda offset,n:raw[offset:offset+n],len(raw))
        if stats!=(len(a["entries"]),0,sum(e["size"] for e in a["entries"]),sum(e["size"] for e in a["entries"]),0,0,0,0,0,0) or not raw.startswith(b"PK\x03\x04"):return False
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist()
            if z.comment or [i.filename for i in infos]!=[e["path"] for e in a["entries"]]:return False
            for i,e in zip(infos,a["entries"]):
                if i.is_dir() or stat.S_IFMT(i.external_attr>>16) not in (0,stat.S_IFREG) or i.compress_type!=zipfile.ZIP_STORED or i.flag_bits&1 or i.file_size!=e["size"] or i.compress_size!=e["size"] or sha(z.read(i))!=e["sha"]:return False
        return True
    except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError):return False
def pack(project,request_sha,paths,reader):
    if not exact(paths):raise ValueError(HOLD)
    result=io.BytesIO();entries=[];total=0
    with zipfile.ZipFile(result,"w",compression=zipfile.ZIP_STORED) as z:
        for path in paths:
            raw=reader(path)
            if not isinstance(raw,bytes) or len(raw)>FILE_CAP:raise ValueError(BAD)
            total+=len(raw)
            if total>CAP:raise ValueError(BAD)
            check_text(path,raw);entries.append({"path":path,"size":len(raw),"sha":sha(raw)})
            item=zipfile.ZipInfo(path,(1980,1,1,0,0,0));item.compress_type=zipfile.ZIP_STORED;z.writestr(item,raw)
    raw=result.getvalue();a={"kind":KEY,"project":project,"request_sha":request_sha,"entries":entries,"archive_sha":sha(raw)}
    if not valid_archive(raw,a):raise ValueError(BAD)
    return raw,a
def report(a):
    return f"Przygotowałem lokalną kopię ZIP: {len(a['entries'])} plików, {sum(e['size'] for e in a['entries'])} B danych. Zweryfikowałem bajty i SHA-256 każdego odczytanego pliku.\n"+"\n".join(f"• {e['path']} ({e['size']} B), SHA-256: {e['sha']}" for e in a["entries"])+f"\nSHA-256 całego ZIP: {a['archive_sha']}. To kopia z wykonanych odczytów, nie pełna kopia projektu. Oryginałów nie zmieniłem. Zapisz plik poniżej; niczego nie wysłałem."
def route(chat,text,a):
    req=request(text,a)
    if req is None:return None
    mode,paths=req;project=chat.project_key()
    if mode=="context":paths=context_paths(chat,a)
    chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatny zakres kopii]")
    if mode=="hold" or not exact(paths):return chat.result(HOLD,anchor=a)
    try:
        specs={}
        for path in paths:
            p=safe_path(chat.s.w.root,path,EXT);stat=p.stat()
            if stat.st_size>FILE_CAP:raise ValueError(BAD)
            specs[path]=(stat.st_size,stat.st_mtime_ns)
        if sum(s[0] for s in specs.values())>CAP:raise ValueError(BAD)
        def read(path):
            if chat.project_key()!=project:raise ValueError(BAD)
            p=safe_path(chat.s.w.root,path,EXT);stat=p.stat()
            if (stat.st_size,stat.st_mtime_ns)!=specs[path]:raise ValueError(BAD)
            with p.open("rb") as f:raw=f.read(FILE_CAP+1)
            final=p.stat()
            if len(raw)!=stat.st_size or (final.st_size,final.st_mtime_ns)!=specs[path]:raise ValueError(BAD)
            return raw
        raw,marker=pack(project,sha(text),paths,read)
        # Recheck metadata after the complete bounded capture; no source writes.
        if chat.project_key()!=project or any((lambda s:(s.st_size,s.st_mtime_ns))(safe_path(chat.s.w.root,p,EXT).stat())!=v for p,v in specs.items()):raise ValueError(BAD)
        return chat.result(report(marker),anchor=marker,model_archive=base64.b64encode(raw).decode())
    except (ValueError,OSError,TypeError,UnicodeError,RuntimeError):return chat.result(BAD,anchor=a)
