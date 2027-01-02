"""Actual LocalModel.complete + deterministic synthetic transport. No LLM."""
import argparse,contextlib,copy,hashlib,http.client,json,os,pathlib,queue,sqlite3,subprocess,sys,threading,urllib.parse
D=pathlib.Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--child',action='store_true');P.add_argument('--project',type=pathlib.Path);P.add_argument('--db',type=pathlib.Path);P.add_argument('--child-proof',type=pathlib.Path);P.add_argument('--browser',type=pathlib.Path);P.add_argument('--http-only',action='store_true');a=P.parse_args();assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
C=json.loads((D/'locked-positive.json').read_text(encoding='utf-8'));N=json.loads((D/'locked-native-controls.json').read_text(encoding='utf-8'));sha=lambda b:hashlib.sha256(b).hexdigest();j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def message(c,mutation=None):
 p=copy.deepcopy(c['payload']);args=p if c['style']=='direct' or mutation else {'text':j(p)};m={'role':'assistant'};o={'name':'final','arguments':args}
 if mutation=='missing_direct_role':m.pop('role')
 if mutation=='wrong_role':m['role']='user'
 if mutation=='mixed':args['text']=j(p)
 if mutation=='network':p['graph']['network']='public'
 if mutation=='literal':p['graph']['nodes'][2]['literal']='wymyślony'
 if mutation=='transport_tool_calls':m['tool_calls']=[{'type':'function','function':{'name':'synthetic_unsupported','arguments':'{}'}}]
 if c['id']=='C03' and mutation is None:m.pop('role')
 m['content']=j(o);return m
S=[(c,None,c['id']) for c in C]+[(C[-1],None,'owner')]+[(next(c for c in C if c['id']==n['base']),n['mutation'],n['id']) for n in N]
sys.path.insert(0,str(pathlib.Path(os.environ['BOB_ADVISORY_EXACT']).resolve()/'bob-python'))
if a.child:
 denied=[]
 def audit(e,args):
  if e in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.sendto','socket.getnameinfo'):
   h=args[1] if e in ('socket.connect','socket.bind','socket.sendto') else args[0]
   if isinstance(h,tuple):h=h[0]
   if h in ('127.0.0.1','::1','localhost'):return
  elif e not in ('subprocess.Popen','os.system','os.exec','os.spawn','os.posix_spawn'):return
  denied.append(e);raise AssertionError('unapproved effect')
 sys.addaudithook(audit)
 import gui,program_advisory071 as advisory
 from agent import Workspace,Memory,LocalModel
 assert 'LOCAL_AGENT_API_KEY' not in os.environ
 class FixtureAdapter(LocalModel):
  def __init__(self):super().__init__(18083,'synthetic-only');self.calls=[];self.owner=None;self.s=None
  def is_ready(self):return True
  def _owned_json(self,url,payload=None,headers=None,timeout=90):
   assert url==self.url and headers is None and type(payload)is dict and set(payload)=={'model','messages','temperature','max_tokens','response_format'} and payload['model']=='synthetic-only'
   assert payload['response_format']=={'type':'json_object','schema':{'type':'object','properties':{'name':{'type':'string','enum':['final']},'arguments':{'type':'object','additionalProperties':True}},'required':['name','arguments'],'additionalProperties':False}}
   c,mut,id=S[len(self.calls)];assert len(payload['messages'])==2 and payload['messages'][1]=={'role':'user','content':c['objective']} and payload['messages'][0]['role']=='system' and payload['messages'][0]['content'].startswith(advisory.prompt(c['profile'],c['operations'])+'\n')
   if mut:
    owner=self.s.chat._program_pilot070.pending
    if self.owner is None:self.owner=owner
    assert owner is self.owner and owner[3] is None
   self.calls.append(id);return {'choices':[{'message':message(c,mut),'finish_reason':'stop'}]}
 model=FixtureAdapter();gui.public_status=lambda:False;s=gui.State(Workspace(a.project),Memory(str(a.db)),model,False);model.s=s
 if a.http_only:s._program070_host_key_provider=lambda *x:bytes(range(32))
 else:assert os.name=='nt' and pathlib.Path(os.environ['LOCALAPPDATA']).resolve().is_relative_to(a.project.parent.resolve())
 try:gui.serve(s,True)
 finally:
  owner=getattr(s.chat,'_program_pilot070',None);p=owner.pending if owner else None;data={'fixture_transport_calls':model.calls,'real_inference':0,'external_exec_attempts':len(denied),'same_prior_owner':p is model.owner and p is not None and p[3] is None,'prior_graph_sha':p[0]['graph_sha'] if p else None,'native_dpapi':not a.http_only};a.child_proof.write_text(j(data),encoding='utf-8')
 assert not denied and model.calls==[i for c,m,i in S] and data['same_prior_owner'];sys.exit(0)
import program_backend071 as backend
R=pathlib.Path(os.environ['BOB_ADVISORY_SCRATCH']).resolve();O=pathlib.Path(os.environ['BOB_ADVISORY_PROOF']).resolve()/'native-runtime';assert R.is_dir() and O.is_dir()
if not a.http_only:assert os.name=='nt' and a.browser and sha(a.browser.read_bytes())=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
phase='startup';errors=[];external=[];p=None;browser=context=page=None;url=None
root=R/'profile';root.mkdir();project=root/'project';project.mkdir();(project/'Keep.txt').write_bytes(b'unchanged synthetic');db=root/'memory.sqlite';home=root/'home';home.mkdir();auditfile=O/'child.txt';env={k:v for k,v in os.environ.items() if k!='LOCAL_AGENT_API_KEY'};env.update(HOME=str(home),USERPROFILE=str(home),LOCALAPPDATA=str(home),APPDATA=str(home),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
def diagnostic(cls,exc,tb):print('HOLD advisory-envelope phase='+phase+' exception='+(cls.__name__ if cls.__name__ in ('AssertionError','TimeoutError','TargetClosedError','Empty','OSError','ValueError','KeyError','RuntimeError') else 'UNKNOWN'),file=sys.stderr)
sys.excepthook=diagnostic
def api(name,body,raw=False):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=40)
 try:c.request('POST','/api/'+name,j(body).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();b=r.read();return r.status,b if raw else json.loads(b)
 finally:c.close()
def actual(name,body):
 st,r=api('pilot070_program_'+name,body);assert st==200;return r
def snapshot():
 with contextlib.closing(sqlite3.connect(db)) as c:return c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
def inv():return {f.name:f.read_bytes() for f in project.iterdir()}
def clicked(name,locator):
 with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/pilot070_program_'+name,timeout=30000) as ev:locator.click()
 assert ev.value.status==200;data=ev.value.json();expect(page.locator('#pg-prepare')).to_be_enabled();return data,ev.value.request.post_data_json
rows=[];held=[]
try:
 cmd=[sys.executable,'-u',str(D/'windows079.py'),'--child','--project',str(project),'--db',str(db),'--child-proof',str(auditfile)]+(['--http-only'] if a.http_only else [])
 p=subprocess.Popen(cmd,cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8');q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start();line=q.get(timeout=40).strip();prefix='Otwórz ten prywatny lokalny adres: ';assert line.startswith(prefix);url=line[len(prefix):];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 if not a.http_only:
  from playwright.sync_api import sync_playwright,expect
  pw=sync_playwright().start();expect.set_options(timeout=30000);browser=pw.chromium.launch(headless=True,executable_path=str(a.browser),args=['--disable-background-networking','--disable-sync','--no-first-run']);context=browser.new_context(viewport={'width':480,'height':920},service_workers='block',accept_downloads=True)
  def route(r):
   x=urllib.parse.urlsplit(r.request.url)
   if x.scheme in ('http','https') and (x.hostname!='127.0.0.1' or x.port!=u.port):external.append(True);r.abort()
   else:r.continue_()
  context.route('**/*',route);page=context.new_page();page.on('pageerror',lambda _:errors.append(True));page.on('dialog',lambda x:(errors.append(True),x.dismiss()))
  with page.expect_response(lambda r:urllib.parse.urlsplit(r.url).path=='/api/chat_history') as ev:page.goto(url,wait_until='domcontentloaded')
  assert ev.value.status==200;page.locator('#pg070 > summary').click();expect(page.locator('#pg-status')).to_have_text('Test lokalny wyłączony.');expect(page.locator('#pg-enable')).to_be_enabled();page.locator('#pg-enable').click();expect(page.locator('#pg-status')).to_have_text('Test lokalny włączony.');expect(page.locator('#pg-prepare')).to_be_enabled()
 else:actual('enable',{'confirmation':True})
 def prepare(c):
  body={'objective':c['objective'],'profile':c['profile'],'operations':c['operations']}
  if page is None:return actual('prepare',body)
  page.locator('#pg-goal').fill(c['objective']);page.locator('#pg-doc-toggle' if c['profile']=='documents' else '#pg-collection-toggle').click();checks=page.locator('#pg-capability-list input[type=checkbox]');assert checks.count()>=len(c['operations'])
  for x in checks.all():x.set_checked(x.get_attribute('value') in c['operations'])
  r,actual_body=clicked('prepare',page.locator('#pg-prepare'));assert actual_body['objective']==body['objective'] and actual_body['profile']==body['profile'] and sorted(actual_body['operations'])==sorted(body['operations']);return r
 for c,mut,id in S:
  phase=id;before=snapshot();saved=actual('status',{})['saved'];r=prepare(c);assert inv()=={'Keep.txt':b'unchanged synthetic'} and actual('status',{})['saved']==saved
  if mut:
   assert r['status']=='clarify' and snapshot()==before
   if page is not None:expect(page.locator('#pg-status')).to_contain_text('Brakuje sprawdzonego planu');expect(page.locator('#pg-select')).to_be_hidden();expect(page.locator('#pg-keep')).to_be_hidden()
   held.append({'id':id,'held':True,'history_unchanged':True,'saved_unchanged':True});continue
  assert r['status']=='advisory_only' and c['objective'] in r['preview'] and 'nie dowodzą poprawności zamiaru' in r['preview'];assert snapshot()[-1][1:]==('user',c['objective'])
  if page is not None:expect(page.locator('#pg-status')).to_contain_text('Nie utworzono źródeł');expect(page.locator('#pg-preview')).to_contain_text(c['payload']['graph']['title']);expect(page.locator('#pg-select')).to_be_visible();expect(page.locator('#pg-keep')).to_be_hidden()
  if id=='owner':owner_sha=r['graph_sha'];owner_history=snapshot();continue
  body={'token':r['token'],'graph_sha':r['graph_sha'],'confirmation':True};assert api('pilot070_program_select',{**body,'confirmation':False})[0]==400
  if page is None:q=actual('select',body)
  else:q,data=clicked('select',page.locator('#pg-select'));assert data==body;expect(page.locator('#pg-status')).to_contain_text('Niczego jeszcze nie zapisano');expect(page.locator('#pg-keep')).to_be_visible()
  assert q['status']=='awaiting_approval' and q['executed'] is False and actual('status',{})['saved']==saved
  body={'token':q['token'],'source_sha':q['source_sha'],'confirmation':True};assert api('pilot070_program_keep',{**body,'confirmation':False})[0]==400
  if page is None:k=actual('keep',body)
  else:k,data=clicked('keep',page.locator('#pg-keep'));assert data==body;expect(page.locator('#pg-status')).to_have_text('Źródła zachowane.')
  assert k['status']=='source_ready' and k['executed'] is False and k['project_written'] is False;mid=k['id'];assert set(actual('status',{})['saved'])==set(saved)|{mid};assert snapshot()[-1][1]=='assistant'
  if page is None:code,raw=api('pilot070_program_download',{'id':mid},True);assert code==200
  else:
   with page.expect_download() as dw:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
   raw=pathlib.Path(dw.value.path()).read_bytes();assert dw.value.suggested_filename=='Bob-program-source.zip';dw.value.delete()
  assert raw==backend.source_archive(c['payload']['graph']) and backend.source_goal(raw)==c['payload']['graph'] and sha(raw)==q['source_sha'];assert inv()=={'Keep.txt':b'unchanged synthetic'};rows.append({'id':id,'style':c['style'],'exact_source_sha256':sha(raw),'bytes':len(raw),'explicit_select_keep':True,'no_source_before_confirmation':True,'project_unchanged':True});(O/'partial.txt').write_text(j({'rows':rows,'held':held}),encoding='utf-8')
 assert len(rows)==6 and len(held)==6 and snapshot()==owner_history and not external and not errors
 if context:context.close();context=None;page=None
 assert api('close',{})[0]==200;p.wait(timeout=20);assert p.returncode==0;child=json.loads(auditfile.read_text(encoding='utf-8'));assert child['same_prior_owner'] and child['prior_graph_sha']==owner_sha and child['real_inference']==child['external_exec_attempts']==0 and len(child['fixture_transport_calls'])==13
 p.stdout.close();p.stderr.close();p=None
 if not a.http_only:
  vault=home/'LocalAgentAI/private-agent070/program-pilot.sqlite';assert vault.is_file()
  with contextlib.closing(sqlite3.connect(vault)) as keydb:
   assert keydb.execute('SELECT phase, typeof(envelope), length(envelope) FROM key_state').fetchone()[0:2]==('enabled','blob')
   assert 1<=keydb.execute('SELECT length(envelope) FROM key_state').fetchone()[0]<=8192
 if browser:browser.close();browser=None;pw.stop()
 (O/'summary.txt').write_text(j({'actual_windows_edge':not a.http_only,'native_dpapi':child['native_dpapi'],'rows':rows,'held':held,'same_prior_owner':True,'model_fixture_calls':13,'real_inference':0,'external_exec_attempts':0,'external_page_requests':len(external),'page_errors':len(errors),'owned_child_reaped':True}),encoding='utf-8');print('PASS advisory envelope six exact ZIPs after explicit UI select and keep; six controls held; prior owner intact; no inference' if not a.http_only else 'PASS exact authenticated HTTP synthetic adapter, six source ZIPs and six controls, no inference')
finally:
 if context:context.close()
 if browser:browser.close();pw.stop()
 if p:
  if p.poll() is None:p.terminate();p.wait(timeout=15)
  p.stdout.close();p.stderr.close()
