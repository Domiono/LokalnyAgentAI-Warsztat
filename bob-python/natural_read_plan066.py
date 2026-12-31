"""Plan conversational sequences of safe local reads before any input is opened."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from polite_read066 import normalize
from program_adapters import safe_path
import artifact_intent065 as artifact
import readonly_follow065 as follow
import readonly_batch065 as old
import chat_calculator065 as calc
import everyday059
import csv_check053,png_info052,wav_check055,zip_metadata056,glb_summary053
SEP=re.compile(r"(?iu)\s*[,]?\s+(?:(?:a\s+)?potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej|na\s+ko(?:ń|n)cu|po\s+tym)\s*[:,]?\s+|\s*;\s*(?:(?:a\s+)?(?:potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej)\s+)?")
LEAD=re.compile(r"(?iu)^najpierw\s*[:,]?\s+")
HEAD=re.compile(r"^(?:sprawdz|przeanalizuj|porownaj|podsumuj|policz|oblicz|przelicz|pokaz|czy|ile|jaki|jakie|jaka)\b")
HOLD="Plan nie został rozpoczęty: krok {i} nie jest potwierdzonym lokalnym odczytem lub obliczeniem. Niczego jeszcze nie odczytałem ani nie wykonałem."
AMBIG="Plan nie został rozpoczęty: krok {i} ma niejasny rodzaj pomiaru GLB. Wskaż wymiary albo metadane. Niczego jeszcze nie odczytałem."
PRIVATE="Plan nie został rozpoczęty: zawiera niebezpieczną ścieżkę lub dane prywatne. Nie odczytałem żadnego pliku."
BAD="Plan nie został rozpoczęty: podaj 2–6 krótkich kolejnych odczytów lub obliczeń."
def request(text):
    if not isinstance(text,str) or "\r" in text or old.request(text) is not None:return None
    if len(text)>1440:return () if LEAD.match(text.strip()) else None
    s=text.strip();lead=LEAD.match(s)
    if lead:s=s[lead.end():]
    rows=[part.strip().rstrip(".") for part in SEP.split(s)]
    if len(rows)<2:return None
    # Gate applies only when the first clause is a recognizable local inquiry.
    first,blocked=normalize(rows[0])
    if not HEAD.match(fold(first)) and not lead:return None
    if not (HEAD.match(fold(first)) or blocked):return None
    try:local=(artifact.PATH.search(first) is not None or follow.parse(first) is not None or artifact.request(first) is not None or any(fn.request(first) is not None for fn in (csv_check053,png_info052,wav_check055,zip_metadata056,glb_summary053)) or calc.request(first,None) is not None or everyday059.run(first,None) is not None)
    except (ValueError,TypeError,ArithmeticError,OverflowError,RecursionError):local=False
    if not local and not (lead and HEAD.match(fold(first))):return None
    if not 2<=len(rows)<=6 or any(not r or len(r)>300 for r in rows):return ()
    return tuple(rows)
def prepare(rows):
    if not rows:return None,BAD
    out=[];previous_text=None;unit_ctx=None;calc_ctx=None
    for i,raw in enumerate(rows,1):
        try:
            if sensitive(raw) or scrub(raw)!=raw:return None,PRIVATE
            text,blocked=normalize(raw)
            if blocked:return None,HOLD.format(i=i)
            short=follow.request(text) or follow.request("A "+text)
            if short:
                rewritten=follow.new_command(previous_text,short) if previous_text else None
                if rewritten is None:return None,HOLD.format(i=i)
                text=rewritten[0]
            direct=follow.parse(text)
            natural=artifact.request(text)
            if natural and natural[2]:return None,AMBIG.format(i=i)
            import file_health067
            health=file_health067.explicit(text)
            extras=[(k,(v,)) for k,mod in (("csvstructure",csv_check053),("png",png_info052),("wav",wav_check055),("zip",zip_metadata056),("glbmeta",glb_summary053)) if (v:=mod.request(text)) is not None]
            if len(extras)>1 or direct and extras:return None,HOLD.format(i=i)
            operations=[direct] if direct else extras
            if natural:
                path,kinds,_=natural
                candidate=[(kind,(path,None) if kind=="hash" else (path,)) for kind in kinds]
                if operations and operations!=candidate:return None,HOLD.format(i=i)
                operations=candidate
            if health:
                if operations:return None,HOLD.format(i=i)
                operations=[(k,(health[0],)) for k in health[1]]
            if operations:
                if len({k for k,_ in operations})!=len(operations):return None,HOLD.format(i=i)
                out.append((text,operations,None));previous_text=text if direct else None;unit_ctx=None;calc_ctx=None;continue
            previous_text=None
            cc=calc.request(text,calc_ctx) or (calc.request("A "+text,calc_ctx) if calc_ctx else None)
            if cc:
                if cc[0]=="chain_bad":return None,HOLD.format(i=i)
                answer,ctx=calc.run(cc,calc_ctx);out.append((text,[],answer));calc_ctx=ctx;unit_ctx=None;continue
            cc=everyday059.run(text,unit_ctx) or (everyday059.run("A "+text,unit_ctx) if unit_ctx else None)
            if cc:
                answer,ctx=cc;out.append((text,[],answer));unit_ctx=ctx;calc_ctx=None;continue
        except (ValueError,TypeError,ArithmeticError,OverflowError,RecursionError):return None,HOLD.format(i=i)
        return None,HOLD.format(i=i)
    return out,None
def safe(chat,steps):
    for _,ops,_ in steps:
        for _,args in ops:
            try:safe_path(chat.s.w.root,args[0],must_exist=False)
            except (ValueError,OSError):return False
    return True
def step_report(chat,step):
    _,ops,answer=step
    if not ops:return answer
    tools={"csv":old.csv_stats054.run,"json":artifact.json_keys052.run,"hash":artifact.file_hash055.run,"glb":artifact.glb_bounds059.run,"csvstructure":artifact.csv_check053.run,"png":artifact.png_info052.run,"wav":artifact.wav_check055.run,"zip":artifact.zip_metadata056.run,"glbmeta":artifact.glb_summary053.run}
    messages=[]
    for kind,args in ops:
        try:out=tools[kind](chat.s.w,*args)
        except (ValueError,OSError,TypeError,UnicodeError,ArithmeticError,RecursionError,AttributeError,IndexError,KeyError):out=old.FAIL
        messages.append(out[:1000] if isinstance(out,str) and len(out)<=1000 else old.FAIL)
    return "\n".join(messages)
def execute(chat,text,steps):
    if not safe(chat,steps):return chat.result(PRIVATE)
    result=["Wyniki kolejnych lokalnych odczytów:"]
    reports=[]
    for i,step in enumerate(steps,1):
        report=step_report(chat,step);reports.append(report)
        result.append(f"{i}. {report}")
    result.append("Każdy krok ma osobny wynik. Nie uruchamiałem kodu ani sieci i nie zmieniałem plików.")
    import plan_step067
    # Anchor retains only bounded digests, not duplicate contents, and is
    # valid only while exact user plan remains in current conversation.
    return chat.result("\n".join(result),anchor=plan_step067.anchor(chat.project_key(),text,reports))
def handle(chat,text,rows):
    steps,error=prepare(rows)
    chat.add("user","[Pominięto prywatny plan]" if error==PRIVATE else text)
    if error:return chat.result(error)
    return execute(chat,text,steps)
