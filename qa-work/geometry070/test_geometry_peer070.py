"""Actual stage19 localhost program/public ownership is unchanged by invalid geometry."""
import os,tempfile,threading,queue,json,urllib.request,urllib.error,shutil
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
 node=Path(shutil.which('node')).resolve();g.install_runtime(s,node,file_sha(node),P/'reference/geometry/geometry.mjs');s._geometry070_fixture_idle=lambda:True
 key=os.urandom(32);s._program070_host_key_provider=lambda *a:key;s._public070_host_key_provider=lambda *a:key
 srv=HTTPServer(('127.0.0.1',0),gui.Handler);srv.state=s;ready.put((srv,s.token))
 try:srv.serve_forever()
 finally:srv.server_close();m.db.close()
thread=threading.Thread(target=server_worker,daemon=True);thread.start()
srv,token=ready.get(timeout=10);url=f"http://127.0.0.1:{srv.server_port}"
def call(name,data,code=200):
 req=urllib.request.Request(url+"/api/"+name,data=json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token,"Origin":url})
 try:
  with urllib.request.urlopen(req,timeout=35) as r:assert r.status==code;return json.load(r)
 except urllib.error.HTTPError as e:assert e.code==code,(e.code,e.read());return {}
def geo(name,data,code=200):return call("pilot070_geometry_"+name,data,code)
def program(name,data,code=200):return call("pilot070_program_"+name,data,code)
def public(name,data,code=200):return call("pilot070_public_"+name,data,code)
try:
 assert not program("status",{})['enabled'];assert not public("status",{})['enabled'];geo('enable',{'confirmation':True});public('enable',{'confirmation':True})
 pub=public('prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira bez akumulatora','phrase':'Obudowa Lira jest aluminiowa.','measure_before':'Masa Lira bez akumulatora wynosi','measure_unit':'kg','measure_after':'w obudowie.'})
 geo('prepare',{'form':{'invalid':1}},400)
 assert public('discard',{'token':pub['token'],'confirmation':True})['status']=='review_discarded'
 program('enable',{'confirmation':True})
 form={'title':'Dystans dostaw','inputs':[{'label':'Zmiany','min':'1','max':'30','integer':True},{'label':'Trasa','min':'0','max':'500','integer':False}],'operations':[{'label':'Dystans','left':'p1','right':'p2','operator':'*','yes':'','no':''}],'outputs':['r1']}
 def draft():return program('manual',{'objective':'Oblicz dystans według liczby zmian i trasy.','form':form})
 d=draft();geo('prepare',{'form':{'invalid':1}},400)
 r=program('select',{'token':d['token'],'graph_sha':d['graph_sha'],'confirmation':True});assert r['source_sha']
 program('discard',{'token':r['token'],'confirmation':True})
 f=dict(parts=[dict(form='cylinder',op='base',dimensions_cm=[12,20,20],center_cm=[0,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,3,3],center_cm=[-8,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,5,5],center_cm=[8,0,0])],material=[37,52,63,12,70],min_cm=[-20,-20,-6],max_cm=[20,20,6],holes=2,checks=[dict(origin_cm=[12,0,40],clear=True,distance_cm=0)])
 t=geo('prepare',{'form':f});r=geo('select',{'token':t['token'],'confirmation':True});d=draft()
 geo('export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
 r2=program('select',{'token':d['token'],'graph_sha':d['graph_sha'],'confirmation':True});assert r2['source_sha']
 assert (project/'keep.txt').read_bytes()==b"untouched" and len(list(project.iterdir()))==1
 print('PASS stage19 actual HTTP public preview and program plan survive invalid geometry; accepted newer program supersedes stale geometry export without revoking program; no source writes')
finally:
 srv.shutdown();thread.join(10);tmp.cleanup()
