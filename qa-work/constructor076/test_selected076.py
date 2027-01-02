import sys,pathlib,json,ast,inspect,tempfile,hashlib
import os
BASE=pathlib.Path(__file__).resolve().parent
assert os.name=='nt' or sys.argv[1:]==['--linux-preflight']
product=BASE.parent.parent/'bob-python'
assert hashlib.sha256((product/'python_signature_graph073.py').read_bytes()).hexdigest()=='a4869fdf2e4cc2cf0a246f715bd21ed018c517aab63dd00db3fa21fac1367295'
assert hashlib.sha256((BASE/'locked.json').read_bytes()).hexdigest()=='2579388a380519af2601da0bfb164ba2a65912aa45a7330a921d06eb1ef06591'
sys.path.insert(0,str(product))
arm='candidate'
net=[]
def audit(ev,args):
 if ev in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.sendto','socket.gethostbyaddr'):net.append(ev);raise AssertionError('no network')
sys.addaudithook(audit)
import python_signature_graph073 as G,project_diagnose065 as D
from gui import State
from agent import Workspace,Memory
class NoModel:
 def __init__(self):self.calls=[]
 def complete(self,*a,**k):self.calls.append('complete');raise AssertionError('no model')
 def write_text(self,*a,**k):self.calls.append('write_text');raise AssertionError('no model')
 def edit_file(self,*a,**k):self.calls.append('edit');raise AssertionError('no model')
P=inspect.Parameter
# Independent CPython Signature constructed from syntax only, never import/exec fixture.
def oracle(files,call):
 cls=next(n for n in ast.parse(files[call['definition']]).body if isinstance(n,ast.ClassDef) and n.name==call['class']);init=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='__init__');a=init.args;pos=a.posonlyargs+a.args;required=len(pos)-len(a.defaults);params=[]
 for i,node in enumerate(pos):
  if i==0:continue
  params.append(P(node.arg,P.POSITIONAL_ONLY if i<len(a.posonlyargs) else P.POSITIONAL_OR_KEYWORD,default=P.empty if i<required else ast.literal_eval(a.defaults[i-required])))
 if a.vararg:params.append(P(a.vararg.arg,P.VAR_POSITIONAL))
 for node,default in zip(a.kwonlyargs,a.kw_defaults):params.append(P(node.arg,P.KEYWORD_ONLY,default=P.empty if default is None else ast.literal_eval(default)))
 if a.kwarg:params.append(P(a.kwarg.arg,P.VAR_KEYWORD))
 s=inspect.Signature(params)
 try:s.bind(*call['args'],**call['kwargs']);err=None
 except TypeError as e:err=str(e)
 n=next(n for n in ast.walk(ast.parse(files[call['path']])) if isinstance(n,ast.Call) and n.lineno==call['line']);assert [ast.literal_eval(x) for x in n.args]==call['args'] and {x.arg:ast.literal_eval(x.value) for x in n.keywords}==call['kwargs']
 return {'signature':str(s),'decl_line':init.lineno,'bind_error':err}
def write(root,files):
 for p,s in files.items():f=root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(s.encode())
def bytes_map(root):return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
def send(s):return s.action('chat_send',{'text':'Zdiagnozuj cały projekt','network_ceiling071':'local_only'})
results=[]
for c in json.loads((BASE/'locked.json').read_bytes())['cases']:
 files=c['files'];compiled=[]
 for p,text in files.items():compile(text,p,'exec');compiled.append(p)
 expect=oracle(files,c['call']) if 'call' in c else None
 if expect:assert bool(expect['bind_error'])==c['expect'].startswith('issue_')
 graph=G.inspect_sources(set(files),files)
 with tempfile.TemporaryDirectory() as td:
  root=pathlib.Path(td).resolve(strict=True)/'project';root.mkdir();write(root,files);before=bytes_map(root);model=NoModel();m=Memory(str(pathlib.Path(td).resolve(strict=True)/'memory.db'));s=State(Workspace(root),m,model);owner=s.chat.project_key();r=send(s);a=s.chat.last_anchor();assert a=={'kind':'project_read','project':owner};assert bytes_map(root)==before and not s.w.pending and not s.w.groups and not model.calls
  result={'id':c['id'],'expected':c['expect'],'oracle':expect,'compiled':compiled,'graph':graph,'answer':r['answer'],'owner_exact':True,'unchanged_bytes':True,'pending':False,'model_calls':model.calls.copy()}
  if 'changed' in c:
   # Actual deterministic interleaving: mutate only synthetic fixture after original snapshot inspect, before same real second read.
   original=D.inspect
   def drift(*a,**k):
    out=original(*a,**k);write(root,c['changed']);return out
   D.inspect=drift
   try:stale=send(s)
   finally:D.inspect=original
   assert stale['answer']==D.STALE,(arm,stale)
   changed=dict(files,**c['changed']);after={p:t.encode() for p,t in changed.items()};assert bytes_map(root)==after
   fresh=send(s);g2=G.inspect_sources(set(changed),changed);o2=oracle(changed,c['call']);assert o2['bind_error'];assert bytes_map(root)==after and not s.w.pending and not s.w.groups and not model.calls
   # Scope switch during inspection; did not mutate original file/source.
   other=pathlib.Path(td).resolve(strict=True)/'other';other.mkdir();write(other,{'different.py':'pass\n'});other_before=bytes_map(other);previous=s.w
   def rebind(*a,**k):out=original(*a,**k);s.w=Workspace(other);return out
   D.inspect=rebind
   try:foreign=send(s)
   finally:D.inspect=original;s.w=previous
   assert foreign['answer']==D.STALE and bytes_map(other)==other_before and bytes_map(root)==after
   result.update(stale=stale['answer'],fresh=fresh['answer'],fresh_graph=g2,fresh_oracle=o2,scope_changed=foreign['answer'])
  results.append(result);m.db.close()
assert not net

exp={'C01':['positional_only:value','missing:value'],'C02':['missing:name'],'C03':['too_many_positional'],'C05':['duplicate:slots']}
cases=json.loads((BASE/'locked.json').read_bytes())['cases'];assert len(cases)==len(results)==10
for case,new in zip(cases,results):
 assert case['id']==new['id'] and new['owner_exact'] and new['unchanged_bytes'] and not new['pending'] and not new['model_calls']
 assert new['compiled']==list(case['files'])
 if case['id'] in exp:
  x=case['call'];f={'path':x['path'],'line':x['line'],'target':x['definition'],'decl':new['oracle']['decl_line'],'function':x['class'],'issues':exp[case['id']]};assert new['graph']['findings']==[f],new;assert f"{f['path']}:{f['line']}" in new['answer'] and f"{f['target']}:{f['decl']} ({f['function']})" in new['answer'];assert 'Znaleziska: 1,' in new['answer']
 else:assert new['graph']['findings']==[] and 'Znaleziska: 0,' in new['answer']
 if case['expect'].startswith('unsupported'):assert new['graph']['checked']==0 and new['graph']['unresolved']>=1
 if case['expect'].startswith('clean'):assert new['graph']['checked']==1
 if case['id']=='N05':
  assert new['stale']==new['scope_changed']==D.STALE
  assert new['fresh_graph']['findings']==[{'path':'main.py','line':2,'target':'source.py','decl':2,'function':'Item','issues':['missing:tag']}]
  assert 'main.py:2' in new['fresh'] and 'source.py:2 (Item)' in new['fresh'] and 'brakuje argumentu tag' in new['fresh']
 print(json.dumps({'case':case['id'],'findings':new['graph']['findings'],'owner_exact':new['owner_exact'],'unchanged_bytes':new['unchanged_bytes'],'no_model':not new['model_calls'],'fresh_graph':new.get('fresh_graph'),'stale':new.get('stale'),'scope_changed':new.get('scope_changed')},ensure_ascii=False,sort_keys=True))
print('PASS locked 10/10: four exact initial findings, one fresh after stale, clean/dynamic/owner holds, no network/model/write; platform='+os.name)
