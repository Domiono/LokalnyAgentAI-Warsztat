"""One missing literal asset in a selected GDScript; propose unique path only."""
import os,re,hashlib
from pathlib import Path
from agent import digest
from program_adapters import safe_path,resource_status,clean_part
from project_audit052 import read_bytes
from project_read import scrub
from script_assets052 import CALL
from gdscript_guard049 import issue
BAD="Nie przygotowałem poprawki. Potrzebuję jednego brakującego zasobu w prostym preload/load i jednej dostępnej ścieżki z tą samą nazwą pliku. Nie zgaduję przy kilku możliwościach."
STALE="Ścieżki zasobu zmieniły się po przygotowaniu poprawki. Ponów diagnozę."
PATH=r"([A-Za-z0-9_/-][A-Za-z0-9_./-]{0,155}\.gd)"
ASSET=re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_./-]{0,213}\.(?:png|jpg|jpeg|webp|glb|gltf|wav|ogg|tscn|tres)",re.I)
def request(text):
    if not isinstance(text,str) or len(text)>240:return None
    m=re.fullmatch(r"(?iu)(?:napraw|popraw)\s+(?:brakujący|brakujacy)\s+(?:zasób|zasob)\s+w\s+(?:skrypcie|pliku)\s+"+PATH+r"[?!]?",text.strip())
    return m[1] if m else None
def valid_rel(path):
    return isinstance(path,str) and bool(ASSET.fullmatch(path)) and all(clean_part(p) for p in path.split("/")) and len(path.split("/"))<=8
def candidates(root,filename):
    names=[];dirs=entries=0;errors=[]
    for base,folders,files in os.walk(root,followlinks=False,onerror=errors.append):
        dirs+=1
        if dirs>250:raise ValueError(BAD)
        depth=len(Path(base).relative_to(root).parts)
        kept=[]
        for d in folders:
            if not clean_part(d):continue
            try:safe_path(root,(Path(base)/d).relative_to(root).as_posix(),must_exist=False)
            except (ValueError,OSError):continue
            if depth>=4:raise ValueError(BAD)
            kept.append(d)
        folders[:]=sorted(kept)
        for f in files:
            entries+=1
            if entries>2000:raise ValueError(BAD)
            if f.casefold()!=filename.casefold():continue
            rel=(Path(base)/f).relative_to(root).as_posix()
            try:safe_path(root,rel)
            except (ValueError,OSError):continue
            if f!=filename or not valid_rel(rel):raise ValueError(BAD)
            names.append(rel)
            if len(names)>1:raise ValueError(BAD)
    if errors or len(names)!=1:raise ValueError(BAD)
    return names[0]
def validate_target(root,old,new):
    try:
        if resource_status(root,"res://"+old)["status"]!="missing" or resource_status(root,"res://"+new)["status"]!="exists" or candidates(root,Path(old).name)!=new:raise ValueError(STALE)
    except (OSError,ValueError,TypeError):raise ValueError(STALE)
def repair(source,root):
    if '"""' in source or "'''" in source or "\\\n" in source or "\\\r\n" in source or any(scrub(row)!=row for row in source.splitlines()):raise ValueError(BAD)
    rows=source.splitlines(keepends=True)
    if len(rows)>3000:raise ValueError(BAD)
    missing=[]
    for i,row in enumerate(rows):
        m=CALL.fullmatch(row.rstrip("\r\n"))
        if m is None or not m[2].startswith("res://"):continue
        rel=m[2][6:]
        if not valid_rel(rel):continue
        status=resource_status(root,m[2])["status"]
        if status=="missing":missing.append((i,m,rel))
    if len(missing)!=1:raise ValueError(BAD)
    i,m,old=missing[0];new=candidates(root,Path(old).name)
    validate_target(root,old,new)
    rows[i]=rows[i][:m.start(2)]+"res://"+new+rows[i][m.end(2):]
    candidate="".join(rows)
    if issue(candidate):raise ValueError(BAD)
    return candidate,old,new,i+1
def prepare(w,path,expected_asset=None):
    if w.pending or w.groups:raise ValueError("Najpierw zakończ poprzednią propozycję.")
    safe_path(w.root,"project.godot",{".godot"});safe_path(w.root,path,{".gd"})
    raw=read_bytes(w,path);source=raw.decode("utf-8")
    candidate,old,new,line=repair(source,w.root)
    if expected_asset is not None and old!=expected_asset:raise ValueError(BAD)
    if read_bytes(w,path)!=raw:raise ValueError(STALE)
    p=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
    row=w.pending[p["proposal"]];row["exact_old"]=hashlib.sha256(raw).hexdigest();row["asset_repair061"]=(old,new)
    return p,old,new,line
