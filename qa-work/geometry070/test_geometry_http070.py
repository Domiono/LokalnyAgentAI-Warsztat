"""Actual localhost API on isolated stage15 desktop State, no Windows/browser UI claim."""
import os,tempfile,threading,queue,json,urllib.request,urllib.error,shutil,hashlib,base64
from pathlib import Path
from http.server import HTTPServer
P=Path(__file__).parent
tmp=tempfile.TemporaryDirectory();root=Path(tmp.name);os.environ['HOME']=str(root)
import gui
from agent import Workspace,Memory
import geometry_gui070 as g
from geometry_desktop_review070 import file_sha
class NoModel:
 def complete(self,*a):raise AssertionError("no text model permitted")
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b"untouched")
ready=queue.Queue();end=queue.Queue()
def server_worker():
 m=Memory(str(root/'memory.sqlite'));s=gui.State(Workspace(project),m,NoModel())
 # Only trusted local host test seam, not accessible via HTTP fields.
 node=Path(shutil.which('node')).resolve();g.install_runtime(s,node,file_sha(node),P/'reference/geometry/geometry.mjs');s._geometry070_fixture_idle=lambda:True
 srv=HTTPServer(('127.0.0.1',0),gui.Handler);srv.state=s;ready.put((srv,s.token))
 try:srv.serve_forever()
 finally:
  end.put(s.chat.db.execute("SELECT COUNT(*) FROM chat_messages").fetchone()[0]);srv.server_close();m.db.close()
thread=threading.Thread(target=server_worker,daemon=True);thread.start()
srv,token=ready.get(timeout=10);url=f"http://127.0.0.1:{srv.server_port}"
def post(name,data,auth=True,code=200):
 req=urllib.request.Request(url+"/api/"+name,data=json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token if auth else "incorrect","Origin":url})
 try:
  with urllib.request.urlopen(req,timeout=35) as r:assert r.status==code;return json.load(r)
 except urllib.error.HTTPError as e:assert e.code==code,(e.code,e.read());return {}
def call(name,data,code=200):return post("pilot070_geometry_"+name,data,code=code)
try:
 with urllib.request.urlopen(url,timeout=10) as r:page=r.read().decode();assert 'Warsztat 3D lokalnie (test)' in page and 'geometry070-save' in page
 import re,subprocess
 assert 'PROGRAM_PILOT_PANEL070' not in page and 'PROGRAM_PILOT_JS070' not in page
 scripts=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S);assert scripts
 for i,text in enumerate(scripts):
  script=root/f"actual-page-{i}.js";script.write_text(text,encoding="utf-8");subprocess.run([shutil.which("node"),"--check",str(script)],check=True,capture_output=True)
 assert call('status',{})=={'available':True,'enabled':False}
 post('pilot070_geometry_enable',{'confirmation':True},auth=False,code=403)
 call('enable',{'confirmation':True,'node':'remote'},400)
 f=dict(parts=[dict(form='cylinder',op='base',dimensions_cm=[12,20,20],center_cm=[0,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,3,3],center_cm=[-8,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,5,5],center_cm=[8,0,0])],material=[37,52,63,12,70],min_cm=[-20,-20,-6],max_cm=[20,20,6],holes=2,checks=[dict(origin_cm=[12,0,40],clear=True,distance_cm=0)])
 call('prepare',{'form':f},400)
 call('enable',{'confirmation':True});d=call('prepare',{'form':f});assert d['saved'] is False
 call('select',{'token':d['token'],'confirmation':False},400)
 old=call('prepare',{'form':f});d=call('prepare',{'form':f})
 call('prepare',{'form':{'bad':1}},400)
 call('discard',{'confirmation':True},400)
 call('discard',{'token':old['token'],'confirmation':True},400)
 call('select',{'token':old['token'],'confirmation':True},400)
 r=call('select',{'token':d['token'],'confirmation':True});assert r['saved'] is False and base64.b64decode(r['preview64']).startswith(b'\x89PNG\r\n\x1a\n')
 e=call('export',{'token':r['token'],'sha':r['sha'],'confirmation':True});raw=base64.b64decode(e['glb64'],validate=True);assert hashlib.sha256(raw).hexdigest()==r['sha']==e['sha'] and raw[:4]==b'glTF' and not e['project_written']
 call('export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
 d2=call('prepare',{'form':f});r2=call('select',{'token':d2['token'],'confirmation':True})
 call('export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
 call('discard',{'token':r['token'],'confirmation':True},400)
 e2=call('export',{'token':r2['token'],'sha':r2['sha'],'confirmation':True});assert base64.b64decode(e2['glb64'])==raw
 call('disable',{'confirmation':True});assert not call('status',{})['enabled']
 assert (project/'keep.txt').read_bytes()==b"untouched" and len(list(project.iterdir()))==1
 print('Actual isolated localhost HTTP overlay '+hashlib.sha256(Path(gui.__file__).read_bytes()).hexdigest()+': rendered complete program/public/geometry page scripts valid, default OFF/auth rejected/unknown runtime field held, reviewed local genuine PNG+GLB exact',e['sha'],'foreign draft/review/discard + malformed offer preserve newest, duplicate export held, source project unchanged')
finally:
 srv.shutdown();thread.join(10);assert end.get(timeout=10)==0;tmp.cleanup()
