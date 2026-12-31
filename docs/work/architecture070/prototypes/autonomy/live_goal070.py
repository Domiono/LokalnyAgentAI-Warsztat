"""Rebuilt live goal supersession HOLD. Export is proposal only; never writes."""
import uuid,re,hashlib
import goal_contract068 as c
from program_adapters import safe_path
from personal_memory import sensitive
from project_read import scrub
import textdiff053
from natural_chat import fold
from controller070 import Store,copy
KEY='live_goal_rebuilt070_HOLD'
DOMAIN=b'BobAI/live-goal070/1\0'
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode()).hexdigest()
def snapshot(chat,rel):
    path=safe_path(chat.s.w.root,rel,{'.txt'})
    if path.stat().st_size>64*1024:raise ValueError('text cap')
    before=path.stat()
    with path.open('rb') as f:raw=f.read(64*1024+1)
    after=safe_path(chat.s.w.root,rel,{'.txt'}).stat()
    if len(raw)>64*1024 or len(raw)!=after.st_size or (before.st_dev,before.st_ino,before.st_mtime_ns,before.st_size)!=(after.st_dev,after.st_ino,after.st_mtime_ns,after.st_size):raise ValueError('changed snapshot')
    text=raw.decode('utf-8','strict')
    if sensitive(text) or scrub(text)!=text:raise ValueError('private text')
    return raw,text
def compare(chat,paths):
    a,b=[snapshot(chat,p) for p in paths]
    report=textdiff053.report(a[1],b[1])
    if not report.startswith('Różnice tekstowe:') or sensitive(report) or scrub(report)!=report or len(report)>4000:raise ValueError('unverified diff')
    hashes=[sha(a[0]),sha(b[0])]
    if [sha(snapshot(chat,p)[0]) for p in paths]!=hashes:raise ValueError('source changed')
    return {'paths':list(paths),'source_sha':hashes,'report':report,'report_sha':sha(report)}
def ticket(row):
    return {k:row[k] for k in ('incarnation','generation','project','goal_sha','plan_sha')}
def valid(row):
    if not isinstance(row,dict) or set(row)!={'incarnation','generation','project','goal_sha','plan_sha','mode','receipt','pending','revoked'} or row['mode'] not in ('export_proposal','chat_only','needs_fresh'):return False
    if not re.fullmatch('[a-f0-9]{32}',row['incarnation']) or type(row['generation']) is not int or row['generation']<1 or any(not c.HEX.fullmatch(row[k]) for k in ('project','goal_sha','plan_sha')):return False
    r=row['receipt']
    if not isinstance(r,dict) or set(r)!={'paths','source_sha','report','report_sha'} or len(r['paths'])!=2 or len(set(r['paths']))!=2 or len(r['source_sha'])!=2 or not all(c.HEX.fullmatch(x) for x in r['source_sha']) or sha(r['report'])!=r['report_sha'] or not r['report'].startswith('Różnice tekstowe:'):return False
    if row['plan_sha']!=c.digest({'goal_sha':row['goal_sha'],'project':row['project'],'mode':row['mode'],'paths':r['paths']}):return False
    if row['mode']=='export_proposal':
        p=row['pending']
        if not isinstance(p,dict) or set(p)!={'id','status','output','preview_sha'} or p['status'] not in ('waiting','proposal_ready') or not re.fullmatch('[a-f0-9]{32}',p['id']) or not re.fullmatch(r'[A-Za-z0-9_-]+\.txt',p['output']):return False
        return p['preview_sha']==(None if p['status']=='waiting' else sha(r['report'])) and row['revoked'] is None
    return row['pending'] is None and isinstance(row['revoked'],dict) and set(row['revoked'])=={'incarnation','proposal_id'} and all(re.fullmatch('[a-f0-9]{32}',v) for v in row['revoked'].values())
class Live:
    def __init__(self,chat,auth):self.chat=chat;self.store=Store(chat,auth,KEY)
    def load(self):
        raw=self.store.load()
        if raw is None:return raw,None
        row=self.store.auth.open(raw)
        if not valid(row) or row['project']!=self.chat.project_key():raise ValueError('goal scope')
        return raw,row
    def save(self,raw,row):
        if not valid(row) or not self.store.cas(raw,self.store.auth.seal(row)):raise ValueError('goal conflict')
    def start(self,user_read,explicit_output):
        """Host receives exact independently validated read request and export
        proposal destination. This prototype NEVER authorizes actual writing."""
        paths=textdiff053.request(user_read)
        if not paths or paths[0]==paths[1] or not re.fullmatch(r'[A-Za-z0-9_-]+\.txt',explicit_output) or any(p==explicit_output for p in paths):raise ValueError('scope')
        raw,old=self.load()
        if old is not None:raise ValueError('already active')
        receipt=compare(self.chat,paths);goal=sha(user_read+'\n'+explicit_output);project=self.chat.project_key();mode='export_proposal'
        row={'incarnation':uuid.uuid4().hex,'generation':1,'project':project,'goal_sha':goal,'plan_sha':c.digest({'goal_sha':goal,'project':project,'mode':mode,'paths':receipt['paths']}),'mode':mode,'receipt':receipt,'pending':{'id':uuid.uuid4().hex,'status':'waiting','output':explicit_output,'preview_sha':None},'revoked':None}
        self.save(raw,row);return ticket(row),row['pending']['id']
    def proposal_completion(self,old_ticket,proposal_id,preview):
        """Synthetic stale async completion gate. No export write callback exists."""
        raw,row=self.load()
        if row is None or ticket(row)!=old_ticket or row['mode']!='export_proposal' or row['pending']['id']!=proposal_id or row['pending']['status']!='waiting':return False
        if not isinstance(preview,bytes) or sha(preview)!=row['receipt']['report_sha']:return False
        row['pending'].update(status='proposal_ready',preview_sha=sha(preview))
        try:self.save(raw,row);return True
        except ValueError:return False
    def supersede(self,old_ticket,user_text,host_intent):
        """Explicit host recognized correction; not generic model authorization.
        The exact acceptance phrase binds only to active export proposal."""
        raw,row=self.load()
        if row is None or ticket(row)!=old_ticket or row['mode']!='export_proposal' or host_intent!='chat_only' or fold(user_text).strip().rstrip('.!?')!='jednak nic nie zapisuj, pokaz tylko roznice w rozmowie':raise ValueError('unconfirmed correction')
        old=row['incarnation'];pid=row['pending']['id'];receipt=row['receipt']
        try:unchanged=[sha(snapshot(self.chat,p)[0]) for p in receipt['paths']]==receipt['source_sha']
        except (ValueError,OSError,UnicodeError):unchanged=False
        mode='chat_only' if unchanged else 'needs_fresh';goal=sha(user_text)
        nxt={'incarnation':uuid.uuid4().hex,'generation':row['generation']+1,'project':row['project'],'goal_sha':goal,'plan_sha':c.digest({'goal_sha':goal,'project':row['project'],'mode':mode,'paths':receipt['paths']}),'mode':mode,'receipt':receipt,'pending':None,'revoked':{'incarnation':old,'proposal_id':pid}}
        self.save(raw,nxt)
        return ticket(nxt),('Zapis anulowany. '+receipt['report'] if unchanged else 'Zapis anulowany. Pliki zmieniły się; poprzednie porównanie nie jest aktualne.')
    def authorize_write(self,*_):return False  # read-only/proposal pilot, no write capability
