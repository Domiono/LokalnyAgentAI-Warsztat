"""Bounded local SHA-256 deduplication audit for media assets; no writes."""
import hashlib,os,re
from collections import defaultdict
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,clean_part
from project_audit052 import safe_label
ASSETS={".glb",".gltf",".blend",".fbx",".obj",".png",".jpg",".jpeg",".webp",".wav",".ogg",".mp3"}
PER=16*1024*1024
TOTAL=64*1024*1024
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    return bool(re.fullmatch(r"(?:(?:znajdz|sprawdz|pokaz) (?:mi )?(?:duplikaty|identyczne kopie|powtorzone pliki) (?:zasobow |plikow )?(?:w projekcie|projektu)|czy w projekcie sa duplikaty zasobow)",t))
def metadata(root):
    known=[];unknown=0;limited=False;dirs=entries=0;errors=[]
    for base,folders,files in os.walk(root,followlinks=False,onerror=errors.append):
        dirs+=1
        if dirs>250:limited=True;break
        depth=len(Path(base).relative_to(root).parts)
        kept=[]
        for d in sorted(folders):
            if not clean_part(d):continue
            try:safe_path(root,(Path(base)/d).relative_to(root).as_posix(),must_exist=False)
            except (OSError,ValueError):continue
            if depth>=4:limited=True;continue
            kept.append(d)
        folders[:]=kept
        for f in sorted(files):
            entries+=1
            if entries>2000 or len(known)+unknown>=100:limited=True;break
            if not clean_part(f) or Path(f).suffix.lower() not in ASSETS:continue
            rel=(Path(base)/f).relative_to(root).as_posix()
            try:
                p=safe_path(root,rel);n=p.stat().st_size
                if n<0:unknown+=1
                else:known.append((rel,n))
            except (OSError,ValueError):unknown+=1
        if entries>2000 or len(known)+unknown>=100:limited=True;break
    return known,unknown,limited or bool(errors)
def run(w):
    rows,unknown,limited=metadata(w.root)
    bysize=defaultdict(list)
    for path,size in rows:
        if size>0:bysize[size].append(path)
    hashed=skipped=read=0;groups=defaultdict(list)
    for size,paths in sorted(bysize.items()):
        if len(paths)<2:continue
        for rel in sorted(paths):
            if size>PER or read+size>TOTAL:skipped+=1;limited=True;continue
            read+=size # charge failed attempts against total budget too
            try:
                p=safe_path(w.root,rel);start=p.stat()
                if start.st_size!=size:raise ValueError("changed")
                h=hashlib.sha256();n=0
                with p.open("rb") as f:
                    while True:
                        block=f.read(min(65536,size-n+1))
                        if not block:break
                        n+=len(block)
                        if n>size:raise ValueError("changed")
                        h.update(block)
                end=p.stat()
                if n!=size or end.st_size!=size or (start.st_mtime_ns,start.st_ino,start.st_dev)!=(end.st_mtime_ns,end.st_ino,end.st_dev):raise ValueError("changed")
                groups[(size,h.hexdigest())].append(rel);hashed+=1
            except (OSError,ValueError):skipped+=1;limited=True
    matches=[(size,sorted(paths)) for (size,_),paths in groups.items() if len(paths)>1]
    matches.sort(key=lambda t:(-t[0]*(len(t[1])-1),t[1][0]))
    excess=sum(size*(len(paths)-1) for size,paths in matches)
    out=[f"Identyczne odczytane zasoby (SHA-256): {len(matches)} grup; dodatkowe bajty logiczne: {excess} B.",f"Metadane: {len(rows)} plików; porównano rzeczywiste bajty {hashed} plików o powtarzającym się rozmiarze; pominięto {skipped}, nieznany rozmiar {unknown}."]
    for size,paths in matches[:5]:
        out.append(f"• {len(paths)} identyczne pliki, każdy {size} B: "+", ".join(safe_label(p) for p in paths[:5])+(" …" if len(paths)>5 else ""))
    if limited or unknown or skipped or len(matches)>5:out.append("Wynik ograniczony; nie sprawdzono wszystkich zasobów.")
    out.append("To identyczne odczytane bajty, nie dowód, że można usunąć kopie. Pliki mogą mieć różne odwołania, a fizyczne oszczędności zależą od systemu plików. Niczego nie usunąłem ani nie wysłałem.")
    return "\n".join(out)
