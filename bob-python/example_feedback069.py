"""One explicitly corrected, actually observed failed numeric example."""
import re,math,sqlite3
from natural_chat import fold
from agent import digest
from project_audit052 import read_bytes
import example_memory059 as mem
import function_probe059 as probe
KEY='example_feedback069'
HOLD="Nie zapamiętałem korekty: brakuje aktualnej, jednoznacznej próby z poprzednich zapisanych testów. Powtórz testy w pliku."
DIFFERENT="Podany wynik nie jest obecnie potwierdzony przez lokalny wzór. Nie zmieniłem oczekiwań ani kodu. Jeśli to ma być nowy wymagany wynik, użyj jawnej zmiany testu z argumentami."
def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    n=probe.NUMBER
    m=re.fullmatch(r"w probie ([1-9]|1[0-2]) oczekiwany wynik to "+n+r"[,]? zapamietaj",t)
    if m:return int(m[1]),float(m[2].replace(",","."))
    m=re.fullmatch(r"nie[,]? oczekiwany wynik tej proby to "+n,t)
    if m:return None,float(m[1].replace(",","."))
    return None
def marker(raw,project,path,source,answer=None):
    if not probe.safe(path):return None
    metrics={}
    mem.apply(raw,project,'patch',path,None,source,metrics=metrics)
    count=metrics.get('count',0);mask=metrics.get('mask',0)
    if not 1<=count<=12 or metrics.get('passed',count)>=count:return None
    if answer is not None and not any(answer.startswith(f"{label} {path}. Zaliczone {metrics['passed']}/{count}.") for label in ('Plik','Zapamiętałem testy dla')):return None
    return {'path':path,'source':digest(source),'tests':digest(raw),'count':count,'failed':((1<<count)-1)^mask}
def proposal(raw,project,path,source,prior,req):
    current=marker(raw,project,path,source)
    if not current or current!=prior:return HOLD,None,None
    index,value=req
    if index is None:
        candidates=[i+1 for i in range(current['count']) if current['failed']&(1<<i)]
        if len(candidates)!=1:return HOLD,None,None
        index=candidates[0]
    if not 1<=index<=current['count'] or not current['failed']&(1<<(index-1)):return HOLD,None,None
    _,rows,_=mem.checked(raw)[mem.key(project,path)]
    values=mem.numbers(rows[index-1]);args=values[:-1]
    f=probe.Function(source,path.lower().endswith('.gd'))
    try:actual=f.call(args)
    except probe.ZeroDivisor:return DIFFERENT,None,None
    if not math.isclose(actual,value,rel_tol=0,abs_tol=1e-8):return DIFFERENT,None,None
    m={}
    answer,updated=mem.apply(raw,project,'change',path,[values,args+(value,)],source,metrics=m)
    old_mask=((1<<current['count'])-1)^current['failed']
    if not updated or m.get('count')!=current['count'] or m.get('mask')!=(old_mask|(1<<(index-1))):return HOLD,None,None
    return answer+"\nZapamiętałem Twoją korektę oczekiwania po ponownym potwierdzeniu wyniku. Kod bez zmian.",updated,marker(updated,project,path,source)
def handle(chat,a,req):
    w=chat.s.w
    try:
        if not isinstance(a,dict) or a.get('kind')!='project_read' or a.get('project')!=chat.project_key() or not isinstance(a.get(KEY),dict) or w.pending or w.groups:return HOLD,None
        prior=a[KEY];project=chat.project_key();path=prior.get('path')
        if not probe.safe(path):return HOLD,None
        row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()
        if not row:return HOLD,None
        raw=row[0];source=read_bytes(w,path).decode('utf-8')
        answer,updated,next_marker=proposal(raw,project,path,source,prior,req)
        if not updated:return answer,a if marker(raw,project,path,source)==prior else None
        if chat.project_key()!=project or w.pending or w.groups or read_bytes(w,path).decode('utf-8')!=source:return HOLD,None
        with chat.db:
            count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,mem.KEY,raw)).rowcount
            if count!=1:return HOLD,None
        anchor={'kind':'project_read','project':project}
        if next_marker:anchor[KEY]=next_marker
        return answer,anchor
    except (ValueError,OSError,TypeError,KeyError,ArithmeticError,UnicodeError,RecursionError,sqlite3.Error):return HOLD,None
