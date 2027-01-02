"""Final integrated Windows typed host/HTTP QA only, no browser UI or model claim.
Official Node ZIP and exact provisioned Manifold package supplied by common owned runner.
No network other than authenticated 127.0.0.1 HTTP; no fetch/install/alternate runtime.
"""
import argparse,base64,copy,hashlib,http.client,json,os,pathlib,queue,secrets,shutil,socketserver,stat,sys,threading,time
from http.server import HTTPServer
P=pathlib.Path(__file__).resolve().parent
PINS={'gui.py':'d0ed9fbb21b5dafc5037f4007c6cdb7123808a6cd93f976046dbbfd0d20493c0','geometry_gui070.py':'d7a78ea91bff0f7dee868ae067340658f06d2007201afacb11b56f4e9d09dab7','spatial_assembly075.py':'c744b7e7c01817dd709c8d01f6bc753faea8da5977f984d14575c54c537dab51','spatial_review075.py':'a9d5f3b85842f9ba83c0b4e72719b8bad92862c80221ec94a4175d06782c5e7f','assembly_mesh071.py':'55c060adcfeef6be4e8a68499538f49d813e43cf0141e38dd18b6dc51cac28c4','assembly_review071.py':'4fb2356c55dcb4bf900aa5ed02fc91afcba7b7601a2eee7b8cf8945dfe0e5795','geometry_desktop_review070.py':'df7c1e092a87548d82519180ce5491ca7b22b733cec9d51d66eb420cd2edb69a','geometry_package070.py':'5df762703d6b8f0dffcdf4fb6b8155faf5da8ece8d8c5c1ff3c180806995106b','node_windows_pin070.py':'4112463f8bafda39fdb6c2041818300dd2bb751dd368f70d641bf6654d695691'}
FIXTURE_PINS={'locked-native-fixture.json':'c7f01de413956e7fac465917f658e24237ebbc2dcc9572014fa1455483aef15f','audit_glb.py':'cd0f3ace5ea361da07494ef43d03d4533bb934f0ef27048e6ae0457a708d699b','host-reference-expected.json':'5f050ca2db45b8634c6dbda392940ae34ca4c42178ea6bc7b30b70a2b7b291d9'}
sha=lambda b:hashlib.sha256(b).hexdigest()
def regular(path,directory=False):
 p=pathlib.Path(path);s=p.lstat();assert p.is_absolute() and p.resolve()==p and not p.is_symlink() and not getattr(s,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400) and (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode));return p

def verify_pins(source,q):
 source=regular(source,True);q=regular(q,True)
 for n,h in PINS.items():assert sha(regular(source/'bob-python'/n).read_bytes())==h,n
 for n,h in FIXTURE_PINS.items():assert sha(regular(q/n).read_bytes())==h,n
 return source,q

def run_fixture(source,q,root,installer,*,platform_label):
 """Private test harness. Actual Windows entry below exclusively supplies pinned Windows runtime."""
 source,q=verify_pins(source,q);root=pathlib.Path(root);assert root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink();regular(root.parent,True);root.mkdir(mode=0o700);regular(root,True);owner=root/'owner.json';identity={'token':secrets.token_hex(16),'ino':root.stat().st_ino,'dev':root.stat().st_dev};owner.write_text(json.dumps(identity));home=root/'home';home.mkdir();project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'synthetic original unchanged');keep=sha((project/'keep.txt').read_bytes())
 # This dedicated test process owns its synthetic profile; no browser is launched.
 env_names=('HOME','USERPROFILE','LOCALAPPDATA','APPDATA','TEMP','TMP');old_env={k:os.environ.get(k) for k in env_names}
 for k in env_names:os.environ[k]=str(home)
 thread=None;report=None;socket_connects=[];network_denials=[]
 def local_only(event,args):
  if event=='socket.connect':
   address=args[1]
   if type(address)!=tuple or len(address)!=2 or address[0]!='127.0.0.1':network_denials.append(1);raise PermissionError('synthetic QA loopback only')
   socket_connects.append(1)
  elif event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyname_ex','socket.gethostbyaddr'):
   if args[0]!='127.0.0.1':network_denials.append(1);raise PermissionError('synthetic QA no external name lookup')
 # One dedicated process; no other user operations or external DNS. The pinned
 # Node/Manifold child is independently verified and this Python guard does not
 # claim to observe child OS packets.
 sys.addaudithook(local_only)
 class LoopbackServer(HTTPServer):
  def server_bind(self):
   socketserver.TCPServer.server_bind(self)
   self.server_name='127.0.0.1';self.server_port=self.server_address[1]
 try:
  sys.path.insert(0,str(source/'bob-python'));sys.path.insert(0,str(q))
  import gui,geometry_gui070 as g,geometry_desktop_review070 as runtime_module,geometry_package070 as pkg
  from agent import Workspace,Memory
  from audit_glb import audit
  for module in (gui,g,runtime_module,pkg):assert pathlib.Path(module.__file__).resolve().parent==source/'bob-python'
  fixture=json.loads((q/'locked-native-fixture.json').read_text());reference=json.loads((q/'host-reference-expected.json').read_text());workers=[];snapshots=[];reads=[];model_calls=[];ready=queue.Queue();end=queue.Queue();srv=None;thread=None
  class NoModel:
   text_available=False
   def complete(self,*a,**k):model_calls.append(1);raise AssertionError('no text model in geometry QA')
  class Observed(gui.State):
   # Observe actual real State output only after its unmodified public action.
   def action(self,name,data):
    result=super().action(name,data)
    if name=='pilot070_geometry_select' and result.get('assembly') is True:
     review=self._geometry070_review;raw=bytes(review.artifact);receipts={n:sha(r[1]) for n,r in review._assembly_current['receipts'].items()};assert sha(raw)==result['sha'];snapshots.append({'raw':raw,'receipts':receipts,'sha':result['sha']})
    return result
  def serve():
   memory=None;server=None
   try:
    memory=Memory(str(root/'memory.sqlite'));s=Observed(Workspace(project),memory,NoModel(),network=False);installer(s,root);rt=s._geometry070_runtime;assert rt.verify();original=rt.run
    def counted(outcome,cancelled):
     start=time.monotonic();raw=original(outcome,cancelled);workers.append({'geometry_sha':sha(json.dumps(outcome['geometry'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()),'receipt_sha':sha(raw),'elapsed_seconds':time.monotonic()-start});return raw
    rt.run=counted;s._geometry070_fixture_idle=lambda:True
    server=LoopbackServer(('127.0.0.1',0),gui.Handler);server.state=s;ready.put(('ok',server,s.token));server.serve_forever()
    rt.verify();end.put({'history':s.chat.db.execute('SELECT COUNT(*) FROM chat_messages').fetchone()[0],'runtime_reverified':True})
   except BaseException as e:
    if ready.empty():ready.put(('error',type(e).__name__))
    end.put({'error':type(e).__name__})
   finally:
    if server is not None:server.server_close()
    if memory is not None:memory.db.close()
  report=None
  try:
   thread=threading.Thread(target=serve,name='synthetic-qalateral077',daemon=True);thread.start();item=ready.get(timeout=30);assert item[0]=='ok',item;srv,token=item[1:];url=f'http://127.0.0.1:{srv.server_port}'
   def post(name,data,code=200,*,auth=True,origin=None):
    # Direct loopback, no proxy/profile/external URL or CONNECT.
    h={'Content-Type':'application/json','X-Agent-Token':token if auth else 'foreign-token','Origin':url if origin is None else origin};c=http.client.HTTPConnection('127.0.0.1',srv.server_port,timeout=40)
    # The production handler rejects these headers before reading any body. Test
    # precisely that header-first rejection with an empty request, never retry a reset.
    header_rejected=not auth or (origin is not None and origin!=url)
    if header_rejected:
     assert code==403;payload=b'';h['Content-Length']='0'
    else:payload=json.dumps(data).encode()
    try:c.request('POST','/api/'+name,body=payload,headers=h);r=c.getresponse();b=r.read(3*1024*1024+1);assert len(b)<=3*1024*1024 and r.status==code,(name,r.status,code);reads.append((name,r.status));return json.loads(b)
    finally:c.close()
   def call(name,data,code=200,**kw):return post('pilot070_geometry_'+name,data,code,**kw)
   assert call('status',{})=={'available':True,'enabled':False};call('enable',{'confirmation':True},403,auth=False);call('enable',{'confirmation':True},403,origin='http://127.0.0.1:1');call('enable',{'confirmation':True,'node':'remote'},400);assert not workers
   assert call('enable',{'confirmation':True})=={'enabled':True};context=call('spatial_context',{});scope=context['scope'];assert context['manual'] is True and context['goal']==fixture['goal'];bad=copy.deepcopy(fixture['spec']);bad['parts'][1]['center'][0]=fixture['initial_gap_cm'];call('spatial_prepare',{'scope':scope,'spec':bad,'confirmation':True},400);call('spatial_prepare',{'scope':'f'*64,'spec':fixture['spec'],'confirmation':True},400);call('spatial_prepare',{'scope':scope,'spec':fixture['spec'],'confirmation':False},400);assert not workers
   d=call('spatial_prepare',{'scope':scope,'spec':fixture['spec'],'confirmation':True});assert d['saved'] is False;assert 'Styk boczny (X)' in d['summary'] and 'Styk boczny (Y)' in d['summary'];assert not workers
   # Accepted reset explicitly retires the pending prior token even if empty history yields same scope.
   assert post('chat_clear',{})['cleared'] is True;call('select',{'token':d['token'],'confirmation':True},400);assert not workers
   context=call('spatial_context',{});d=call('spatial_prepare',{'scope':context['scope'],'spec':fixture['spec'],'confirmation':True});call('select',{'token':'0'*64,'confirmation':True},400);assert not workers
   a=call('select',{'token':d['token'],'confirmation':True});assert a['assembly'] is True and a['saved'] is False and len(a['assembly_parts'])==3 and base64.b64decode(a['preview64'],validate=True).startswith(b'\x89PNG');assert len(workers)==3 and len(snapshots)==1
   first=audit(snapshots[0]['raw'],fixture,False);z=fixture['revision'];rev={'token':a['token'],'name':z['name'],'material':z['material'],'pivot_cm':z['pivot'],'confirmation':True};call('revise',{**rev,'token':d['token']},400);r=call('revise',rev);assert r['saved'] is False and len(workers)==3;call('export',{'token':a['token'],'sha':a['sha'],'confirmation':True},400)
   b=call('select',{'token':r['token'],'confirmation':True});assert b['assembly'] and b['saved'] is False and b['sha']!=a['sha'] and len(workers)==4 and len(snapshots)==2
   second=audit(snapshots[1]['raw'],fixture,True);assert all(first['parts'][n]['mesh_sha_1um']==second['parts'][n]['mesh_sha_1um']==reference['parts'][n]['mesh_sha_1um'] for n in second['parts']);assert all(snapshots[0]['receipts'][n]==snapshots[1]['receipts'][n] for n in snapshots[0]['receipts'] if n!=z['name']);assert snapshots[0]['receipts'][z['name']]!=snapshots[1]['receipts'][z['name']]
   call('export',{'token':a['token'],'sha':a['sha'],'confirmation':True},400);saved=call('export',{'token':b['token'],'sha':b['sha'],'confirmation':True});actual=base64.b64decode(saved['glb64'],validate=True);assert actual==snapshots[1]['raw'] and saved['sha']==sha(actual) and saved['project_written'] is False;call('export',{'token':b['token'],'sha':b['sha'],'confirmation':True},400);assert call('disable',{'confirmation':True})=={'enabled':False};assert call('status',{})=={'available':True,'enabled':False}
   assert {x.name for x in project.iterdir()}=={'keep.txt'} and sha((project/'keep.txt').read_bytes())==keep and len(workers)==4 and not model_calls
   report={'status':'PASS_ACTUAL_WINDOWS_TYPED_LATERAL077' if platform_label=='Windows x64' else 'PASS_ACTUAL_LINUX_HOST_REFERENCE_LATERAL077','platform':platform_label,'worker_count':len(workers),'workers':workers,'http_calls':len(reads),'held_requests':sum(code in (400,403) for _,code in reads),'local_only':True,'external_endpoints_used':False,'model_calls':len(model_calls),'project_unchanged':True,'default_off_and_disable':True,'gap_and_foreign_scope_held_before_worker':True,'reset_and_stale_token_held':True,'one_use_export':True,'unchanged_receipts':[n for n in snapshots[0]['receipts'] if n!=z['name']],'first_glb':first,'revised_glb':second,'exact_host_world_mesh_parity':True,'visible_windows_side_contact_ui':False,'source_pins':PINS,'fixture_pins':FIXTURE_PINS}
  finally:
   if srv is not None:srv.shutdown()
   if thread is not None:thread.join(timeout=12);assert not thread.is_alive(),'HOLD own HTTP worker not reaped'
   if report is not None:
    terminal=end.get(timeout=3);assert terminal=={'history':0,'runtime_reverified':True};report['runtime_reverified']=True;report['own_http_reaped']=True
   if report is not None:
    assert len(socket_connects)==len(reads) and not network_denials
    report['python_actual_loopback_connects']=len(socket_connects);report['python_nonloopback_denials']=0
 finally:
  for k,v in old_env.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
  if thread is not None and thread.is_alive():raise RuntimeError('HOLD own HTTP worker not reaped; no scratch deletion')
  regular(root,True);regular(owner);assert json.loads(owner.read_text())==identity and root.stat().st_ino==identity['ino'] and root.stat().st_dev==identity['dev'];shutil.rmtree(root);assert not root.exists() and not root.is_symlink()
 if report is not None:report['owned_scratch_removed']=True
 return report

def main():
 p=argparse.ArgumentParser();p.add_argument('node_zip',type=pathlib.Path);p.add_argument('engine_script',type=pathlib.Path);p.add_argument('owned_scratch',type=pathlib.Path);p.add_argument('proof_json',type=pathlib.Path);a=p.parse_args();assert os.name=='nt' and sys.maxsize>2**32;source=P.parents[1];verify_pins(source,P)
 for f in (a.node_zip,a.engine_script):regular(f)
 assert a.proof_json.is_absolute() and not a.proof_json.exists() and not a.proof_json.is_symlink();regular(a.proof_json.parent,True)
 def install(s,root):
  import node_windows_pin070 as n,geometry_gui070 as g
  runtime=root/'node-runtime';n.provision_local(a.node_zip,runtime);g.install_verified_windows_runtime(s,runtime,a.engine_script);assert s._geometry070_runtime.node_sha==n.EXE_SHA
 report=run_fixture(source,P,a.owned_scratch,install,platform_label='Windows x64');assert report and report['owned_scratch_removed'];from node_windows_pin070 import ZIP_SHA,EXE_SHA,LICENSE_SHA,VERSION
 report['official_node']={'zip_sha256':ZIP_SHA,'exe_sha256':EXE_SHA,'full_distributed_license_sha256':LICENSE_SHA,'version':VERSION};a.proof_json.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print('PASS_WINDOWS_TYPED_LATERAL077 actual pinned Node, authenticated local State/HTTP, 3+1 workers, exact GLB and scope; no Windows side UI or model',flush=True)
if __name__=='__main__':main()
