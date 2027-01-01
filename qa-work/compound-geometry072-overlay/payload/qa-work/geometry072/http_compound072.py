"""Actual localhost API and full page JS syntax, no browser UI claim."""
import os,tempfile,threading,queue,json,urllib.request,urllib.error,shutil,hashlib,base64,re,subprocess
from pathlib import Path
from http.server import HTTPServer
from browser_compound072 import SOURCE,RIGHT,REPLACEMENT,METAL,contact
D=Path(__file__).resolve().parents[1]
def main(engine):
 tmp=tempfile.TemporaryDirectory();root=Path(tmp.name);os.environ['HOME']=str(root)
 import gui
 from agent import Workspace,Memory
 import geometry_gui070 as g
 from geometry_desktop_review070 import file_sha
 class NoModel:
  def complete(self,*a):raise AssertionError('no text model permitted')
 project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'preserved')
 ready=queue.Queue();end=queue.Queue()
 def server_worker():
  m=Memory(str(root/'memory.sqlite'));s=gui.State(Workspace(project),m,NoModel())
  node=Path(shutil.which('node')).resolve();g.install_runtime(s,node,file_sha(node),Path(engine).resolve());s._geometry070_fixture_idle=lambda:True
  srv=HTTPServer(('127.0.0.1',0),gui.Handler);srv.state=s;ready.put((srv,s.token))
  try:srv.serve_forever()
  finally:end.put(s.chat.db.execute("SELECT COUNT(*) FROM chat_messages").fetchone()[0]);srv.server_close();m.db.close()
 thread=threading.Thread(target=server_worker,daemon=True);thread.start()
 srv,token=ready.get(timeout=10);url=f'http://127.0.0.1:{srv.server_port}'
 def post(name,data,auth=True,code=200):
  req=urllib.request.Request(url+'/api/'+name,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':token if auth else 'incorrect','Origin':url})
  try:
   with urllib.request.urlopen(req,timeout=35) as r:assert r.status==code;return json.load(r)
  except urllib.error.HTTPError as e:assert e.code==code,(e.code,e.read());return {}
 def c(n,d,code=200):return post('pilot070_geometry_'+n,d,code=code)
 def q(n,d,code=200):return post('pilot072_geometry_compound_'+n,d,code=code)
 req={'materials':{'left':METAL},'replace_parts':{'central':REPLACEMENT},'add_parts':[RIGHT],'add_contacts':[contact('deck','right',[[18,-3,4],[22,-3,4],[20,3,4]])]}
 try:
  with urllib.request.urlopen(url,timeout=10) as r:page=r.read().decode()
  assert 'Zmień kilka materiałów / dodaj lub zastąp części' in page
  for i,js in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',page,re.S)):
   f=root/f'page{i}.js';f.write_text(js);subprocess.run([shutil.which('node'),'--check',str(f)],check=True)
  assert c('status',{})=={'available':True,'enabled':False}
  q('prepare',{'token':'f'*64,'request':req,'confirmation':True},400)
  post('pilot070_geometry_enable',{'confirmation':True},auth=False,code=403);c('enable',{'confirmation':True})
  def source():
   draft=c('prepare',{'form':SOURCE});return c('select',{'token':draft['token'],'confirmation':True})
  def exported(x):
   r=c('export',{'token':x['token'],'sha':x['sha'],'confirmation':True});raw=base64.b64decode(r['glb64'],validate=True);assert hashlib.sha256(raw).hexdigest()==x['sha'] and r['project_written'] is False;return raw
  original=source();old_bytes=exported(original);original=source();assert hashlib.sha256(old_bytes).hexdigest()==original['sha']
  assert original['assembly'] and len(original['assembly_parts'])==3 and original['saved'] is False
  opener=q('open',{'token':original['token'],'confirmation':True});assert opener['sha']==original['sha'] and opener['token']!=original['token'];q('open',{'token':original['token'],'confirmation':True},400);original.update(opener)
  def prepare(r=req,code=200):return q('prepare',{'token':original['token'],'request':r,'confirmation':True},code)
  def select(t,code=200):return q('select',{'token':t,'confirmation':True},code)
  bad=dict(req,add_contacts=[contact('deck','right',[[0,0,4],[1,0,4],[0,1,4]])]);b=prepare(bad);select(b['token'],400)
  bad=dict(req,replace_parts={'unknown':REPLACEMENT});prepare(bad,400)
  old=prepare();d=prepare();select(old['token'],400);q('discard',{'token':old['token'],'confirmation':True},400)
  c('export',{'token':original['token'],'sha':original['sha'],'confirmation':True},400)
  candidate=select(d['token']);assert candidate['saved'] is False and base64.b64decode(candidate['preview64']).startswith(b'\x89PNG\r\n\x1a\n')
  c('export',{'token':candidate['token'],'sha':candidate['sha'],'confirmation':True},400)
  q('keep',{'token':candidate['token'],'confirmation':False},400);q('keep',{'token':'f'*64,'confirmation':True},400)
  q('discard',{'token':candidate['token'],'confirmation':True});assert exported(original)==old_bytes
  original=source();original.update(q('open',{'token':original['token'],'confirmation':True}));d=prepare();new=select(d['token']);assert new['sha']==candidate['sha']
  kept=q('keep',{'token':new['token'],'confirmation':True});assert kept['sha']==new['sha'] and [x['name'] for x in kept['assembly_parts']]==['deck','central','left','right']
  c('export',{'token':original['token'],'sha':original['sha'],'confirmation':True},400)
  result=c('export',{'token':kept['token'],'sha':kept['sha'],'confirmation':True});raw=base64.b64decode(result['glb64'],validate=True);assert hashlib.sha256(raw).hexdigest()==kept['sha'] and not result['project_written']
  c('export',{'token':kept['token'],'sha':kept['sha'],'confirmation':True},400)
  from glb_fit062 import parse
  from world_pbr068 import vecs,refs
  jvm=(D/'java-edited.glb').read_bytes();x,xb=parse(raw);y,yb=parse(jvm);assert x['nodes']==y['nodes'] and x['materials']==y['materials'],(x['nodes'],y['nodes'],x['materials'],y['materials'])
  for a,b in zip(x['meshes'],y['meshes']):
   r=a['primitives'][0];s=b['primitives'][0];v=vecs(x,xb[8:],r['attributes']['POSITION'],3);w=vecs(y,yb[8:],s['attributes']['POSITION'],3);assert v==w and refs(x,xb[8:],r,len(v))==refs(y,yb[8:],s,len(w))
  (D/'desktop-edited.glb').write_bytes(raw)
  assert list(project.iterdir())==[project/'keep.txt'] and (project/'keep.txt').read_bytes()==b'preserved'
  c('disable',{'confirmation':True});assert not c('status',{})['enabled']
  print('PASS actual localhost HTTP full JS syntax, default OFF/auth, actual append/replace/material and missed-contact rollback, stale candidate protection, explicit keep and exact exported GLB matches JVM geometry/indices/materials/pivots',kept['sha'],len(raw),'original export after candidate discard byte-identical; project untouched; browser binary absent, no desktop UI claim')
 finally:srv.shutdown();thread.join(10);assert end.get(timeout=10)==0;tmp.cleanup()
if __name__=='__main__':import sys;main(sys.argv[1])
