"""Rebuilt authenticated scoped experience bank; research HOLD, no model authority."""
from dataclasses import dataclass
import io,os,re,time,hashlib,hmac
import goal_contract068 as c
from auth070 import Auth
import controller070 as d,providers070 as p
from natural_chat import fold
from program_adapters import safe_path
import png_info052,wav_check055,csv_check053

BANK_KEY="experience_bank070_HOLD"
DOMAIN=b"BobAI/experience-bank070/2\0"
MAX_ROWS=16
MAX_AGE=30*24*60*60
@dataclass(frozen=True)
class Bound:
    # Construct only by trusted host binder, never provider JSON.
    plan:dict
    registry:dict
    chat:object
@dataclass(frozen=True)
class TeachApproval:
    project:str
    execution_sha:str
    checkpoint_sha:str
@dataclass(frozen=True)
class Preview:
    project:str
    execution_sha:str
    receipt_id:str
    bank_sha:str
@dataclass(frozen=True)
class SelectApproval:
    receipt_id:str
    project:str
    execution_sha:str

def literal_guard(text):
    if not isinstance(text,str) or not text.strip() or len(text)>800:return False
    # Extra narrow defensive gate, not a general intent classifier. The host
    # must independently authorize a read-only goal and existing exact binder.
    s=fold(text)
    if any(q in text for q in ('"','„','”','«','»','`')):return False
    if re.search(r'\b(?:nadpis\w*|usun\w*|skasuj\w*|zapisz\w*|wyslij\w*|udostepnij\w*|uruchom\w*|zmien\w*|zastap\w*)\b',s):return False
    if re.search(r'\b(?:nie|bez)\s+(?:odczyt\w*|sprawdz\w*|pokaz\w*|czyta\w*|podaw\w*)\b',s):return False
    return True

def bind(chat,read_goal,criteria_goal,*,host_read_authorized):
    if host_read_authorized is not True or not literal_guard(read_goal) or not literal_guard(criteria_goal):return None
    prepared=p.prepare(chat,read_goal,criteria_goal)
    if prepared is None:return None
    plan,reg=prepared
    if not d.valid_plan(plan,reg,plan) or chat.project_key()!=plan['contract']['project']:return None
    return Bound(plan,reg,chat)

def role_shape(b):
    if type(b) is not Bound or b.chat.project_key()!=b.plan['contract']['project'] or not d.valid_plan(b.plan,b.registry,b.plan):raise ValueError("unapproved current scope")
    steps=b.plan['contract']['steps'];ids={s['id']:i for i,s in enumerate(steps)};roles=[]
    for s in steps:
        a=s['args'];row={'tool':s['tool'],'depends':[ids[x] for x in b.plan['depends'][s['id']]]}
        if s['tool']=='inspect_receipt':
            row.update(source_tool=a['source_tool'],metric=a['metric'],op=a['op'],values=a['values'],source=ids[a['source_id']])
        elif s['tool'] in ('png','wav','csvstructure'):
            # Existing host binder and schemas fix exact metric role for these supported adapters.
            if a['requested']!=a['path']:raise ValueError('exact filename required')
            row.update(expected=a.get('expected',''))
        else: raise ValueError("unsupported")
        roles.append(row)
    # Only digest, never role values / filenames / user text stored.
    return c.digest({'controller_version':b.plan['version'],'catalog_sha':b.plan['catalog_sha'],'roles':roles})

def digest_raw(raw):
    if not isinstance(raw,str):raise ValueError("receipt")
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()

def verify_current_sources(b,row):
    """Independent actual current byte and report verification before teaching."""
    if type(b) is not Bound or b.chat.project_key()!=b.plan['contract']['project']:return False
    for s,r in zip(b.plan['contract']['steps'],row['steps']):
        if s['tool']=='inspect_receipt':continue
        rel=s['args']['path']
        # Revalidate with the same tested handle-bound local snapshot as
        # the actual read controller. No ordinary open() fallback.
        if os.name=='nt':from snapshot_windows070 import permitted
        else:from snapshot070 import permitted
        raw,_=permitted(b.chat.s.w.root,rel)
        if s['tool']=='png':report=png_info052.report(raw[:33],len(raw))
        elif s['tool']=='wav':report=wav_check055.report_stream(io.BytesIO(raw))
        elif s['tool']=='csvstructure':report=csv_check053.report(raw.decode('utf-8','strict'))
        else:return False
        receipt=r['result']
        if receipt['message']!=report or receipt['evidence']['source_sha']!=hashlib.sha256(raw).hexdigest() or receipt['evidence']['report_sha']!=c.digest(report):return False
    return True

class Bank:
    def __init__(self,chat,checkpoint_auth,bank_key,*,clock=time.time,fresh=verify_current_sources):
        if not isinstance(checkpoint_auth,Auth) or type(bank_key) is not bytes or len(bank_key)!=32 or hmac.compare_digest(checkpoint_auth._key,bank_key):raise ValueError("separate host keys")
        self.chat=chat;self.db=chat.db;self.checkpoint_auth=checkpoint_auth;self.auth=Auth(bank_key,DOMAIN);self.clock=clock;self.fresh=fresh
        # Both independent host key handles required, domain-separate challenge.
        self.keyset=self.auth.tag({'keyset_binding':checkpoint_auth.tag({'purpose':'experience-bank070-keyset/2'})})
    def _raw(self):
        r=self.db.execute('SELECT value FROM chat_options WHERE name=?',(BANK_KEY,)).fetchone();return None if r is None else r[0]
    def _load(self,*,allow_empty=False):
        raw=self._raw()
        if raw is None:
            if not allow_empty:raise ValueError("bank missing")
            return raw,{'version':2,'keyset':self.keyset,'rows':[]}
        obj=self.auth.open(raw)
        if set(obj)!={'version','keyset','rows'} or obj['version']!=2 or obj['keyset']!=self.keyset or not isinstance(obj['rows'],list) or len(obj['rows'])>MAX_ROWS:raise ValueError("bank scope")
        seen=set()
        for r in obj['rows']:
            if set(r)!={'id','project','shape','checkpoint_sha','created','expires','revoked'} or not all(isinstance(r[k],str) and c.HEX.fullmatch(r[k]) for k in ('id','project','shape','checkpoint_sha')) or type(r['created']) is not int or type(r['expires']) is not int or r['expires']!=r['created']+MAX_AGE or type(r['revoked']) is not bool or r['id'] in seen:raise ValueError("bank row")
            if c.digest({k:r[k] for k in ('project','shape','checkpoint_sha','created','expires')})!=r['id']:raise ValueError("receipt identity")
            seen.add(r['id'])
        return raw,obj
    def _save(self,old,obj):
        new=self.auth.seal(obj)
        with self.db:
            if old is None:n=self.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(BANK_KEY,new)).rowcount
            else:n=self.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(new,BANK_KEY,old)).rowcount
            if n!=1:raise ValueError("bank conflict")
    def current_checkpoint(self,b):
        # Host adapter may override with exact authorized session storage.
        # Default existing prototype contract remains unchanged.
        return d.Store(self.chat,self.checkpoint_auth).load()
    def teach(self,b,checkpoint_raw,approval):
        # Trust exact current authenticated checkpoint, never raw model/provided digest.
        try:
            if type(b) is not Bound or b.chat is not self.chat or type(approval) is not TeachApproval:return None
            shape=role_shape(b);project=b.plan['contract']['project'];raw_sha=digest_raw(checkpoint_raw)
            if approval!=TeachApproval(project,b.plan['execution_sha'],raw_sha):return None
            old,obj=self._load(allow_empty=True)
            row=d.read_state(checkpoint_raw,b.plan,b.registry,self.checkpoint_auth)
            if row['phase']!='done' or any(r['status']!='verified' for r in row['steps']):return None
            if self.current_checkpoint(b)!=checkpoint_raw:return None
            if self.fresh(b,row) is not True:return None
            # Recheck exact current authenticated checkpoint and scope before store.
            if self.current_checkpoint(b)!=checkpoint_raw or role_shape(b)!=shape:return None
            now=int(self.clock());r={'project':project,'shape':shape,'checkpoint_sha':raw_sha,'created':now,'expires':now+MAX_AGE}
            r={'id':c.digest(r),**r,'revoked':False}
            # One current representative per exact role in a project. A repeat
            # explicit teach is backed by a NEW fresh verified checkpoint, not a
            # replay, and atomically replaces equivalent unrevoked records.
            same=[x for x in obj['rows'] if x['project']==project and x['shape']==shape]
            if any(x['revoked'] or x['created']>now or x['checkpoint_sha']==raw_sha for x in same):return None
            obj['rows']=[x for x in obj['rows'] if x not in same]
            if len(obj['rows'])>=MAX_ROWS or any(x['id']==r['id'] for x in obj['rows']):return None
            obj['rows'].append(r);self._save(old,obj);return r['id']
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError):return None
    def preview(self,b):
        try:
            if type(b) is not Bound or b.chat is not self.chat:return None
            shape=role_shape(b);project=b.plan['contract']['project'];raw,obj=self._load();now=int(self.clock())
            same=[r for r in obj['rows'] if r['project']==project and r['shape']==shape]
            # Do not let a legacy duplicate circumvent a method-level revoke.
            # Ambiguous old records require explicit cleanup/new verified teach.
            if any(r['revoked'] or r['created']>now for r in same):return None
            rows=[r for r in same if r['created']<=now<r['expires']]
            if len(rows)!=1:return None
            # Path-free advisory, no old output or execution.
            return Preview(project,b.plan['execution_sha'],rows[0]['id'],digest_raw(raw))
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError):return None
    def confirm(self,b,preview,approval):
        # Caller can only select this current independently bound exact plan.
        if type(preview) is not Preview or type(approval) is not SelectApproval:return False
        return approval==SelectApproval(preview.receipt_id,preview.project,preview.execution_sha) and self.preview(b)==preview
    def revoke(self,receipt_id,*,host_clear_authorized):
        if host_clear_authorized is not True:return False
        try:
            old,obj=self._load();rows=[r for r in obj['rows'] if r['id']==receipt_id and r['project']==self.chat.project_key() and not r['revoked']]
            if len(rows)!=1:return False
            rows[0]['revoked']=True;self._save(old,obj);return True
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError):return False
