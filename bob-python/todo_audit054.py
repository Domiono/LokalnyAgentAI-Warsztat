"""Read-only bounded task-marker inventory. Never display raw comments."""
import re
from project_audit052 import read_bytes,safe_label,LIMIT,MAX_BYTES
from natural_chat import fold

def request(text):
    return bool(re.fullmatch(r"(?:pokaz|znajdz|sprawdz|wypisz) (?:mi )?(?:todo(?: i fixme)?|fixme|zadania do zrobienia|znaczniki todo(?: i fixme)?) w projekcie",fold(text).rstrip(" ?!.")))

MARKER=re.compile(r"^\s*#*\s*(TODO|FIXME)\b",re.I)
FSTRING=re.compile(r"(?i)(?<![\w])(?:fr|rf|f)$")

def markers(source):
    state="";hits=[];partial=False
    for n,line in enumerate(source.splitlines(),1):
        if n>5000:return hits,True
        i=0
        while i<len(line):
            c=line[i]
            if state:
                if c=="\\":i+=2;continue
                if line.startswith(state,i):i+=len(state);state="";continue
                i+=1;continue
            if c=="#":
                m=MARKER.match(line[i+1:])
                if m:hits.append((n,m.group(1).upper()))
                break
            if c in ("'",'"'):
                # Nested interpolation can contain another string and comment.
                # Stop conservatively rather than interpret ambiguous syntax.
                if FSTRING.search(line[:i]):return hits,True
                state=c*3 if line.startswith(c*3,i) else c
                i+=len(state);continue
            i+=1
        if len(state)==1:
            if not line.endswith("\\"):return hits,True
            partial=True
    return hits,partial or bool(state)

def run(w):
    inv=w.list_inventory();files=[p for p in inv["files"] if p.lower().endswith((".py",".gd"))]
    scanned=failed=total=0;limited=inv["truncated"] or len(files)>LIMIT
    rows=[];counts={"TODO":0,"FIXME":0}
    for path in files[:LIMIT]:
        try:
            raw=read_bytes(w,path)
            if total+len(raw)>MAX_BYTES:limited=True;break
            total+=len(raw);source=raw.decode("utf-8-sig");scanned+=1
            if "-----BEGIN " in source and "PRIVATE KEY-----" in source:limited=True;continue
            hits,partial=markers(source);limited|=partial
            for n,kind in hits:
                counts[kind]+=1
                if len(rows)<15:rows.append(f"• {kind} — {safe_label(path)}:{n}")
        except (ValueError,OSError,UnicodeError):failed+=1
    answer=f"Znaczniki w komentarzach: TODO {counts['TODO']}, FIXME {counts['FIXME']}. Sprawdzono {scanned} plików Python/GDScript; niedostępne: {failed}."
    if rows:answer+="\n"+"\n".join(rows)
    if limited or failed or sum(counts.values())>15:answer+="\nWynik ograniczony; nie wszystkie znaczniki musiały zostać wykryte lub pokazane."
    return answer+"\nTo notatki autorów, nie potwierdzone błędy. Bez ujawniania treści komentarzy, uruchamiania kodu ani zmian."
