"""Explicit transfer of already verified regression tests to equivalent arithmetic."""
import re,sqlite3
from natural_chat import fold
from project_audit052 import read_bytes
import function_probe059 as probe,example_memory059 as mem,example_repair059 as repair,repair_transfer067 as transfer
BAD="Nie skopiowałem sprawdzonych testów. Wymagam tego samego prostego wzoru (dopuszczam inne nazwy funkcji i argumentów), co najmniej trzech zróżnicowanych zaliczonych przykładów źródłowych oraz kompletnych zgodnych wyników w obu plikach. Nie zmieniam kodu ani istniejących oczekiwań."
STALE="Plik, projekt lub zapisane testy zmieniły się podczas kopiowania. Pamięć testów bez zmian."

def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)skopiuj sprawdzone testy z (?:pliku )?(.+?) do (?:pliku )?(.+)",t)
    if m:return m[1],m[2]
    if fold(t).startswith("skopiuj sprawdzone testy"):return "",""
    return None

def plan(raw,project,src,dst,source,destination):
    if not probe.safe(src) or not probe.safe(dst) or src==dst or src.lower().rsplit(".",1)[-1]!=dst.lower().rsplit(".",1)[-1]:raise ValueError(BAD)
    a=transfer.simple(src,source);b=transfer.simple(dst,destination)
    if a[5]!=b[5]:raise ValueError(BAD)
    source_record=repair.record(raw,project,src)
    if source_record is None:raise ValueError(BAD)
    examples=[mem.numbers(row) for row in source_record[1]]
    if not repair.diverse(examples):raise ValueError(BAD)
    # Revalidate the source's exact current signature and all actual outputs.
    metrics={};mem.apply(raw,project,"patch",src,None,source,metrics=metrics)
    if metrics.get("count")!=len(examples) or metrics.get("passed")!=len(examples):raise ValueError(BAD)
    before=repair.record(raw,project,dst)
    old_count=len(before[1]) if before else 0
    metrics={}
    _,value=mem.apply(raw,project,"save",dst,examples,destination,metrics=metrics)
    if not metrics or metrics["count"]!=metrics["passed"]:raise ValueError(BAD)
    added=metrics["count"]-old_count
    if added<0:raise ValueError(BAD)
    return (f"Skopiowałem sprawdzone testy z {src} do {dst}: {added} nowych, {len(examples)-added} już identycznych. Źródło: {len(examples)}/{len(examples)}, cel: {metrics['passed']}/{metrics['count']} zaliczonych. To odziedziczone przykłady, nie nowe niezależne próby. Sprawdziłem wzory lokalnie bez uruchamiania projektu; kod bez zmian.",value)

def handle(chat,command):
    src,dst=command;w=chat.s.w
    if w.pending or w.groups:return repair.BUSY
    try:
        if not probe.safe(src) or not probe.safe(dst):return BAD
        project=chat.project_key();raw=repair.stored(chat)
        left=read_bytes(w,src).decode("utf-8");right=read_bytes(w,dst).decode("utf-8")
        answer,value=plan(raw,project,src,dst,left,right)
        if chat.project_key()!=project or repair.stored(chat)!=raw or w.pending or w.groups or left!=read_bytes(w,src).decode("utf-8") or right!=read_bytes(w,dst).decode("utf-8"):return STALE
        if value is not None:
            with chat.db:
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,mem.KEY,raw)).rowcount!=1:return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,sqlite3.Error,RecursionError):return BAD
