"""Known Bob model files only; storage metadata (not RAM or weight integrity)."""
import shutil
from pathlib import Path
from natural_chat import fold
from model_profiles import PROFILES
def request(text):
    return fold(text).rstrip(" .!?") in ("ile miejsca zajmuja modele","pokaz miejsce zajmowane przez modele","sprawdz miejsce na modele","ile miejsca na dysku zajmuja modele","pokaz zapisane modele")
def snapshot(root):
    root=Path(root);models=root/"models";rows=[];total=0
    if models.is_symlink():return [],0,None
    for p in PROFILES.values():
        for path,partial in ((models/p.filename,False),((models/p.filename).with_suffix(".part"),True)):
            if path.is_symlink() or not path.is_file():continue
            try:n=path.stat().st_size
            except OSError:continue
            total+=n;rows.append((p.label,n,"częściowe pobieranie" if partial else "rozmiar zgodny (bez SHA)" if n==p.size else "rozmiar niezgodny"))
    try:free=shutil.disk_usage(root).free
    except OSError:free=None
    return rows,total,free
def report(root):
    rows,total,free=snapshot(root)
    out=[f"Modele zapisane na dysku w domyślnym katalogu Bob: {total} B ({total/1e9:.2f} GB)."]
    if free is not None:out.append(f"Wolne miejsce na tym dysku: {free/1e9:.2f} GB.")
    if not rows:out.append("Nie znaleziono zapisanych modeli w domyślnym katalogu.")
    for label,n,status in rows:out.append(f"• {label}: {n} B ({n/1e9:.2f} GB); {status}.")
    out.append("To rozmiary plików, nie zużycie RAM-u. Nie sprawdzałem modeli własnych z innych folderów, nie uruchomiłem ani nie usunąłem plików.")
    return "\n".join(out)
