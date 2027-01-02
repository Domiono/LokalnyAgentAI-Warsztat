"""Disposable actual API35 UI, same fixed localhost synthetic provider and exact persisted owner checks."""
import json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture074 as F
import verify075 as V
import hashlib
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/context-handoff075-trace.txt').resolve();log=Path('result/context-handoff075-server.log').resolve()
def observed():return [json.loads(x) for x in trace.read_text(encoding='utf-8').splitlines()]
def journal(initial=False):
 if initial:
  def check(*args):return subprocess.run(['adb','shell','run-as',pkg,*args],capture_output=True,timeout=40)
  private=check('test','-d','.');assert private.returncode==0 and not private.stdout and not private.stderr
  missing=[]
  for name in ('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak'):
   exists=check('test','-e',name);assert exists.returncode in (0,1) and not exists.stdout and not exists.stderr
   missing.append(exists.returncode==1)
  if all(missing):return []
 raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml');root=ET.fromstring(raw);assert root.tag=='map'
 v=root.find("string[@name='chat_history']");return json.loads(v.text) if v is not None else []
def reveal(text):
 for i in range(20):
  r=ET.fromstring(dump());hits=[n for n in r.iter('node') if text in n.get('text','')]
  if hits:return hits[-1]
  scroll=next((n for n in r.iter('node') if n.get('class')=='android.widget.ScrollView'),None)
  if scroll is None:time.sleep(.4);continue
  a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');time.sleep(.5)
 capture('context-handoff075-unrevealed');raise AssertionError('missing actual visible answer '+text)
def start():adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI');node('Ta wiadomość: standardowo')
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18714','tcp:18714');start();assert observed()==[] and journal(initial=True)==[]
  assert '.gguf' not in adb('shell','run-as',pkg,'ls','-1','files').decode()
  expected=[];proof=[];last=[];roots={x["id"]:x["text"] for x in F.C["turns"]};project_key="none";archives={}
  for row in F.C['turns']:
   if row.get('restart_before'):
    old=journal();adb('shell','am','force-stop',pkg);start();assert journal()==old==last and observed()==expected
   text=row['text'];mark=row['marker'];before=len(last)
   node('Ta wiadomość: standardowo');
   if row.get('local'):tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
   send_exact(text);reveal(mark);last_turn(mark,submitted=text)
   if row.get('local'):node('Ta wiadomość: standardowo');node('Ostatnia wysłana: lokalnie.')
   now=journal();assert len(now)==before+2 and now[:before]==last and now[-2]['role']=='user' and now[-2]['content']==text and now[-1]['role']=='assistant' and mark in now[-1]['content'],(row['id'],now[-2:]);last=now
   anchor=now[-1].get('anchor');get=row.get('get')
   if get:
    expected.append(F.expected(get))
    if get=='page':assert anchor['kind']=='web' and anchor['url']==F.C['url'] and F.C['quote'] in now[-1]['content'];reveal(F.C['quote'])
    else:assert anchor['kind']=='search' and anchor['query']==F.C[get] and anchor['links'][0]['url']==F.C['url'] and F.C[get] in now[-1]['content'];reveal(F.C[get])
   elif row.get('exact'):
    assert anchor and anchor['kind']=='calc065' and [anchor['exact_n067'],anchor['exact_d067']]==row['exact'] and anchor['mode']==row['mode'] and anchor['unit']==row.get('unit',''),(row['id'],anchor)
   elif row.get('receipt'):
    goal=V.receipt(anchor,row,roots,project_key)
    if row['receipt']['depth']>0:assert goal in now[-1]['content']
   elif row.get('artifact'):
    assert anchor and anchor['kind']=='local_blender' and now[-1].get('image')
    archive=now[-1]['archive'];assert re.fullmatch(r'[a-f0-9]{64}\.zip',archive)
    raw=adb('exec-out','run-as',pkg,'cat','files/chat-previews/'+archive)
    archives[archive]=V.artifact(raw,row)
   elif row.get('hold'):assert anchor is None
   if not row.get('artifact'):assert not now[-1].get('archive') and not now[-1].get('image')
   for archive,checked in archives.items():
    raw=adb('exec-out','run-as',pkg,'cat','files/chat-previews/'+archive)
    assert hashlib.sha256(raw).hexdigest()==checked['zip_sha']
   assert observed()==expected,(row['id'],observed(),expected)
   proof.append({'id':row['id'],'user':text,'answer':now[-1]['content'],'anchor':anchor,'history_count':len(now),'restart':bool(row.get('restart_before')),'trace_count':len(expected)})
   if get or row.get('hold') or row.get('exact'):capture('context-handoff075-'+row['id'])
  assert len(expected)==2 and len(last)==26 and len(archives)==1
  adb('shell','am','force-stop',pkg);start();assert journal()==last and observed()==expected
  assert '.gguf' not in adb('shell','run-as',pkg,'ls','-1','files').decode()
  Path('result/context-handoff075-evidence.txt').write_text(json.dumps({'turns':proof,'exact_trace':expected,'old_history_preserved':True,'archives':archives,'final_restart':True},ensure_ascii=False,indent=2),encoding='utf-8')
  print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI unfulfilled geometry ownership, 13 turns, 2 exact synthetic GET, 1 verified GLB, 2 process restarts, prior history unchanged.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18714');server.terminate();server.wait(timeout=10)
