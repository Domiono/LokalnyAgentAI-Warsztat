"""Actual Stage20 cross-frame/local geometry ownership, localhost only."""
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
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b"untouched");(project/'Tabela.csv').write_bytes(b'Nazwa,Cena\nA,1\nB,2\n')
ready=queue.Queue();end=queue.Queue()
def server_worker():
 m=Memory(str(root/'memory.sqlite'));s=gui.State(Workspace(project),m,gui.PhotoOnlyModel(),network=False)
 node=Path(shutil.which('node')).resolve();g.install_runtime(s,node,file_sha(node),P/'reference/geometry/geometry.mjs');s._geometry070_fixture_idle=lambda:True
 key=os.urandom(32);s._pilot070_host_key_provider=lambda *a:key;s._program070_host_key_provider=lambda *a:key;s._public070_host_key_provider=lambda *a:key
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
 import hashlib,base64
 def send(text):return call('chat_send',{'text':text})
 def choose(f,draft,code=200):return call('turn070_choose',{'token':f['frame']['token'],'draft':draft,'choice':'cancel','confirmation':True},code)
 call('pilot070_read_enable',{'confirmation':True});call('turn070_enable',{'confirmation':True});geo('enable',{'confirmation':True});program('enable',{'confirmation':True})
 form={'title':'Dystans dostaw','inputs':[{'label':'Zmiany','min':'1','max':'30','integer':True},{'label':'Trasa','min':'0','max':'500','integer':False}],'operations':[{'label':'Dystans','left':'p1','right':'p2','operator':'*','yes':'','no':''}],'outputs':['r1']}
 def draft():return program('manual',{'objective':'Oblicz dystans według liczby zmian i trasy.','form':form})
 f=dict(parts=[dict(form='cylinder',op='base',dimensions_cm=[12,20,20],center_cm=[0,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,3,3],center_cm=[-8,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,5,5],center_cm=[8,0,0])],material=[37,52,63,12,70],min_cm=[-20,-20,-6],max_cm=[20,20,6],holes=2,checks=[dict(origin_cm=[12,0,40],clear=True,distance_cm=0)])
 send('Ułóż historyjkę o moście.')
 q='Rozwiń to proszę.'
 d=geo('prepare',{'form':f});r=geo('select',{'token':d['token'],'confirmation':True})
 frame=send(q);assert frame['frame_draft']==q
 # Merely ambiguous followup and explicit frame cancellation do not touch current geometry.
 choose(frame,q)
 e=geo('export',{'token':r['token'],'sha':r['sha'],'confirmation':True});assert hashlib.sha256(base64.b64decode(e['glb64'])).hexdigest()==r['sha']
 # Same-history public review and current geometry both survive mere ambiguity.
 public('enable',{'confirmation':True});pub=public('prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira','phrase':'Masa Lira','measure_before':'','measure_unit':'','measure_after':''})
 d=geo('prepare',{'form':f});r=geo('select',{'token':d['token'],'confirmation':True})
 frame=send(q);choose(frame,q);public('discard',{'token':pub['token'],'confirmation':True})
 e=geo('export',{'token':r['token'],'sha':r['sha'],'confirmation':True});assert hashlib.sha256(base64.b64decode(e['glb64'])).hexdigest()==r['sha']
 # Same-history geometry after an ordinary completed assistant read still mounts
 # unbound clarification, never pretends that prior assistant row is geometry.
 read=send('Sprawdź strukturę CSV w pliku Tabela.csv');assert 'rekordy danych 2' in read['answer']
 d=geo('prepare',{'form':f});r=geo('select',{'token':d['token'],'confirmation':True})
 frame=send(q);assert frame['frame']['binding']=='unbound';choose(frame,q)
 e=geo('export',{'token':r['token'],'sha':r['sha'],'confirmation':True});assert hashlib.sha256(base64.b64decode(e['glb64'])).hexdigest()==r['sha']
 send('Ułóż historyjkę o moście.')
 # A new valid geometry draft binds owner fingerprint without appending history.
 frame=send(q);d=geo('prepare',{'form':f});choose(frame,q,400)
 r=geo('select',{'token':d['token'],'confirmation':True})
 frame=send(q);geo('prepare',{'form':{'invalid':1}},400);choose(frame,q)
 # Accepted program changes turn; stale frame and stale geometry may not revoke new program.
 frame=send(q);p=draft();choose(frame,q,400)
 geo('export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
 rr=program('select',{'token':p['token'],'graph_sha':p['graph_sha'],'confirmation':True});assert rr['source_sha']
 # Geometry accepted after program preview preserves unrelated program token.
 d=geo('prepare',{'form':f});hold=send(q);assert 'frame_notice' in hold and 'frame' not in hold
 # Exact current pending program not revoked by ambiguity or geometry.
 program('discard',{'token':rr['token'],'confirmation':True})
 # Program discard changed history, so old geometry becomes stale; new geometry survives stale program click.
 d2=geo('prepare',{'form':f});program('discard',{'token':rr['token'],'confirmation':True},400)
 out=geo('select',{'token':d2['token'],'confirmation':True});assert out['sha']==r['sha']
 call('chat_clear',{});send('Ułóż historyjkę o moście.')
 geo('export',{'token':out['token'],'sha':out['sha'],'confirmation':True},400)
 assert (project/'keep.txt').read_bytes()==b"untouched" and (project/'Tabela.csv').read_bytes()==b'Nazwa,Cena\nA,1\nB,2\n' and len(list(project.iterdir()))==2
 print('PASS published stage20 / geometry stage21 actual HTTP: ambiguous frame and explicit cancel preserve geometry; old frame cannot consume accepted newer geometry or program; invalid geometry preserves frame; same-row public and pending program reviews survive ambiguous clarification; unbound completed read stays unbound; stale geometry does not revoke program; stale program does not revoke newer geometry; exact GLB and source untouched')
finally:
 srv.shutdown();thread.join(10);tmp.cleanup()
