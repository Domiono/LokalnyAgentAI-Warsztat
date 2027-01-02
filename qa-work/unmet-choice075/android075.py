"""Actual disposable Android visible choice. Zero synthetic public GET; no model."""
import copy,json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture074 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/unmet-choice075-trace.txt').resolve();log=Path('result/unmet-choice075-server.log').resolve()
def journal():
 root=ET.fromstring(adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml'))
 val=root.find("string[@name='chat_history']");return json.loads(val.text) if val is not None else []
def reveal(text,button=False):
 for i in range(18):
  r=ET.fromstring(dump())
  hits=[n for n in r.iter('node') if (n.get('text')==text and n.get('class')=='android.widget.Button') if button] if button else [n for n in r.iter('node') if text in n.get('text','')]
  if hits:return hits[-1]
  scroll=next((n for n in r.iter('node') if n.get('class')=='android.widget.ScrollView'),None)
  if scroll is None:time.sleep(.4);continue
  a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;y1,y2=(d-30,b+30) if i<9 else (b+30,d-30)
  adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');time.sleep(.5)
 capture('unmet-choice075-unrevealed');raise AssertionError('missing actual visible answer/button '+text)
def start():adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI');node('Ta wiadomość: standardowo')
def restart(old):
 adb('shell','am','force-stop',pkg);start();assert journal()==old
def send(text,marker):
 old=journal();send_exact(text);reveal(marker);last_turn(marker,submitted=text);now=journal()
 assert len(now)==len(old)+2 and now[:len(old)]==old and now[-2]['content']==text and marker in now[-1]['content']
 assert not now[-1].get('archive') and not now[-1].get('image') and trace.read_bytes()==b''
 return now
def decision(before,action):
 now=journal();assert len(now)==len(before) and now[:-1]==before[:-1]
 original=copy.deepcopy(now[-1]);side=original['anchor'].pop('unmet_choice075')
 assert original==before[-1] and side['version']==1 and side['action']==action and re.fullmatch('[a-f0-9]{64}',side['receipt_sha'])
 return now
def draft(value):
 edit=lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText'),None)
 tap(wait_for(edit));adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 if value:adb('shell','input','text',value)
 wait_for(lambda r: True if edit(r) is not None and edit(r).get('text','') in ([value] if value else ['', 'Napisz wiadomość']) else None,timeout=10)
 adb('shell','input','keyevent','4')
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18714','tcp:18714');start()
  # First input creates private prefs, no assumption of pre-existing file.
  g='Zrob model 3D zadaszonego przejscia miedzy pawilonami';f='Chcialbym w nim wiszacy detal.'
  send_exact(g);reveal('Nie powstał model 3D');last_turn('Nie powstał model 3D',submitted=g);assert len(journal())==2
  before=send(f,'Ostatnie niezakończone polecenie')
  reveal('Kontynuuj ten sam cel',True);reveal('Zakończ ten cel',True)
  draft('NowyTekst');tap(reveal('Kontynuuj ten sam cel',True));node('Masz rozpoczętą wiadomość')
  assert journal()==before and any(n.get('class')=='android.widget.EditText' and n.get('text')=='NowyTekst' for n in ET.fromstring(dump()).iter('node'))
  draft('');tap(reveal('Kontynuuj ten sam cel',True));reveal('Wybrano dalszy ciąg')
  after=decision(before,'continue');capture('unmet-choice075-selected');restart(after);reveal('Wybrano dalszy ciąg')
  assert not any(n.get('text')=='Kontynuuj ten sam cel' for n in ET.fromstring(dump()).iter('node'))
  now=send('Dopracuj','Nadal chodzi o polecenie');assert g in now[-1]['content'];reveal(f)
  g2='Zrob model 3D dekoracyjnego wodotrysku z czterema dyszami';f2='Chcialbym zeby byl nizszy.'
  send(g2,'Nie powstał model 3D');before=send(f2,'Ostatnie niezakończone polecenie')
  tap(reveal('Zakończ ten cel',True));reveal('Zakończono niezrealizowany cel');after=decision(before,'discard');capture('unmet-choice075-discarded');restart(after);reveal('Zakończono niezrealizowany cel')
  now=send('Kontynuuj','Nie mam potwierdzonego wykonania');assert g2 not in now[-1]['content']
  now=send('Ile wynosi 21 razy 3?','= 63');assert now[-1]['anchor']['exact_n067']=='63'
  assert len(now)==14 and trace.read_bytes()==b''
  restart(now);assert journal()==now and trace.read_bytes()==b''
  Path('result/unmet-choice075-evidence.txt').write_text(json.dumps({'history':now,'zero_public_get':True,'no_new_artifact':True,'draft_no_effect':True,'two_decisions':True,'restarts':3,'calc':63},ensure_ascii=False,indent=2),encoding='utf-8')
  print('PASS actual Android UI unresolved goal choice, draft hold, continue/discard, 3 restarts, 7 turns, zero synthetic GET.')
 finally:
  adb('reverse','--remove','tcp:18714');server.terminate();server.wait(timeout=10)
