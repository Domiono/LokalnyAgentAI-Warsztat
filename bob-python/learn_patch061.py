"""Record a generalized, byte-verified local repair lesson on explicit request."""
import json,re,sqlite3
from natural_chat import fold
from asset_repair061 import repair
TASK="Godot: brakujący zasób w skrypcie"
LESSON="Sprawdź jedyne jawne odwołanie i jedyną ścieżkę o tej samej nazwie. Po zatwierdzeniu porównaj bajty; nie wnioskuj o działaniu Godot."
SOURCE="Verified Godot resource edit"
BAD="Nie zapisałem doświadczenia. Potrzebuję ostatniej potwierdzonej i nadal aktualnej poprawki brakującego zasobu w skrypcie Godot."
SAVED="Zapisałem lokalne doświadczenie z potwierdzonej poprawki zasobu Godot. Zapamiętałem zasadę, nie ścieżki ani kod. Potwierdziłem bajty i odwołanie, nie działanie gry. To nie jest trening wag."
EXISTS="To sprawdzone doświadczenie jest już zapisane. Nie dubluję wpisu."
def requested(text):
    t=" ".join(fold(text).split()).rstrip(" .!?");t=re.sub(r"^(?:bob,? |prosze )+","",t)
    return t in ("zapamietaj ostatnia poprawke jako doswiadczenie","zapamietaj te poprawke jako doswiadczenie","zapisz doswiadczenie z ostatniej poprawki","wyciagnij wniosek z ostatniej poprawki")
def checked(state):
    nonce,path,before,current=state.undo.candidate(state.w)
    if not path.lower().endswith(".gd"):raise ValueError(BAD)
    expected,*_=repair(before.decode("utf-8"),state.w.root)
    if expected.encode("utf-8")!=current:raise ValueError(BAD)
    return nonce,path,before,current
def run(state):
    try:
        if state.w.pending or state.w.groups:raise ValueError(BAD)
        snapshot=checked(state)
        if checked(state)!=snapshot:raise ValueError(BAD)
        rows=state.m.db.execute("SELECT task,lesson,substr(evidence,1,8193) FROM lessons ORDER BY id DESC LIMIT 50")
        for task,lesson,raw in rows:
            if task!=TASK or lesson!=LESSON or not isinstance(raw,str) or len(raw)>8192:continue
            try:e=json.loads(raw)
            except ValueError:continue
            if isinstance(e,dict) and e.get("source")==SOURCE and e.get("result")=="success":return EXISTS
        if checked(state)!=snapshot:raise ValueError(BAD)
        state.m.add_verified(TASK,LESSON,{"source":SOURCE,"result":"success","proof":"exact_bytes_unique_literal"})
        return SAVED
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error):return BAD
