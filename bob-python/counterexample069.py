"""Explicit new user-supplied regression rejects a previously passing numeric draft."""
import re,sqlite3
from natural_chat import fold
from agent import digest
from project_audit052 import read_bytes
from project_read import scrub
import example_memory059 as mem,example_repair059 as repair,function_probe059 as probe
HOLD="Nie odrzuciłem poprawki ani nie zapisałem próby: wymagany jest jeden aktualny, sprawdzony szkic wzoru i nowy przykład, którego szkic rzeczywiście nie zalicza."
MATCH="Ta poprawka zalicza podany przykład. Nie odrzuciłem jej ani nie zmieniłem zapisanych testów."
def request(text):
    if not isinstance(text,str) or len(text)>300:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(r"odrzuc (?:te |ta )?poprawke:\s*dla "+probe.NUMBER+r"(?: i "+probe.NUMBER+r")? wynik (?:powinien byc|ma byc) "+probe.NUMBER+r",? zapamietaj",t)
    return tuple(float(x.replace(",",".")) for x in m.groups() if x is not None) if m else None
def prove(raw,project,path,old,new,row):
    probe.require(probe.safe(path) and scrub(old)==old and scrub(new)==new)
    _,verified=repair.plan(raw,project,path,old)
    if verified!=new:return HOLD,None
    before={};after={}
    mem.apply(raw,project,'patch',path,None,old,metrics=before)
    mem.apply(raw,project,'patch',path,None,new,metrics=after)
    count=after.get('count',0)
    if not 3<=count<12 or before.get('count')!=count or after.get('passed')!=count:return HOLD,None
    _,saved,_=mem.checked(raw)[mem.key(project,path)]
    args=row[:-1]
    if len(args)!=len(mem.numbers(saved[0]))-1 or args in {mem.numbers(r)[:-1] for r in saved}:return HOLD,None
    # The user gives the expected result; the bounded evaluator is only an observation.
    trial=probe.Function(new,path.lower().endswith('.gd'))
    try:
        got=trial.call(args)
        if abs(got-row[-1])<=1e-8:return MATCH,None
        observed=probe.fmt(got)
    except probe.ZeroDivisor:observed="dzielenie przez zero"
    metrics={}
    answer,updated=mem.apply(raw,project,'save',path,[row],old,metrics=metrics)
    if not updated or metrics.get('count')!=count+1:return HOLD,None
    check={}
    mem.apply(updated,project,'patch',path,None,new,metrics=check)
    if check.get('count')!=count+1 or check.get('mask')!=(1<<count)-1:return HOLD,None
    return (f"Odrzuciłem szkic po nowej próbie: wynik poprawki {observed}, oczekiwano {mem.literal(row[-1])}. Zapisane testy poprawki: wcześniej {count}/{count}, teraz {count}/{count+1}.\n"
            +answer+"\nZapamiętałem Twoje oczekiwanie. Poprzedni kod pozostał bez zmian. Możesz ponownie poprosić o naprawę według zapisanych testów."),updated
def handle(chat,row):
    w=chat.s.w
    try:
        if len(w.pending)!=1 or w.groups:return HOLD
        key,draft=next(iter(w.pending.items()));path=draft['path'];project=chat.project_key()
        if draft.get('example_project')!=project or not probe.safe(path) or not probe.fresh(w,draft):return HOLD
        old=read_bytes(w,path).decode('utf-8');new=draft['text'];raw=repair.stored(chat)
        answer,updated=prove(raw,project,path,old,new,row)
        if not updated:return answer
        if project!=chat.project_key() or w.groups or len(w.pending)!=1 or w.pending.get(key) is not draft or new!=draft['text'] or not probe.fresh(w,draft) or old!=read_bytes(w,path).decode('utf-8') or raw!=repair.stored(chat):return HOLD
        with chat.db:
            if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,mem.KEY,raw)).rowcount!=1:return HOLD
            chat.drafts.forget(key)
        w.pending.pop(key)
        return answer
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,sqlite3.Error,RecursionError):return HOLD
