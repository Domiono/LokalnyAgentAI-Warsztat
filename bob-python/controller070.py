"""Rebuilt local read-only dependency executor, exact host authority; HOLD."""
from dataclasses import dataclass
import json,time,re
import goal_contract068 as c
from auth070 import Auth
VERSION='bob-tool-contract/1'
KEY='local_goal_rebuilt070_HOLD'
TERMINAL={'verified','failed','inconclusive','blocked'}
REASONS={'','dependency_unverified','attempt_limit','adapter_failed','unverified','interrupted_unconfirmed'}
CAP=48000
@dataclass(frozen=True)
class Tool:
    meta:dict;authorize:object;call:object;verify:object;verify_saved:object
def copy(x):return json.loads(c.canonical(x))
def valid_name(x):return isinstance(x,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,47}',x) is not None
def schema_ok(s,d=0):
    if d>3 or not isinstance(s,dict):return False
    k=s.get('type')
    if k=='object':
        if set(s)!={'type','properties','required','additionalProperties'} or s['additionalProperties'] is not False:return False
        p=s['properties'];r=s['required']
        return isinstance(p,dict) and len(p)<=12 and all(valid_name(x) and schema_ok(y,d+1) for x,y in p.items()) and isinstance(r,list) and all(isinstance(x,str) and x in p for x in r) and len(set(r))==len(r)
    if k=='array':return set(s)=={'type','items','minItems','maxItems'} and type(s['minItems']) is int and type(s['maxItems']) is int and 0<=s['minItems']<=s['maxItems']<=8 and schema_ok(s['items'],d+1)
    if k=='string':
        if set(s) not in ({'type','maxLength'},{'type','maxLength','enum'}) or type(s['maxLength']) is not int or not 1<=s['maxLength']<=1000:return False
        e=s.get('enum')
        return e is None and 'enum' not in s or isinstance(e,list) and 1<=len(e)<=32 and all(isinstance(x,str) and 1<=len(x)<=s['maxLength'] for x in e) and len(set(e))==len(e)
    if k=='integer':return set(s)=={'type','minimum','maximum'} and type(s['minimum']) is int and type(s['maximum']) is int and -10**12<=s['minimum']<=s['maximum']<=10**12
    return k=='boolean' and set(s)=={'type'}
def matches(s,v):
    k=s['type']
    if k=='object':return isinstance(v,dict) and set(v)<=set(s['properties']) and set(s['required'])<=set(v) and all(matches(s['properties'][a],b) for a,b in v.items())
    if k=='array':return isinstance(v,list) and s['minItems']<=len(v)<=s['maxItems'] and all(matches(s['items'],x) for x in v)
    if k=='string':return isinstance(v,str) and 1<=len(v)<=s['maxLength'] and all(ord(x)>=32 for x in v) and ('enum' not in s or v in s['enum'])
    if k=='integer':return type(v) is int and s['minimum']<=v<=s['maximum']
    return type(v) is bool
def metadata(tool,description,schema,*,effect='local_read',availability='available',verifier='source_snapshot',retry_exact=False,prerequisites=0,receipt_policy='historical_receipt'):
    network='public_read' if effect=='public_read' else 'none'
    return {'id':tool,'description':description,'effect':effect,'network':network,'availability':availability,'verifier':verifier,'retry_exact':retry_exact,'prerequisites':prerequisites,'receipt_policy':receipt_policy,'input_schema':schema}
def obj(p,required=None):return {'type':'object','properties':p,'required':list(p) if required is None else list(required),'additionalProperties':False}
def string(n,enum=None):return {'type':'string','maxLength':n,**({'enum':list(enum)} if enum is not None else {})}
def integer(lo,hi):return {'type':'integer','minimum':lo,'maximum':hi}
def valid_meta(m):
    return isinstance(m,dict) and set(m)=={'id','description','effect','network','availability','verifier','retry_exact','prerequisites','receipt_policy','input_schema'} and valid_name(m['id']) and m['effect'] in ('local_read','public_read','local_candidate','review_proposal') and m['network']==('public_read' if m['effect']=='public_read' else 'none') and m['availability'] in ('available','limited','unavailable') and m['verifier'] in ('source_snapshot','typed_observation','compiler_diagnostic','public_evidence','artifact_receipt','reviewed_diff') and m['receipt_policy'] in ('historical_receipt','current_snapshot') and type(m['retry_exact']) is bool and (not m['retry_exact'] or m['effect']=='local_read') and type(m['prerequisites']) is int and 0<=m['prerequisites']<=6 and isinstance(m['description'],str) and 1<=len(m['description'])<=180 and schema_ok(m['input_schema']) and c.bounded_json(m,6000)
def catalog(reg):
    if not isinstance(reg,dict) or not 1<=len(reg)<=32 or not all(valid_name(x) for x in reg):raise ValueError('registry')
    out=[]
    for k,t in sorted(reg.items()):
        if not isinstance(t,Tool) or not valid_meta(t.meta) or k!=t.meta['id'] or not all(callable(a) for a in (t.authorize,t.call,t.verify,t.verify_saved)):raise ValueError('metadata')
        out.append(copy(t.meta))
    return {'version':VERSION,'tools':out}
def build(base,deps,reg):
    x={'version':VERSION,'contract':copy(base),'depends':copy(deps),'catalog_sha':c.digest(catalog(reg))}
    return {**x,'execution_sha':c.digest(x)}
def valid_plan(p,reg,expected):
    try:
        if p!=expected or set(p)!={'version','contract','depends','catalog_sha','execution_sha'} or p['version']!=VERSION or not c.bounded_json(p,36000) or p['execution_sha']!=c.digest({k:v for k,v in p.items() if k!='execution_sha'}) or p['catalog_sha']!=c.digest(catalog(reg)):return False
        base=p['contract'];steps=base['steps'];deps=p['depends']
        if not c.valid_plan(base) or base['constraints']['network']!='none' or not 1<=len(steps)<=6 or set(deps)!={s['id'] for s in steps}:return False
        prev=set()
        for s in steps:
            t=reg.get(s['tool']);ds=deps[s['id']]
            if t is None or s['effect']!='local_read' or t.meta['effect']!='local_read' or t.meta['availability']=='unavailable' or not matches(t.meta['input_schema'],s['args']) or not isinstance(ds,list) or not all(isinstance(d,str) and d in prev for d in ds) or len(set(ds))!=len(ds) or len(ds)!=t.meta['prerequisites']:return False
            prev.add(s['id'])
        return all(reg[s['tool']].authorize(copy(s)) is True for s in steps)
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return False
class Store:
    def __init__(self,chat,auth,key=KEY):
        if not isinstance(auth,Auth):raise ValueError('host auth required')
        self.db=chat.db;self.auth=auth;self.key=key
    def load(self):
        r=self.db.execute('SELECT value FROM chat_options WHERE name=?',(self.key,)).fetchone();return None if r is None else r[0]
    def cas(self,old,new):
        with self.db:
            if old is None:return self.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(self.key,new)).rowcount==1
            return self.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(new,self.key,old)).rowcount==1
class RetryExactRead(Exception):pass
def prior(p,rows,s):
    ds=p['depends'][s['id']]
    if any(rows[d]['status']!='verified' for d in ds):return None
    return {d:copy(rows[d]['result']) for d in ds}
def read_state(raw,p,reg,auth):
    row=auth.open(raw)
    if not c.bounded_json(row,CAP) or set(row)!={'version','execution_sha','project','phase','steps'} or row['version']!=VERSION or row['execution_sha']!=p['execution_sha'] or row['project']!=p['contract']['project'] or row['phase'] not in ('running','paused','done'):raise ValueError('state scope')
    steps=p['contract']['steps'];rr=row['steps']
    if len(rr)!=len(steps):raise ValueError('steps')
    earlier={}
    for s,r in zip(steps,rr):
        if set(r)!={'id','status','attempts','result','sha','reason'} or r['id']!=s['id'] or r['status'] not in TERMINAL|{'ready','running'} or type(r['attempts']) is not int or not 0<=r['attempts']<=2 or r['reason'] not in REASONS:raise ValueError('step scope')
        d=prior(p,earlier,s);status=r['status']
        if status=='verified':
            if d is None or not r['attempts'] or r['reason'] or not c.valid_result(s,r['result']) or r['result']['status']!='verified' or r['sha']!=c.digest(r['result']) or reg[s['tool']].verify_saved(copy(s),copy(r['result']),d) is not True:raise ValueError('receipt')
        elif r['result'] is not None or r['sha'] is not None:raise ValueError('unverified receipt')
        if status=='blocked' and r['reason']=='dependency_unverified':
            if r['attempts'] or d is not None or not any(earlier[x]['status'] in TERMINAL-{'verified'} for x in p['depends'][s['id']]):raise ValueError('blocked dependency')
        elif status in TERMINAL|{'running'} and not r['attempts']:raise ValueError('attempt')
        if r['reason']=='interrupted_unconfirmed' and (status!='blocked' or not r['attempts'] or reg[s['tool']].meta['retry_exact']):raise ValueError('interrupted receipt')
        if status=='running' and d is None:raise ValueError('dependency')
        earlier[r['id']]=r
    if (row['phase']=='done')!=all(r['status'] in TERMINAL for r in rr):raise ValueError('phase')
    return row
def run(p,reg,store,*,expected,resume=False,cancelled=lambda:False,progress=lambda _:None,seconds=30,clock=time.monotonic):
    p=copy(p)
    if not valid_plan(p,reg,expected) or not 0<seconds<=30:raise ValueError('unapproved plan')
    raw=store.load();steps=p['contract']['steps']
    if resume:
        row=read_state(raw,p,reg,store.auth)
        if row['phase']=='done':return row
    else:
        if raw is not None and store.auth.open(raw).get('phase')!='done':raise ValueError('unfinished')
        row={'version':VERSION,'execution_sha':p['execution_sha'],'project':p['contract']['project'],'phase':'running','steps':[{'id':s['id'],'status':'ready','attempts':0,'result':None,'sha':None,'reason':''} for s in steps]}
    def save(phase='running'):
        nonlocal raw
        row['phase']='done' if all(r['status'] in TERMINAL for r in row['steps']) else phase
        if not c.bounded_json(row,CAP):raise ValueError('state cap')
        next=store.auth.seal(row)
        if not store.cas(raw,next):raise ValueError('checkpoint conflict')
        raw=next
    save();deadline=clock()+seconds;rows={r['id']:r for r in row['steps']}
    def stop():
        if cancelled() or clock()>=deadline:save('paused');return True
        return False
    def event(s,r,e):progress({'id':s['id'],'tool':s['tool'],'attempt':r['attempts'],'event':e})
    for s in steps:
        r=rows[s['id']]
        if r['status'] in TERMINAL:continue
        if stop():return row
        deps=prior(p,rows,s)
        if deps is None:
            if any(rows[d]['status'] not in TERMINAL for d in p['depends'][s['id']]):raise ValueError('dependency phase')
            r.update(status='blocked',reason='dependency_unverified');save();event(s,r,'blocked');continue
        tool=reg[s['tool']]
        while r['status'] not in TERMINAL:
            if stop():return row
            if r['status']=='running' and not tool.meta['retry_exact']:
                r.update(status='blocked',reason='interrupted_unconfirmed');save();event(s,r,'blocked');break
            if r['attempts']>=2:r.update(status='blocked',reason='attempt_limit');save();event(s,r,'blocked');break
            if c.digest(catalog(reg))!=p['catalog_sha'] or tool.authorize(copy(s)) is not True:raise ValueError('scope changed')
            r.update(status='running',reason='',attempts=r['attempts']+1);save();event(s,r,'started')
            if stop():return row
            try:
                result=tool.call(copy(s),copy(deps))
                if not c.valid_result(s,result):raise ValueError('result')
                ok=result['status']=='verified' and tool.verify(copy(s),copy(result),copy(deps)) is True
                status='verified' if ok else 'failed' if result['status']=='failed' else 'inconclusive';reason='' if ok else 'adapter_failed' if status=='failed' else 'unverified'
            except RetryExactRead:
                status='ready' if tool.meta['retry_exact'] and r['attempts']<2 else 'blocked';reason='' if status=='ready' else 'attempt_limit';result=None
            except Exception:
                status='failed';reason='adapter_failed';result=None
            # Persist the actual verified outcome before observing a pause.
            # Publication is still guarded by the owning scope/controller.
            if c.digest(catalog(reg))!=p['catalog_sha']:raise ValueError('catalog changed')
            r.update(status=status,reason=reason,result=result if status=='verified' else None,sha=c.digest(result) if status=='verified' else None);save();event(s,r,status)
            if stop():return row
    save();return row
