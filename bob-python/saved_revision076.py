"""Host-only synthetic prototype; explicit typed revisions. No chat/model or file import authority.
SQLite stores immutable locally verified versions and CAS head; exact exported bytes must be supplied.
"""
import copy,dataclasses,hashlib,hmac,json,re,secrets,sqlite3,time
from pathlib import Path
import goal_contract068 as c
from geometry_desktop_review070 import need,sha,Hold,LocalRuntime
from spatial_assembly075 import strict_plan,prepare,keys,validate
from geometry_chat_pilot import verify_mesh
from assembly_mesh071 import export
from revision_pilot070 import nearest
from scene_render066 import scene
from glb_preview060 import raster
from auth070 import Auth

def canon(x):return c.canonical(x).encode()
def hex64(x):return type(x)==str and bool(re.fullmatch('[a-f0-9]{64}',x))
def exact_json(raw):
 need(type(raw)==bytes and len(raw)<=16*1024*1024);v=json.loads(raw);need(canon(v)==raw);return v

def edit(spec,ops):
 need(type(ops)==list and 1<=len(ops)<=8 and c.bounded_json(ops,12000));result=copy.deepcopy(spec);touched=set()
 for op in ops:
  need(type(op)==dict);mode=op.get('op')
  if mode=='set':
   need(keys(op,'op id field before after') and op['field'] in ('dimensions','center','pivot','material') and type(op['id'])==str)
   row=[p for p in result['parts'] if p['id']==op['id']];need(len(row)==1);r=row[0];k=(op['id'],op['field']);need(k not in touched and canon(r[op['field']])==canon(op['before']) and canon(op['before'])!=canon(op['after']));touched.add(k);r[op['field']]=copy.deepcopy(op['after'])
  elif mode=='append_hole':
   need(keys(op,'op id hole') and type(op['id'])==str);row=[p for p in result['parts'] if p['id']==op['id']];need(len(row)==1);row[0]['holes'].append(copy.deepcopy(op['hole']))
  elif mode=='append_part':
   need(keys(op,'op part contact') and type(op['part'])==dict and type(op['contact'])==list and len(op['contact'])==2 and op['part'].get('id') in op['contact']);result['parts'].append(copy.deepcopy(op['part']));result['contacts'].append(copy.deepcopy(op['contact']))
  else:raise Hold('Nieobsługiwana zmiana przestrzenna')
 validate(result);need(result!=spec);return result

def verify(goal,scope,spec,receipts):
 plan,checks,_,_=strict_plan(prepare(goal,scope,spec,host_confirmed=True),goal,scope)
 need(set(receipts)=={p['id'] for p in plan['parts']});raw,proof=export(plan,receipts)
 for p in plan['parts']:
  name=p['id'];v,f,_=verify_mesh(canon(p['approved']['geometry']),receipts[name])
  for check in checks[name]:
   got=nearest(v,f,check);want=check['distance'];need(got is None if want is None else got is not None and abs(got-want)<=.001)
 return plan,raw,proof

@dataclasses.dataclass(frozen=True)
class Draft:
 token:str;scope:str;parent:str|None;head_epoch:int;parent_glb:str|None;goal:str;spec:bytes;ops:bytes;until:float

@dataclasses.dataclass(frozen=True)
class Preview:
 token:str;draft:Draft;record:bytes;receipts:tuple;glb:bytes;png:bytes;computed:tuple

class Store:
 def __init__(self,protected,runtime,*,enabled=False,clock=time.monotonic):
  self.protected=protected;need(protected.status()=='enabled' and protected.purpose==b'BobAI/spatial-revision076/protected-key/1\0');self.runtime=runtime;self.enabled=enabled is True;self.clock=clock;self.pending=None;self.preview=None;self.auth=Auth(protected.key(),b'BobAI/spatial-revision076/1\0');self.guard=self.auth.tag({'domain':'saved-spatial-guard'});self.key_epoch=protected.epoch
  self.db=protected.db;self.db.isolation_level=None;self.db.execute('PRAGMA foreign_keys=ON');self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=FULL');self.db.executescript('CREATE TABLE IF NOT EXISTS versions(id TEXT PRIMARY KEY,scope TEXT NOT NULL,parent TEXT, record BLOB NOT NULL,receipts BLOB NOT NULL,glb BLOB NOT NULL,tag TEXT NOT NULL,FOREIGN KEY(parent) REFERENCES versions(id)); CREATE TABLE IF NOT EXISTS heads(scope TEXT PRIMARY KEY,id TEXT NOT NULL REFERENCES versions(id),epoch INTEGER NOT NULL CHECK(epoch>=1),tag TEXT NOT NULL);')
 def close(self):self.cancel();self.protected.close()
 def device(self):
  need(self.protected.db is self.db and self.protected.epoch==self.key_epoch and self.protected.status()=='enabled' and hmac.compare_digest(Auth(self.protected.key(),b'BobAI/spatial-revision076/1\0').tag({'domain':'saved-spatial-guard'}),self.guard))
 def head_tag(self,scope,version,epoch):return self.auth.tag({'kind':'head','scope':scope,'version':version,'epoch':epoch})
 def version_tag(self,scope,version,parent,record,receipts,glb):return self.auth.tag({'kind':'version','scope':scope,'version':version,'parent':parent,'record':sha(record),'receipts':sha(receipts),'glb':sha(glb)})
 def cancel(self):self.pending=self.preview=None
 def head_state(self,scope):
  self.device();need(hex64(scope));x=self.db.execute('SELECT id,epoch,tag FROM heads WHERE scope=?',(scope,)).fetchone();need(x is None or hex64(x[0]) and type(x[1])==int and 1<=x[1]<=2**53-1 and hmac.compare_digest(x[2],self.head_tag(scope,x[0],x[1])));need(x is not None or not self.db.execute('SELECT 1 FROM versions WHERE scope=?',(scope,)).fetchone());return (None,0) if x is None else x[:2]
 def head(self,scope):return self.head_state(scope)[0]
 def _read(self,scope,version):
  self.device();need(hex64(scope) and hex64(version));r=self.db.execute('SELECT parent,record,receipts,glb,tag FROM versions WHERE id=? AND scope=?',(version,scope)).fetchone();need(r is not None)
  parent,raw,rr,glb,tag=r;need(hmac.compare_digest(tag,self.version_tag(scope,version,parent,raw,rr,glb)));rec=exact_json(raw);need(keys(rec,'schema scope parent parent_glb goal spec ops plan_sha glb_sha receipts_sha') and rec['schema']=='bob.spatial.version.1' and rec['scope']==scope and rec['parent']==parent and sha(raw)==version and sha(glb)==rec['glb_sha'])
  need(type(glb)==bytes and 28<=len(glb)<=8*1024*1024);rj=exact_json(rr);need(type(rj)==dict and all(type(v)==str and len(v)<=4*1024*1024 for v in rj.values()));receipts={k:bytes.fromhex(v) for k,v in rj.items()};need({k:sha(v) for k,v in receipts.items()}==rec['receipts_sha']);plan,rebuilt,proof=verify(rec['goal'],scope,rec['spec'],receipts);need(sha(canon(plan))==rec['plan_sha'] and rebuilt==glb)
  return rec,receipts,glb,plan,proof
 def load(self,scope,version,source_bytes):
  state=self.head_state(scope);need(self.enabled and state[0]==version and type(source_bytes)==bytes)
  current=self._read(scope,version);need(current[2]==source_bytes);seen=set();v=version;child=current
  for _ in range(16):
   need(v not in seen);seen.add(v);rec=child[0];parent=rec['parent']
   if parent is None:need(rec['parent_glb'] is None and rec['ops']==[] and self.head_state(scope)==state);return current
   prev=self._read(scope,parent);need(rec['parent_glb']==sha(prev[2]) and edit(prev[0]['spec'],rec['ops'])==rec['spec']);v=parent;child=prev
  raise Hold('Przekroczono ograniczenie historii rewizji')
 def _draft(self,scope,parent,old,goal,spec,ops,explicit,expected_state):
  need(self.enabled and explicit is True and hex64(scope) and expected_state[0]==parent and self.head_state(scope)==expected_state);strict_plan(prepare(goal,scope,spec,host_confirmed=True),goal,scope)
  need(self.head_state(scope)==expected_state);d=Draft(secrets.token_hex(32),scope,parent,expected_state[1],old,goal,canon(spec),canon(ops),self.clock()+30);self.pending=d;self.preview=None;return d
 def create(self,scope,goal,spec,*,explicit=False):return self._draft(scope,None,None,goal,spec,[],explicit,(None,0))
 def offer(self,scope,version,source_bytes,goal,ops,*,explicit=False):
  need(explicit is True);state=self.head_state(scope);old=self.load(scope,version,source_bytes);return self._draft(scope,version,sha(source_bytes),goal,edit(old[0]['spec'],ops),ops,explicit,state)
 def active(self,d):return self.enabled and self.pending is d and self.clock()<=d.until and self.head_state(d.scope)==(d.parent,d.head_epoch)
 def run(self,d,*,explicit=False,confirmed_idle=lambda:False,cancelled=lambda:False):
  need(self.pending is d and self.preview is None and explicit is True)
  def live():return self.active(d) and not cancelled() and self.active(d)
  try:
   need(live() and confirmed_idle() is True and live());need(isinstance(self.runtime,LocalRuntime) and self.runtime.verify() and live())
   spec=exact_json(d.spec);ops=exact_json(d.ops);plan,checks,_,_=strict_plan(prepare(d.goal,d.scope,spec,host_confirmed=True),d.goal,d.scope)
   prior={};old_plan={}
   if d.parent is not None:
    old=self._read(d.scope,d.parent);need(sha(old[2])==d.parent_glb and edit(old[0]['spec'],ops)==spec);prior=old[1];old_plan={p['id']:p['approved']['geometry'] for p in old[3]['parts']}
   receipts={};computed=[]
   for p in plan['parts']:
    need(live());n=p['id'];g=p['approved']['geometry']
    if n in prior and canon(old_plan[n])==canon(g):receipts[n]=prior[n]
    else:receipts[n]=self.runtime.run(p['approved'],lambda:not live());computed.append(n)
   need(live());plan,glb,proof=verify(d.goal,d.scope,spec,receipts);tri,_,_=scene(glb);png=raster(tri,'iso');need(live())
   rec={'schema':'bob.spatial.version.1','scope':d.scope,'parent':d.parent,'parent_glb':d.parent_glb,'goal':d.goal,'spec':spec,'ops':ops,'plan_sha':sha(canon(plan)),'glb_sha':sha(glb),'receipts_sha':{k:sha(v) for k,v in receipts.items()}}
   p=Preview(secrets.token_hex(32),d,canon(rec),tuple(sorted(receipts.items())),bytes(glb),bytes(png),tuple(computed));self.preview=p;return p,proof
  except Exception:
   if self.pending is d:self.cancel()
   raise
 def adopt(self,scope,goal,spec,receipts,raw,*,explicit=False):
  need(explicit is True and self.head_state(scope)==(None,0) and self.pending is None and self.preview is None)
  plan,verified,_=verify(goal,scope,spec,receipts);need(verified==raw)
  d=self.create(scope,goal,spec,explicit=True)
  rec={'schema':'bob.spatial.version.1','scope':scope,'parent':None,'parent_glb':None,'goal':goal,'spec':spec,'ops':[],'plan_sha':sha(canon(plan)),'glb_sha':sha(raw),'receipts_sha':{k:sha(v) for k,v in receipts.items()}}
  p=Preview(secrets.token_hex(32),d,canon(rec),tuple(sorted(receipts.items())),bytes(raw),b'',());self.preview=p
  try:return self.keep(p,explicit=True)
  except Exception:self.cancel();raise
 def keep(self,p,*,explicit=False):
  need(self.preview is p and explicit is True and self.active(p.draft));d=p.draft;rec=exact_json(p.record);r=dict(p.receipts);plan,raw,_=verify(d.goal,d.scope,exact_json(d.spec),r);need(raw==p.glb and sha(raw)==rec['glb_sha'] and rec['receipts_sha']=={k:sha(v) for k,v in r.items()} and rec['plan_sha']==sha(canon(plan)))
  version=sha(p.record);self.db.execute('BEGIN IMMEDIATE')
  try:
   need(self.head_state(d.scope)==(d.parent,d.head_epoch) and self.active(d));need(self.db.execute('SELECT count(*) FROM versions WHERE scope=?',(d.scope,)).fetchone()[0]<16)
   rr=canon({k:v.hex() for k,v in r.items()});self.db.execute('INSERT INTO versions VALUES (?,?,?,?,?,?,?)',(version,d.scope,d.parent,p.record,rr,p.glb,self.version_tag(d.scope,version,d.parent,p.record,rr,p.glb)))
   if d.parent is None:self.db.execute('INSERT INTO heads VALUES (?,?,1,?)',(d.scope,version,self.head_tag(d.scope,version,1)))
   else:need(self.db.execute('UPDATE heads SET id=?,epoch=epoch+1,tag=? WHERE scope=? AND id=? AND epoch=?',(version,self.head_tag(d.scope,version,d.head_epoch+1),d.scope,d.parent,d.head_epoch)).rowcount==1)
   self.db.execute('COMMIT')
  except Exception:self.db.execute('ROLLBACK');raise
  self.cancel();return version,bytes(p.glb)
 def erase_snapshot(self):
  # Only this dedicated private DB, exact schema, no foreign tables/triggers.
  self.device();need(self.pending is None and self.preview is None)
  schema=self.db.execute("SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
  need(set(schema)=={('table','versions'),('table','heads'),('table','key_state'),('table','chat_options')})
  cols={'versions':['id','scope','parent','record','receipts','glb','tag'],'heads':['scope','id','epoch','tag'],'key_state':['id','phase','envelope'],'chat_options':['name','value']}
  for table,expected in cols.items():need([r[1] for r in self.db.execute('PRAGMA table_info('+table+')')]==expected)
  need(self.db.execute('PRAGMA secure_delete').fetchone()[0]==1 and self.db.execute('PRAGMA foreign_keys').fetchone()[0]==1 and self.db.execute('PRAGMA journal_mode').fetchone()[0]=='delete' and not self.db.execute('SELECT 1 FROM chat_options').fetchone())
  heads=[];versions=[];scopes=set();size=0
  for scope,version,epoch,tag in self.db.execute('SELECT scope,id,epoch,tag FROM heads ORDER BY scope'):
   need(len(heads)<256 and hex64(scope) and hex64(version) and type(epoch)==int and epoch>=1 and type(tag)==str and hmac.compare_digest(tag,self.head_tag(scope,version,epoch)));heads.append([scope,version,epoch,tag]);scopes.add(scope)
  for version,scope,parent,record,receipts,glb,tag in self.db.execute('SELECT id,scope,parent,record,receipts,glb,tag FROM versions ORDER BY id'):
   need(len(versions)<256 and hex64(version) and scope in scopes and (parent is None or hex64(parent)) and type(record)==type(receipts)==type(glb)==bytes and type(tag)==str)
   size+=len(record)+len(receipts)+len(glb);need(size<=64*1024*1024 and len(record)<=65536 and len(receipts)<=16*1024*1024 and len(glb)<=8*1024*1024 and sha(record)==version and hmac.compare_digest(tag,self.version_tag(scope,version,parent,record,receipts,glb)));versions.append([version,scope,parent,tag])
  ids={r[0]:r[1] for r in versions};need(all(ids.get(v)==scope for scope,v,_,_ in heads) and all(parent is None or ids.get(parent)==scope for _,scope,parent,_ in versions) and scopes==set(ids.values()))
  state=self.protected._row();need(state[0]=='enabled' and type(state[1])==bytes)
  return {'versions':len(versions),'scopes':len(scopes),'fingerprint':self.auth.tag({'kind':'erase-review','heads':heads,'versions':versions,'key_envelope_sha':sha(state[1])})}
 def erase(self,expected,*,explicit=False):
  need(explicit is True and type(expected)==dict and set(expected)=={'versions','scopes','fingerprint'} and type(expected['versions'])==int and type(expected['scopes'])==int and hex64(expected['fingerprint']));self.db.execute('BEGIN IMMEDIATE')
  try:
   actual=self.erase_snapshot();need(actual==expected)
   self.db.execute('DELETE FROM heads');self.db.execute('DELETE FROM versions')
   need(not self.db.execute('SELECT 1 FROM heads').fetchone() and not self.db.execute('SELECT 1 FROM versions').fetchone())
   need(self.db.execute("UPDATE key_state SET phase='disabled',envelope=NULL WHERE id=1 AND phase='enabled'").rowcount==1 and self.protected._row()==('disabled',None))
   self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
  self.cancel();return {'erased_versions':actual['versions'],'erased_scopes':actual['scopes'],'retained_local':False,'exported_files_untouched':True}
 def undo(self,scope,version,source_bytes,*,explicit=False):
  need(explicit is True);state=self.head_state(scope);old=self.load(scope,version,source_bytes);parent=old[0]['parent'];need(parent is not None);prev=self._read(scope,parent)
  self.db.execute('BEGIN IMMEDIATE')
  try:
   self.device();need(self.head_state(scope)==state and self.db.execute('UPDATE heads SET id=?,epoch=epoch+1,tag=? WHERE scope=? AND id=? AND epoch=?',(parent,self.head_tag(scope,parent,state[1]+1),scope,version,state[1])).rowcount==1);self.db.execute('COMMIT')
  except Exception:self.db.execute('ROLLBACK');raise
  self.cancel();return parent,prev[2]
