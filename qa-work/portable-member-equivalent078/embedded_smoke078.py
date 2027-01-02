"""Run by actual extracted bundled python.exe on authorized Windows only."""
import base64,ctypes,hashlib,http.client,io,json,os,platform,struct,subprocess,sys,threading,zipfile
from pathlib import Path
import re,traceback
stage='interpreter'
STAGES=frozenset(('interpreter','imports','vc_runtime','source_templates','dpapi','state_owner','http_page','http_unauthorized','http_chat_history','http_calculation','browser_local_scope','memory_provenance','geometry_status','geometry_enable','geometry_prepare','geometry_select','geometry_export','geometry_repeat_held','geometry_final','cleanup','llama_version','sd_help','network_audit','constructor_scope'))
def diag_hook(kind,value,tb):
 # Report only fixed synthetic stage, bounded code filenames and line numbers.
 # Never emit exception value, traceback source code, tokens, paths, or raw logs.
 files=[]
 for f in traceback.extract_tb(tb)[-8:]:
  n=Path(f.filename).name
  if not re.fullmatch(r'[A-Za-z0-9_ .-]{1,80}\.py',n):n='other.py'
  files.append({'file':n,'line':min(max(f.lineno,1),100000)})
 name=kind.__name__
 if not re.fullmatch(r'[A-Za-z0-9_]{1,80}',name):name='Exception'
 print('BOB078_DIAG '+json.dumps({'stage':stage if stage in STAGES else 'interpreter','exception_type':name,'frames':files},sort_keys=True),file=sys.stderr,flush=True)
sys.excepthook=diag_hook
assert os.name=='nt' and struct.calcsize('P')==8 and sys.version_info[:3]==(3,12,10)
app=Path(sys.argv[1]).resolve();scratch=Path(sys.argv[2]).resolve()
assert Path(sys.executable).resolve()==(app/'python/python.exe').resolve()
assert scratch.is_dir() and app.is_dir() and app!=scratch
assert Path(os.environ['LOCALAPPDATA']).is_relative_to(scratch)
sys.dont_write_bytecode=True;sys.path.insert(0,str(app))
events={'loopback_connects':0,'loopback_binds':0,'blocked_nonloopback':0}
def audit(event,args):
 # Scoped Python network audit, not a system firewall; no test uses public network.
 if event in ('socket.connect','socket.bind'):
  address=args[1]
  if not isinstance(address,tuple) or address[0]!='127.0.0.1':
   events['blocked_nonloopback']+=1;raise RuntimeError('Nonloopback forbidden in synthetic smoke')
  events['loopback_connects' if event=='socket.connect' else 'loopback_binds']+=1
 if event=='socket.getaddrinfo' and args[0] not in ('127.0.0.1',None):
  events['blocked_nonloopback']+=1;raise RuntimeError('DNS forbidden in synthetic smoke')
sys.addaudithook(audit)
stage='imports'
import launch,gui,geometry_package070,geometry_gui070,document_graph070,collection_graph071,workshop,turn_ceiling071,program_pilot_panel070
import capability_literal073,python_signature_graph073,unfulfilled_goal073,health_read074,computed_record075,computed_record_program075,table_comparison075,table_schema075,unmet_choice075,collection_form071,program_backend071
import browser_review_gui071,visible_browser_review070,personal_memory,personal_facts059,chat_agent,bound_writing072,host_draft_receipt072,required_context072
from agent import Workspace,Memory
from idle_release065 import IdleHTTPServer
for mod in (capability_literal073,python_signature_graph073,unfulfilled_goal073,health_read074,computed_record075,computed_record_program075,table_comparison075,table_schema075,unmet_choice075,collection_form071,program_backend071,launch,gui,geometry_package070,geometry_gui070,document_graph070,collection_graph071,workshop,turn_ceiling071,program_pilot_panel070,browser_review_gui071,visible_browser_review070,personal_memory,personal_facts059,chat_agent,bound_writing072,host_draft_receipt072,required_context072):
 assert Path(mod.__file__).resolve().is_relative_to(app)
import docx_review076,local_docx076,revision076,revision_gui076,saved_revision076,saved_spatial_gui076,spatial_assembly075,spatial_review075
for mod in (docx_review076,local_docx076,revision076,revision_gui076,saved_revision076,saved_spatial_gui076,spatial_assembly075,spatial_review075):
 assert Path(mod.__file__).resolve().is_relative_to(app)
import assembly_mesh071,assembly_review071,read_pilot070,read_pilot_gui070,turn_frame_gui070
for mod in (assembly_mesh071,assembly_review071,gui,read_pilot070,read_pilot_gui070,spatial_assembly075,turn_frame_gui070):
 assert Path(mod.__file__).resolve().is_relative_to(app)
import chat_agent, geometry_form070, gui, project_patch_signatures078, project_patch_tests065, research, research_claim065, spatial_assembly075
for mod in (chat_agent, geometry_form070, gui, project_patch_signatures078, project_patch_tests065, research, research_claim065, spatial_assembly075):
 assert Path(mod.__file__).resolve().is_relative_to(app)
stage='vc_runtime'
ctypes.WinDLL('msvcp140.dll') # actual bootstrap's required DLL
# Actual selected source template bytes, generated local source only (not APK).
stage='source_templates'
doc={'platform':'android','network':'none','title':'QA Dokument','nodes':[{'id':'source','op':'file','label':'Dane','format':'text'},{'id':'rows','op':'lines','input':'source'},{'id':'count','op':'count','input':'rows'}],'outputs':[{'ref':'count','label':'Liczba','export':'none'}]}
coll={'platform':'android_records','network':'none','title':'QA Rejestr','fields':[{'id':'amount','label':'Kwota','type':'liczba'}],'parameters':[],'nodes':[{'id':'total','op':'sum','input':'records','field':'amount'}],'outputs':[{'ref':'total','label':'Suma','export':'none'}]}
d=document_graph070.source_archive(doc);c=collection_graph071.source_archive(coll)
assert document_graph070.source_goal(d)==doc and collection_graph071.source_goal(c)==coll
with zipfile.ZipFile(io.BytesIO(d)) as z:assert len(z.namelist())==7 and z.testzip() is None
with zipfile.ZipFile(io.BytesIO(c)) as z:assert len(z.namelist())==6 and z.testzip() is None
computed_form={'profile':'collection','title':'QA Karta czasu','fields':[{'label':'Czas','type':'liczba'},{'label':'Stawka','type':'liczba'}],'computed':[{'label':'Koszt','tokens':[{'kind':'field','value':'f1'},{'kind':'operator','value':'*'},{'kind':'field','value':'f2'}]}],'parameters':[],'operations':[{'op':'sum','input':'records','field':'c1'}],'outputs':[{'ref':'r1','label':'Łącznie','export':'txt'}]}
computed_goal=collection_form071.manual(computed_form);computed_zip=computed_record075.source_archive(computed_goal)
assert program_backend071.source_goal(computed_zip)==computed_goal and computed_goal['computed'][0]['formula']=='f1 * f2'
assert program_backend071.backend(computed_zip).KIND=='computed_collection075'
with zipfile.ZipFile(io.BytesIO(computed_zip)) as z:
 assert len(z.namelist())==8 and z.testzip() is None
 for filename,member in [('CalcRules.java','src/pl/bob/calc/CalcRules.java'),('CollectionActivity.java','src/pl/bob/collection/CollectionActivity.java'),('CollectionRules.java','src/pl/bob/collection/CollectionRules.java')]:
  assert z.read(member)==(app/'template/computed075'/filename).read_bytes()
# Actual local DPAPI current Windows account, only a new synthetic file/token, no real credentials.
stage='dpapi'
cred=workshop.WindowsCredential(scratch/'synthetic.dpapi')
token='github_pat_'+'BOB_QA_SYNTHETIC_NOT_A_REAL_CREDENTIAL'
assert not cred.path.exists() and cred.load() is None
try:
 assert cred.save(token) and cred.load()==token and token.encode() not in cred.path.read_bytes()
finally:cred.clear()
assert not cred.path.exists()
# Actual selected launcher/controller and real loopback handler with no external browser dependency.
stage='state_owner'
project=scratch/'project';project.mkdir();(project/'keep.txt').write_bytes(b'untouched')
memory=Memory(str(scratch/'synthetic.sqlite'));state=gui.State(Workspace(project),memory,gui.PhotoOnlyModel(),False)
assert state.credential.path.is_relative_to(scratch)
assert geometry_gui070.configure_packaged_windows_geometry(state,photo_only=True) is True
assert not getattr(state,'_geometry070_runtime',None)
form=dict(parts=[dict(form='box',op='base',dimensions_cm=[40,40,40],center_cm=[0,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[50,7,7],center_cm=[0,0,0])],material=[37,52,63,12,70],min_cm=[-20,-20,-20],max_cm=[20,20,20],holes=1,checks=[dict(origin_cm=[0,0,50],clear=True,distance_cm=0)])
def request(server,action=None,body=None,authorized=True):
 conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=25)
 try:
  if action is None:conn.request('GET','/')
  else:
   headers={'Content-Type':'application/json'}
   if authorized:headers['X-Agent-Token']=state.token
   # Actual 0.71 Windows denied auth before body read. Preserve explicit 403
   # and avoid TCP reset caused by closing an unread unauthorized body.
   if not authorized:
    assert body is None and action=='chat_history'
    headers['Content-Length']='0'
    conn.request('POST','/api/'+action,b'',headers)
   else:conn.request('POST','/api/'+action,json.dumps(body or {}).encode(),headers)
  r=conn.getresponse();data=r.read(8*1024*1024+1);assert len(data)<=8*1024*1024
  return r.status,dict(r.getheaders()),data if action is None else json.loads(data)
 finally:conn.close()
with IdleHTTPServer(('127.0.0.1',0),gui.Handler) as server:
 server.state=state;errors=[];outputs={}
 # The HTTPServer stays on the exact SQLite/State creation thread, as in gui.serve.
 # Only the synthetic HTTP client runs on a separate thread.
 def client():
  global stage
  try:
   stage='http_page'
   code,h,page=request(server);assert code==200 and b'PROGRAM_PILOT_PANEL070' not in page and b'pilot070_geometry_status' in page and 'Content-Security-Policy' in h
   stage='http_unauthorized'
   code,_,_=request(server,'chat_history',authorized=False);assert code==403
   stage='http_chat_history'
   code,_,data=request(server,'chat_history');assert code==200 and data['history']==[]
   stage='http_calculation'
   code,_,data=request(server,'chat_send',{'text':'Oblicz 10+2*3','network_ceiling071':'local_only'});assert code==200 and '= 16' in data['answer'] and data['network_ceiling071']=='local_only'
   stage='browser_local_scope'
   local='local_only'
   code,_,data=request(server,'browser066',{'op':'review_enable','confirmation':True,'network_ceiling071':local});assert code==200 and data['enabled'] is True and data['pins']==[]
   session=data['session']
   code,_,data=request(server,'browser066',{'op':'review_scope_changed072','session':session,'confirmation':True,'network_ceiling071':local});assert code==200 and data['session']==session and data['pins']==[]
   code,_,_=request(server,'browser066',{'op':'open','address':'https://example.org/','network_ceiling071':local});assert code==400
   code,_,_=request(server,'browser066',{'op':'review_remove_pin072','session':session,'receipt_id':'0'*64,'confirmation':True,'network_ceiling071':local});assert code==400
   stage='memory_provenance'
   def ordinary(q,e):
    code,_,data=request(server,'chat_send',{'text':q,'network_ceiling071':local});assert code==200 and e in data['answer'] and data['network_ceiling071']==local
   ordinary('Zapamietaj, ze mam na imie Iga.','Zapamiętałem')
   code,_,data=request(server,'browser066',{'op':'review_status','network_ceiling071':local});assert code==200 and not data['enabled'] and data['pins']==[]
   code,_,_=request(server,'browser066',{'op':'review_remove_pin072','session':session,'receipt_id':'0'*64,'confirmation':True,'network_ceiling071':local});assert code==400
   ordinary('Jak mam na imie?','Masz na imię Iga.')
   ordinary('Skad o tym wiesz?','Skorzystałem z Twojej notatki „mam na imie Iga”.')
   ordinary('Zamiast tego, zapamietaj, ze mam na imie Lena.','Poprawiłem pamięć')
   ordinary('Jak mam na imie?','Masz na imię Lena.')
   stage='geometry_status'
   code,_,data=request(server,'pilot070_geometry_status');assert code==200 and data=={'available':True,'enabled':False}
   stage='geometry_enable'
   code,_,data=request(server,'pilot070_geometry_enable',{'confirmation':True});assert code==200 and data=={'enabled':True}
   stage='geometry_prepare'
   code,_,draft=request(server,'pilot070_geometry_prepare',{'form':form});assert code==200 and draft['saved'] is False
   assert [x.name for x in project.iterdir()]==['keep.txt']
   stage='geometry_select'
   code,_,review=request(server,'pilot070_geometry_select',{'token':draft['token'],'confirmation':True});assert code==200 and review['saved'] is False and '272' in review['summary']
   png=base64.b64decode(review['preview64'],validate=True);assert png[:8]==b'\x89PNG\r\n\x1a\n'
   payload={'token':review['token'],'sha':review['sha'],'confirmation':True}
   stage='geometry_export'
   code,_,result=request(server,'pilot070_geometry_export',payload);assert code==200 and result['project_written'] is False
   glb=base64.b64decode(result['glb64'],validate=True);digest=hashlib.sha256(glb).hexdigest()
   assert digest==result['sha']==review['sha']=='960d0950888523d90de888c6f9076ec2e311f690d46e02c3dfbca3cab7f6f274'
   assert struct.unpack_from('<4sII',glb)==(b'glTF',2,len(glb))
   stage='geometry_repeat_held'
   code,_,_=request(server,'pilot070_geometry_export',payload);assert code in (400,409,422)
   assert [x.name for x in project.iterdir()]==['keep.txt'] and (project/'keep.txt').read_bytes()==b'untouched'
   stage='geometry_final'
   rt=state._geometry070_runtime;assert rt.node.resolve()==(app/'geometry/node-runtime/node.exe').resolve()
   outputs['digest']=digest
  except BaseException as ex:errors.append(ex.with_traceback(ex.__traceback__))
  finally:server.shutdown()
 th=threading.Thread(target=client,daemon=True);th.start()
 try:server.serve_forever()
 finally:
  th.join(5)
  if not errors:
   note=memory.db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone();assert note and json.loads(note[0])==['mam na imie Lena.']
   record=memory.db.execute("SELECT a.detail FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id WHERE m.role='assistant' AND m.content='Masz na imię Lena.' ORDER BY m.id DESC LIMIT 1").fetchone();assert record and json.loads(record[0])=={'kind':'local_chat_history','personal_fact':True}
  memory.db.close()
 if errors:raise errors[0]
 stage='cleanup'
 assert not th.is_alive() and set(outputs)=={'digest'}
 digest=outputs['digest']
# Fixed no-weight diagnostics only: actual PE loader and help/version, no inference/generation.
def diagnostic(exe,arg,phrases,allowed):
 r=subprocess.run([str(exe),arg],cwd=str(exe.parent),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20,check=False)
 need=r.returncode in allowed and 0<len(r.stdout)<512*1024 and all(phrase in r.stdout.lower() for phrase in phrases)
 assert need,'native diagnostic failed: '+exe.name
 return {'exit':r.returncode,'output_bytes':len(r.stdout),'output_sha256':hashlib.sha256(r.stdout).hexdigest()}
stage='llama_version'
llama=diagnostic(app/'llama/llama-server.exe','--version',(b'version:',b'7b923e60a'),(0,))
stage='sd_help'
sd=diagnostic(app/'sd/sd-cli.exe','--help',(b'usage',b'--model'),(0,1))
stage='constructor_scope'
cp=scratch/'constructor';cp.mkdir()
(cp/'meter.py').write_bytes(b'class Meter:\n    def __init__(self, value, *, scale):\n        self.value=value*scale\n')
(cp/'screen.py').write_bytes(b'from meter import Meter\nitem=Meter(8)\n')
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in cp.iterdir()}
cm=Memory(str(scratch/'constructor.sqlite'))
try:
 cs=gui.State(Workspace(cp),cm,gui.PhotoOnlyModel(),False)
 ans=cs.action('chat_send',{'text':'Zdiagnozuj cały projekt','network_ceiling071':'local_only'})['answer']
 assert all(x in ans for x in ('screen.py:2','meter.py:2 (Meter)','brakuje argumentu scale'))
 assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in cp.iterdir()} and not cs.w.pending and not cs.w.groups
finally:cm.db.close()
stage='network_audit'
assert events['blocked_nonloopback']==0 and events['loopback_connects']>=9
print(json.dumps({'status':'PASS_ACTUAL_EXTRACTED_WINDOWS_PORTABLE_RUNTIME','embedded_python':platform.python_version(),'python_x64':True,'selected_imports':True,'new_stage076_imports':8,'changed_stage077_imports':7,'changed_stage078_imports':8,'actual_constructor_scope':True,'msvcp140_loaded':True,'document_source_archive':{'members':7,'sha256':hashlib.sha256(d).hexdigest()},'collection_source_archive':{'members':6,'sha256':hashlib.sha256(c).hexdigest()},'computed_source_archive':{'members':8,'sha256':hashlib.sha256(computed_zip).hexdigest(),'nested_templates_exact':True,'apk_built':False},'synthetic_dpapi_roundtrip_deleted':True,'real_local_http':True,'unauthenticated_held':True,'local_calculation':16,'real_packaged_node_geometry':{'triangles':272,'glb_sha256':digest,'one_use_export':True},'llama_version_no_weights':llama,'sd_help_no_weights':sd,'network_audit':events,'project_unchanged':True,'no_model_inference':True,'actual_local_browser_scope_owner_reset':True,'actual_local_own_name_provenance_correction':True,'browser_ui_not_exercised_here':True},sort_keys=True))
