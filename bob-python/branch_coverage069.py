"""Find an uncovered numeric return branch using actual saved tests and explicit user expectation.
No execution of imported code or inferred expected value.
"""
import re,itertools,sqlite3
from natural_chat import fold
from agent import digest
from project_audit052 import read_bytes
from project_read import scrub
import example_memory059 as mem
import function_probe059 as probe
KEY='branch_coverage069'
HOLD="Nie potwierdziłem aktualnego zestawu testów i prostej funkcji z dwiema gałęziami return. Nie zmieniłem testów ani kodu."
def request(text):
    if not isinstance(text,str) or len(text)>300:return None
    t=" ".join(text.split()).rstrip(" .!?")
    m=re.fullmatch(r"(?iu)(?:sprawd[źz] pokrycie (?:zapisanych )?test[oó]w|czego nie obejmuj[ąa] testy) w (?:pliku )?("+probe.PATH+")",t)
    if m:return 'check',m[1]
    m=re.fullmatch(r"dla tej nowej proby oczekuje "+probe.NUMBER+r"[,]? zapamietaj",fold(t))
    return ('save',float(m[1].replace(',','.'))) if m else None
def inspect(raw,project,path,source):
    probe.require(probe.safe(path) and scrub(source)==source)
    f=probe.Function(source,path.lower().endswith('.gd'))
    probe.require(f.branch is not None)
    sig,rows,_=mem.checked(raw)[mem.key(project,path)]
    probe.require(sig==mem.signature(f))
    metrics={};mem.apply(raw,project,'patch',path,None,source,metrics=metrics)
    probe.require(metrics.get('count')==len(rows))
    examples=[mem.numbers(r)[:-1] for r in rows]
    sides={f.branch_taken(args) for args in examples}
    if len(sides)==2:return "Zapisane testy obejmują 2/2 gałęzi return. To pokrycie dwóch kierunków porównania, nie całego programu.",None
    if metrics.get('passed')!=len(rows):return "Zapisane testy obejmują 1/2 gałęzi return, ale część prób nie przechodzi. Najpierw rozwiąż istniejące błędy.",None
    if len(rows)>=12:return "Zapisane testy obejmują 1/2 gałęzi return. Limit 12 prób jest pełny.",None
    vals=[0,1,-1,2,-2,5,-5,10,-10,50,-50,100,-100]
    for expr in (f.branch[0],f.branch[2]):
        for tok in expr.tokens:
            if re.fullmatch(r"[0-9]{1,7}",tok):
                n=int(tok)
                for v in (n,-n,n-1,n+1,-n-1,-n+1):
                    if v not in vals and len(vals)<24:vals.append(v)
    for args in itertools.product(vals,repeat=len(f.params)):
        try:
            if args in examples or f.branch_taken(args) in sides:continue
            f.call(args) # verify supported finite evaluation, never use as expectation
        except (ValueError,ArithmeticError):continue
        marker={'path':path,'source':digest(source),'tests':digest(raw),'args':list(args),'count':len(rows)}
        return ("Zapisane testy obejmują 1/2 gałęzi return; wszystkie dotychczasowe próby przechodzą. Brakująca gałąź: nowa próba dla "+" i ".join(str(a) for a in args)+". Jaki powinien być oczekiwany wynik? Napisz „Dla tej nowej próby oczekuję [liczba], zapamiętaj”. Nie wyznaczam oczekiwania z badanego kodu."),marker
    return "Zapisane testy obejmują 1/2 gałęzi return. Nie znalazłem poprawnego przykładu w ograniczonej siatce liczb; podaj argumenty ręcznie.",None
def propose(raw,project,path,source,prior,value):
    _,marker=inspect(raw,project,path,source)
    if marker is None or marker!=prior:return HOLD,None
    metrics={};answer,new=mem.apply(raw,project,'save',path,[tuple(marker['args'])+(value,)],source,metrics=metrics)
    if not new or metrics.get('count')!=marker['count']+1 or metrics.get('mask',0)&((1<<marker['count'])-1)!=(1<<marker['count'])-1:return HOLD,None
    report,extra=inspect(new,project,path,source)
    if extra is not None or not report.startswith("Zapisane testy obejmują 2/2"):return HOLD,None
    return answer+"\nZapamiętałem Twoje oczekiwanie dla brakującej gałęzi. "+report+" Kod bez zmian.",new
def handle(chat,a,cmd):
    w=chat.s.w
    try:
        if w.pending or w.groups:return HOLD,None
        project=chat.project_key();mode,value=cmd
        prior=a.get(KEY) if isinstance(a,dict) and a.get('kind')=='project_read' and a.get('project')==project else None
        path=value if mode=='check' else prior.get('path') if isinstance(prior,dict) else None
        if not probe.safe(path):return HOLD,None
        row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()
        if not row:return HOLD,None
        raw=row[0];source=read_bytes(w,path).decode('utf-8')
        if mode=='check':answer,marker=inspect(raw,project,path,source);updated=None
        else:answer,updated=propose(raw,project,path,source,prior,value);marker=None
        live=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()
        if project!=chat.project_key() or w.pending or w.groups or not live or live[0]!=raw or read_bytes(w,path).decode('utf-8')!=source:return HOLD,None
        if updated:
            with chat.db:
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,mem.KEY,raw)).rowcount!=1:return HOLD,None
        anchor={'kind':'project_read','project':project}
        if marker:anchor[KEY]=marker
        return answer,anchor
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,sqlite3.Error,RecursionError):return HOLD,None
