"""Find exact reverse literal dependencies of a chosen asset, local read only."""
import os,re
from pathlib import Path
from program_adapters import safe_path,clean_part,resource_status
from project_audit052 import safe_label,MAX_BYTES,MAX_FILE,LIMIT
from script_assets052 import scan as script_scan
from godot_missing055 import scan as scene_scan
BAD="Nie potwierdziłem odwołań. Wybierz folder Godot i podaj dokładną względną ścieżkę zasobu."
PAT=re.compile(r"(?iu)(?:gdzie\s+(?:używany|uzywany)\s+jest|gdzie\s+(?:używa|uzywa)\s+się|(?:znajdź|znajdz|pokaż|pokaz)\s+(?:odwołania|odwolania)\s+do)\s+(?:zasobu|zasób|zasob|pliku|plik)\s+(?:res://)?([A-Za-z0-9_./-]{1,160}\.(?:gd|tscn|tres|png|jpg|jpeg|webp|glb|gltf|wav|ogg))[?!]?")
def request(text):
    m=PAT.fullmatch(text.strip())
    if not m:return None
    p=m[1]
    return p if all(clean_part(s) for s in p.split("/")) and len(p.split("/"))<=8 else ""

def inventory(root):
    paths=[];limited=False;dirs=entries=0;errors=[]
    for base,folders,names in os.walk(root,followlinks=False,onerror=errors.append):
        dirs+=1
        if dirs>250:limited=True;break
        depth=len(Path(base).relative_to(root).parts);kept=[]
        for folder in sorted(folders):
            if not clean_part(folder):continue
            try:safe_path(root,(Path(base)/folder).relative_to(root).as_posix(),must_exist=False)
            except (OSError,ValueError):continue
            if depth>=4:limited=True;continue
            kept.append(folder)
        folders[:]=kept
        for name in sorted(names):
            entries+=1
            if entries>2000 or len(paths)>=LIMIT:limited=True;break
            if clean_part(name) and name.lower().endswith((".tscn",".tres",".gd")):
                paths.append((Path(base)/name).relative_to(root).as_posix())
        if entries>2000 or len(paths)>=LIMIT:limited=True;break
    return paths,limited or bool(errors)
def run(w,path,details=None):
    if not path or not all(clean_part(p) for p in path.split("/")):raise ValueError(BAD)
    safe_path(w.root,"project.godot",{".godot"})
    target="res://"+path;state=resource_status(w.root,target)["status"]
    if state not in ("exists","missing"):raise ValueError(BAD)
    paths,limited=inventory(w.root);total=scanned=failed=matches=0;rows=[];found=[]
    for file in paths:
        try:
            with safe_path(w.root,file,{".tscn",".tres",".gd"}).open("rb") as f:raw=f.read(MAX_FILE+1)
            if len(raw)>MAX_FILE:raise ValueError("size")
            if total+len(raw)>MAX_BYTES:limited=True;break
            total+=len(raw);body=raw.decode("utf-8-sig");scanned+=1
            if "-----BEGIN " in body and "PRIVATE KEY-----" in body:limited=True;continue
            if file.lower().endswith(".gd"):
                hits,partial=script_scan(body);hits=[(n,ref,False) for n,ref in hits]
            else:hits,partial=scene_scan(body)
            limited|=partial
            for n,ref,uid in hits:
                if ref!=target:continue
                matches+=1
                if len(rows)<12:rows.append(f"• {safe_label(file)}:{n}"+(" (ma UID)" if uid else ""))
                if details is not None and len(found)<12:found.append((file,n,uid))
        except (OSError,ValueError,UnicodeError):failed+=1
    if details is not None:details.update(state=state,found=found,limited=bool(limited or failed or matches>12),matches=matches)
    answer=f"Jawne odwołania do {target}: {matches}. Plik: "+("istnieje" if state=="exists" else "brak")+"; sprawdzono "+str(scanned)+" plików Godot; niedostępne: "+str(failed)+"."
    if rows:answer+="\n"+"\n".join(rows)
    if limited or failed or matches>12:answer+="\nWynik ograniczony; nie sprawdzono wszystkich deklaracji."
    return answer+"\nTylko dokładne proste literały preload/load/extends i nagłówki ext_resource; UID, dynamiczne ścieżki i inne odwołania mogą ukrywać użycie. Brak wyniku nie oznacza, że plik można usunąć. Niczego nie zmieniłem."
