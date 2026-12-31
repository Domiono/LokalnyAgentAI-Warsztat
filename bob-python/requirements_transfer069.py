"""Explicitly inherit user expectations from a verified repair to an exact buggy sibling.
Only test memory, never code or authority to stage or approve a patch.
"""
import re,sqlite3
from natural_chat import fold
from agent import digest
from project_audit052 import read_bytes
import example_memory059 as mem,example_repair059 as repair,function_probe059 as probe,repair_lesson065 as lesson,repair_transfer067 as transfer
BAD="Nie przeniosłem wymagań. Potrzebuję potwierdzonej naprawy źródłowej, dokładnie takiego samego wcześniejszego wzoru w drugim pliku i zgodnych zapisanych oczekiwań. Kod i testy bez zmian."
STALE="Plik, projekt, doświadczenie lub zapisane testy zmieniły się podczas kontroli. Pamięć bez zmian."
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)zastosuj sprawdzone wymagania z (?:pliku )?(.+?) do (?:pliku )?(.+)",t)
    return m.groups() if m else None
def original(src,source,record):
    f=probe.Function(source,src.lower().endswith('.gd'))
    if f.branch is not None:
        import branch_guard066
        candidates=branch_guard066.candidates(source)
    else:
        fixed=transfer.simple(src,source)
        candidates=[transfer.change(fixed,i,sign) for i in range(1,len(fixed[4]),2) if fixed[4][i][0] in "+-*" for sign in "+-*" if sign!=fixed[4][i][0]]
    matched=[v for v in candidates if digest(v)==record[0]]
    if len(matched)!=1:raise ValueError(BAD)
    return matched[0]
def plan(proof,raw,project,src,dst,source,destination):
    if not probe.safe(src) or not probe.safe(dst) or src==dst or src.lower().rsplit(".",1)[-1]!=dst.lower().rsplit(".",1)[-1]:raise ValueError(BAD)
    record=lesson.load(proof).get(mem.key(project,src));h,count=lesson.proof(raw,project,src)
    if not record or record[1]!=digest(source) or record[2:]!=[h,count]:raise ValueError(BAD)
    before=original(src,source,record)
    _,fixed=repair.plan(raw,project,src,before)
    if fixed!=source:raise ValueError(BAD)
    f=probe.Function(source,src.lower().endswith('.gd'))
    if f.branch is not None:
        _,a=transfer.branch_shape(src,before);_,b=transfer.branch_shape(dst,destination)
    else:
        a=transfer.simple(src,before)[5];b=transfer.simple(dst,destination)[5]
    if a!=b:raise ValueError(BAD)
    source_row=repair.record(raw,project,src);examples=[mem.numbers(row) for row in source_row[1]]
    if len(examples)!=count or not repair.diverse(examples):raise ValueError(BAD)
    m={};mem.apply(raw,project,'patch',src,None,source,metrics=m)
    if m.get('count')!=count or m.get('passed')!=count:raise ValueError(BAD)
    passed,_=probe.check(dst,destination,[(r[:-1],r[-1]) for r in examples])
    if passed>=count:raise ValueError(BAD)
    prior=repair.record(raw,project,dst);old_count=len(prior[1]) if prior else 0
    m={};_,updated=mem.apply(raw,project,'save',dst,examples,destination,metrics=m)
    if not m or m.get('count',0)<old_count:raise ValueError(BAD)
    live=updated or raw
    target=repair.record(live,project,dst)
    if target is None or any(row not in target[1] for row in source_row[1]) or prior and target[1][:old_count]!=prior[1]:raise ValueError(BAD)
    added=m['count']-old_count
    answer=(f"Przeniosłem sprawdzone wymagania z {src} do {dst}: {added} nowych zapisanych prób. Źródło: {count}/{count}, drugi plik na odziedziczonych przykładach: {passed}/{count} zaliczonych. "
            f"Potwierdziłem ten sam wcześniejszy wadliwy wzór. Łącznie zapisane testy celu: {m['passed']}/{m['count']}. To przykłady odziedziczone, nie niezależne. Nie zmieniłem kodu i nie przygotowałem poprawki.")
    return answer,updated
def handle(chat,command):
    src,dst=command;w=chat.s.w
    if w.pending or w.groups:return repair.BUSY
    try:
        if not probe.safe(src) or not probe.safe(dst):return BAD
        project=chat.project_key();proof=lesson.stored(chat);raw=repair.stored(chat)
        left=read_bytes(w,src).decode('utf-8');right=read_bytes(w,dst).decode('utf-8')
        answer,value=plan(proof,raw,project,src,dst,left,right)
        if chat.project_key()!=project or proof!=lesson.stored(chat) or raw!=repair.stored(chat) or w.pending or w.groups or left!=read_bytes(w,src).decode('utf-8') or right!=read_bytes(w,dst).decode('utf-8'):return STALE
        if value is not None:
            with chat.db:
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,mem.KEY,raw)).rowcount!=1:return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,sqlite3.Error,RecursionError):return BAD
