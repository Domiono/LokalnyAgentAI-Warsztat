"""Actual disposable UI and HTTP over adb reverse; synthetic token arrays/responses, no inference."""
import os,time,re,json,threading,hashlib,xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from android_controls import adb,node,tap,wait_for,dump,last_turn,OUT
from android_input065 import send_exact
from android_perf_evidence066 import start,check_alive
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';PORT=39873
PART='Niepelny fragment QA bez wyniku.';LIMIT='Model nie ukończył odpowiedzi w dostępnym limicie.';PROFILE='bielik-15b-chat.gguf';RAW=b'GGUF-QA-SYNTHETIC-NOT-MODEL'
CASES=[('direct','Milo mi cie poznac.','Odpowiedz QA bez ponawiania.'),('retry','Porozmawiajmy o spokojnym wieczorze.','Odpowiedz QA po jednej ponownej probie.'),('room','Rozmawiamy o kolorach jesieni.',LIMIT),('limit','Z przyjemnoscia rozmawiam o chmurach.',LIMIT),('hidden','Na spacerze czulem sie spokojnie.',LIMIT),('writing','Napisz krotka bajke o lisie.','Model osiągnął limit odpowiedzi i nie ukończył tekstu.'),('cancel','Zastanawiam sie nad cisza w lesie.','Odpowiedź przerwana.')]
lock=threading.Lock();active=None;calls=[];errors=[];completed=[];blocked=threading.Event();release=threading.Event();receipts=[]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def respond(self,r):
  raw=json.dumps(r,ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  if self.path!='/health' or self.headers.get('Authorization')!='Bearer qa-output073':errors.append('GET rejected');self.send_error(403);return
  self.respond({'status':'ok'})
 def do_POST(self):
  try:
   assert self.headers.get('Authorization')=='Bearer qa-output073';n=int(self.headers['Content-Length']);assert 0<n<65536
   body=json.loads(self.rfile.read(n));path=self.path
   with lock:
    mode,question,answer=active;calls.append({'mode':mode,'path':path,'body':body})
    own=[x for x in calls if x['mode']==mode];cc=sum(x['path']=='/v1/chat/completions' for x in own)
   hold=False
   if path=='/apply-template':
    assert body['messages'][-1]=={'role':'user','content':question};out={'prompt':json.dumps(body['messages'],ensure_ascii=False,sort_keys=True)}
   elif path=='/tokenize':
    assert body['parse_special'] is True and body['add_special'] is True and json.loads(body['content'])[-1]=={'role':'user','content':question};out={'tokens':[1]*(2700 if mode=='room' else 1000)}
   else:
    assert path=='/v1/chat/completions' and body['messages'][-1]=={'role':'user','content':question} and cc<=2
    if cc==1:out={'choices':[{'finish_reason':'stop' if mode=='direct' else 'length','message':{'content':answer if mode=='direct' else PART}}]};hold=mode=='hidden'
    else:out={'choices':[{'finish_reason':'length' if mode=='limit' else 'stop','message':{'content':PART if mode=='limit' else answer if mode=='retry' else 'QA NEVER PUBLISH'}}]};hold=mode in ('retry','cancel')
   if hold:blocked.set();assert release.wait(50),'bounded fixture wait'
   self.respond(out)
   with lock:completed.append((mode,path))
  except Exception as e:
   errors.append(type(e).__name__+': '+str(e)[:160]);self.send_error(500)
def state():
 r=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'));h=r.find("string[@name='chat_history']");m=r.find("string[@name='selected_model']");assert m is not None
 return {'history':[] if h is None else json.loads(h.text),'selected':m.text}
def child(pid):
 rows=adb('shell','ps','-A','-o','PID,PPID,NAME').decode().splitlines();kids=[r.split()[0] for r in rows if len(r.split())>=3 and r.split()[1]==pid.decode()];assert len(kids)<=1;return kids[0] if kids else None
def wait_child(pid,want,timeout=20):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  check_alive(pid,'output-child');c=child(pid)
  if (c is not None)==want:return c
  time.sleep(.2)
 raise AssertionError('owned child state')
def trace():return adb('logcat','-d','-s','BobOutput073:I').decode('utf-8','replace')
def await_trace(marker,n,timeout=20):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  t=trace()
  if t.count(marker)>=n:return t
  time.sleep(.15)
 raise AssertionError('missing actual lifecycle '+marker)
def save(name,obj):(OUT/name).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True),encoding='utf-8')
def xml(name):(OUT/(name+'.xml')).write_text(dump(),encoding='utf-8')
def close_keyboard():
 root=ET.fromstring(dump())
 if any(n.get('content-desc')=='Projekt i model rozmowy' for n in root.iter('node')):adb('shell','input','keyevent','KEYCODE_BACK')
server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();pid=None
try:
 adb('reverse','tcp:'+str(PORT),'tcp:'+str(PORT));adb('shell','run-as',PKG,'mkdir','-p','files');adb('shell','run-as',PKG,'touch','files/qa-chat-output073');pid=start();assert state()=={'history':[],'selected':PROFILE}
 assert adb('exec-out','run-as',PKG,'cat','files/'+PROFILE)==RAW
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.Button' and n.get('text')=='Włącz rozmowę' and n.get('enabled')=='true' and n.get('clickable')=='true'),None)));node('Model działa lokalnie.');owner=wait_child(pid,True);await_trace('QA_SPAWN alive=true',1)
 before=[]
 for mode,question,answer in CASES:
  with lock:active=(mode,question,answer);blocked.clear();release.clear()
  send_exact(question);check_alive(pid,mode+'-submitted')
  if mode in ('retry','hidden','cancel'):
   assert blocked.wait(35),mode+' did not reach actual synthetic transport';assert child(pid)==owner
   if mode=='retry':
    close_keyboard();node('Jedna ponowna próba z większym miejscem na odpowiedź');xml('retry-progress')
   elif mode=='hidden':
    n=trace().count('QA_HIDDEN epoch=');v=trace().count('QA_VISIBLE epoch=');adb('shell','input','keyevent','KEYCODE_HOME');await_trace('QA_HIDDEN epoch=',n+1);adb('shell','am','start','-W','-f','0x20000000','-n',ACT);await_trace('QA_VISIBLE epoch=',v+1);check_alive(pid,'home-return');assert child(pid)==owner;xml('same-owner-return')
   elif mode=='cancel':
    tap(node('Przerwij odpowiedź'));wait_child(pid,False);xml('cancel-child-reaped')
   release.set()
  node(answer);last_turn(answer,submitted=question,exact=mode in ('direct','retry'))
  actual=state();rows=actual['history'];assert rows[:len(before)]==before and len(rows)==len(before)+2 and rows[-2]['content']==question and rows[-2]['role']=='user' and rows[-1]['role']=='assistant'
  assert all(PART not in r.get('content','') and 'QA NEVER PUBLISH' not in r.get('content','') for r in rows)
  assert (rows[-1].get('anchor',{}).get('kind')=='interrupted_generation')==(mode not in ('direct','retry'))
  assert actual['selected']==PROFILE and adb('exec-out','run-as',PKG,'cat','files/'+PROFILE)==RAW
  actual_child=child(pid);assert actual_child==(None if mode=='cancel' else owner);check_alive(pid,mode+'-finished')
  with lock:
   observed=[x for x in calls if x['mode']==mode];done=[x for x in completed if x[0]==mode]
  completions=[x['body'] for x in observed if x['path']=='/v1/chat/completions'];assert len(completions)==(2 if mode in ('retry','limit','cancel') else 1);assert len(done)==len(observed)
  assert completions[0]['max_tokens']==(900 if mode=='writing' else 320)
  if len(completions)==2:
   q=dict(completions[1]);assert q.pop('max_tokens')==640;p=dict(completions[0]);p.pop('max_tokens');assert q==p
   first_index=next(i for i,x in enumerate(observed) if x['path']=='/v1/chat/completions');assert [x['path'] for x in observed[first_index:]]==['/v1/chat/completions','/apply-template','/tokenize','/v1/chat/completions'];assert observed[first_index+1]['body']==completions[0];assert json.loads(observed[first_index+2]['body']['content'])==completions[0]['messages']
  if mode=='room':assert [x['path'] for x in observed][-3:]==['/v1/chat/completions','/apply-template','/tokenize']
  if mode=='hidden':assert observed[-1]['path']=='/v1/chat/completions'
  if mode=='retry':assert {'role':'user','content':CASES[0][1]} in completions[0]['messages'] and {'role':'assistant','content':CASES[0][2]} in completions[0]['messages']
  before=rows;receipts.append({'mode':mode,'history':rows,'selected':actual['selected'],'owner':actual_child,'app_pid':pid.decode(),'synthetic_bytes_sha256':hashlib.sha256(RAW).hexdigest()});save('receipts.json',receipts);xml(mode+'-result')
 assert not errors,errors;assert trace().count('QA_SPAWN alive=true')==1
 print('PASS actual Android ordinary response recovery: one same-context retry, no room/second length/foreground/writing/cancel holds, exact durable pairs and child reaped, synthetic transport only',flush=True)
finally:
 release.set();server.shutdown();server.server_close();thread.join(5)
 save('calls.json',calls);save('transport-errors.json',errors);(OUT/'lifecycle.log').write_text(trace(),encoding='utf-8')
 if pid is not None:
  try:save('last-state.json',state())
  except Exception:pass
 adb('reverse','--remove','tcp:'+str(PORT))
