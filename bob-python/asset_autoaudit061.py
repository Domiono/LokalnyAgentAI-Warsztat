"""Bounded project-wide literal Godot dependency scan and guarded one-fix proposal."""
import re
from natural_chat import fold
from program_adapters import safe_path,resource_status
from project_audit052 import MAX_BYTES,MAX_FILE,safe_label
from asset_usage061 import inventory,script_scan,scene_scan
from asset_repair061 import valid_rel,STALE
import asset_autolocate061
BAD="Nie potwierdziłem audytu. Wybierz folder zawierający project.godot."
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("sprawdz brakujace zasoby godot","znajdz brakujace zasoby godot","sprawdz brakujace zasoby w projekcie godot"):return "read"
    if t in ("znajdz i napraw brakujace zasoby godot","napraw brakujace zasoby godot","znajdz i napraw brakujace zasoby w projekcie godot"):return "repair"
    return None

def scan(w):
    safe_path(w.root,"project.godot",{".godot"})
    paths,limited=inventory(w.root);total=scanned=failed=unconfirmed=missing=0;rows=[]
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
                status=resource_status(w.root,ref)["status"]
                if status not in ("exists","missing"):unconfirmed+=1;continue
                if status=="missing":
                    missing+=1
                    if len(rows)<12:
                        # Only a path passing the existing resource policy is printable; no source snippets.
                        rows.append((file,n,ref,uid))
        except (OSError,ValueError,UnicodeError,TypeError):failed+=1
    return dict(scanned=scanned,failed=failed,unconfirmed=unconfirmed,missing=missing,rows=rows,limited=bool(limited or failed or missing>12))

def report(d):
    out=[f"Audyt jawnych brakujących zasobów Godot: {d['missing']}. Sprawdzono {d['scanned']} plików skryptów/scen; niedostępne {d['failed']}, niepotwierdzone odwołania {d['unconfirmed']}."]
    for file,n,ref,uid in d["rows"]:out.append(f"• {safe_label(file)}:{n} — {safe_label(ref)}"+(" (ma UID)" if uid else ""))
    if d["limited"]:out.append("Wynik ograniczony; nie sprawdzono wszystkich deklaracji.")
    out.append("Tylko jawne proste literały i nagłówki; nie analizuję dynamicznych ścieżek ani wykonania Godot.")
    return "\n".join(out)

def target(d):
    if d["missing"]!=1 or d["limited"] or d["unconfirmed"] or len(d["rows"])!=1:return None
    file,line,ref,uid=d["rows"][0]
    if uid or not file.lower().endswith(".gd") or not ref.startswith("res://") or not valid_rel(ref[6:]):return None
    return file,line,ref[6:]
def recheck(w,file,path):
    try:
        t=target(scan(w))
        if not t or t[0]!=file or t[2]!=path:raise ValueError(STALE)
    except (ValueError,OSError,UnicodeError,TypeError,KeyError):raise ValueError(STALE)
def run(w,mode):
    d=scan(w);answer=report(d)
    if mode=="read":return answer+"\nNiczego nie zmieniłem."
    t=target(d)
    if not t:return answer+"\nNie przygotowałem poprawki: nie ma dokładnie jednego jednoznacznego, obsługiwanego braku w skrypcie GDScript."
    if w.pending or w.groups:return answer+"\nNajpierw zatwierdź lub odrzuć poprzednią poprawkę."
    try:
        p,old,new,line=asset_autolocate061.run(w,t[2])
        try:recheck(w,p["path"],old)
        except Exception:
            del w.pending[p["proposal"]];raise
        w.pending[p["proposal"]]["asset_autoaudit061"]=True
        return answer+f"\nSam znalazłem i przygotowałem zmianę w {p['path']}: res://{old} → res://{new}. Zatwierdź zapis. Niczego jeszcze nie zmieniłem."
    except (OSError,ValueError,TypeError,KeyError,UnicodeError):return answer+"\nNie przygotowałem poprawki: nie potwierdziłem jednej dostępnej ścieżki zastępczej lub źródło się zmieniło."
