"""Rebuilt host actual recovered read providers and receipt criteria. HOLD."""
import io,hashlib
from pathlib import Path
from types import SimpleNamespace
import goal_contract068 as c,goal_flow068 as g,goal_acceptance069 as a
import png_info052,wav_check055,csv_check053
from program_adapters import safe_path
from personal_memory import sensitive
from project_read import scrub
import controller070 as d
def sha(x):return hashlib.sha256(x).hexdigest()
def prepare(chat,read_goal,criteria_goal,mutate=lambda s:None):
    goal=g.interpret(read_goal);criteria=a.parse(criteria_goal)
    if goal is None or goal.mode not in ('paired','health','dimensions','structure','audio','metadata') or not goal.targets or not criteria or not g.valid_text(read_goal):return None
    steps,err=g.preflight(chat,goal,goal.targets,{},exact=True)
    if err:return None
    base=g.typed_plan(chat,g.sha(read_goal),steps);steps=base['steps']
    if not all(s['tool'] in ('png','wav','csvstructure') for s in steps):return None
    deps={s['id']:[] for s in steps};bindings={}
    for criterion in criteria:
        path,tool,label,op,want,pattern=criterion
        hits=[s for s in steps if s['tool']==tool and s['args']['path']==path]
        if len(hits)!=1 or len(steps)>=6:return None
        src=hits[0];sid='s'+str(len(steps)+1);step={'id':sid,'tool':'inspect_receipt','effect':'local_read','args':{'source_id':src['id'],'path':path,'source_tool':tool,'metric':label,'op':op,'values':list(want)}}
        steps.append(step);deps[sid]=[src['id']];bindings[sid]=(step,criterion,src)
    base=c.build(g.sha(read_goal+'\n'+criteria_goal),chat.project_key(),steps,max_steps=6);exact={s['id']:s for s in steps};snap={}
    def auth(s):return exact.get(s['id'])==s and chat.project_key()==base['project']
    def snapshot(rel):
        p=safe_path(chat.s.w.root,rel);before=p.stat()
        if before.st_size>4*1024*1024:raise ValueError('cap')
        with p.open('rb') as f:raw=f.read(4*1024*1024+1)
        after=safe_path(chat.s.w.root,rel).stat()
        if len(raw)>4*1024*1024 or len(raw)!=after.st_size or (before.st_dev,before.st_ino,before.st_mtime_ns,before.st_size)!=(after.st_dev,after.st_ino,after.st_mtime_ns,after.st_size):raise d.RetryExactRead()
        return raw
    def report(s,raw):
        tool=s['tool']
        return png_info052.report(raw[:33],len(raw)) if tool=='png' else wav_check055.report_stream(io.BytesIO(raw)) if tool=='wav' else csv_check053.report(raw.decode('utf-8','strict'))
    def receipt(s,raw):
        text=report(s,raw)
        if g.verified_report(text,s['tool'],s['args']['path'])[0]!='returned' or sensitive(text) or scrub(text)!=text:return c.step_result(s,'inconclusive',{},'Odczyt nie został w pełni potwierdzony.')
        return c.step_result(s,'verified',{'report_sha':c.digest(text),'step_sha':c.digest(s),'source_sha':sha(raw)},text)
    def read(s,pr):
        if pr or not auth(s):raise ValueError('scope')
        rel=s['args']['path'];raw=snapshot(rel)
        try:r=receipt(s,raw)
        except (ValueError,OSError,UnicodeError):return c.step_result(s,'inconclusive',{},'Odczyt nie został w pełni potwierdzony.')
        mutate(s)
        if sha(snapshot(rel))!=sha(raw):raise d.RetryExactRead()
        snap.clear()
        if r['status']=='verified':snap[s['id']]=raw
        return r
    def historical(s,r,pr):
        if pr or not auth(s) or not c.valid_result(s,r) or r['status']!='verified':return False
        e=r['evidence'];text=r['message']
        return set(e)=={'report_sha','step_sha','source_sha'} and e['report_sha']==c.digest(text) and e['step_sha']==c.digest(s) and c.HEX.fullmatch(e['source_sha']) is not None and g.verified_report(text,s['tool'],s['args']['path'])[0]=='returned' and not sensitive(text) and scrub(text)==text
    def verify(s,r,pr):
        raw=snap.pop(s['id'],None)
        return raw is not None and historical(s,r,pr) and receipt(s,raw)==r
    def criterion(s,prior):
        spec,crit,src=bindings[s['id']]
        if spec!=s or set(prior)!={src['id']} or not historical(src,prior[src['id']],{}):raise ValueError('prerequisite')
        old=prior[src['id']];text=a.render([crit],[SimpleNamespace(kind=src['tool'],path=src['args']['path'])],[old['message']])
        if 'niepotwierdzone 0.' not in text:return c.step_result(s,'inconclusive',{},'Brak dokładnego pomiaru dla kryterium.')
        return c.step_result(s,'verified',{'step_sha':c.digest(s),'receipt_sha':c.digest(old),'report_sha':c.digest(text),'criterion_met':'spełnione 1, niespełnione 0,' in text},text)
    def verify_criterion(s,r,p):return auth(s) and criterion(s,p)==r
    reg={};schema=d.obj({'path':d.string(200),'requested':d.string(200),'expected':d.string(64)},['path','requested'])
    for k in {s['tool'] for s in steps}-{'inspect_receipt'}:
        reg[k]=d.Tool(d.metadata(k,'Odczyt istniejącego lokalnego narzędzia '+k,schema,retry_exact=True),auth,read,verify,historical)
    schema=d.obj({'source_id':d.string(48),'path':d.string(200),'source_tool':d.string(24,('png','wav','csvstructure','json')),'metric':d.string(32,tuple(dict.fromkeys(x[1] for x in a.METRICS))),'op':d.string(2,('=', '<','>','<=','>=')),'values':{'type':'array','items':d.integer(0,99999999),'minItems':1,'maxItems':2}})
    reg['inspect_receipt']=d.Tool(d.metadata('inspect_receipt','Sprawdzenie jawnego kryterium na potwierdzonym odczycie, bez ponownego czytania.',schema,verifier='typed_observation',prerequisites=1),auth,criterion,verify_criterion,verify_criterion)
    return d.build(base,deps,reg),reg
