"""Actual disposable Android API35 source UI scope; never live public network."""
import json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,last_turn
from android_input065 import send_exact
import fixture076 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/source-button-scope076-trace.txt').resolve();log=Path('result/source-button-scope076-server.log').resolve()
HOLD="Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania."
def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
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
ACT=pkg+'/pl.localagent.ai.MainActivity'
LOCAL_SCOPE='Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)'
STANDARD_SCOPE='Ta wiadomość: standardowo'
FRESH_LABEL='Otwórz źródło 1 · cedar-wiki.example.org'
VISUAL_LABEL='Zobacz stronę S1'
SAVED_LABEL='Zachowany odczyt S1 w WWW'
def resumed_components(value):
 lines=[l for l in value.splitlines() if 'mResumedActivity:' in l or 'topResumedActivity=' in l]
 return [v for l in lines for v in re.findall(r'(?<![A-Za-z0-9_.])([A-Za-z0-9_.]+/[A-Za-z0-9_.]+)(?![A-Za-z0-9_.])',l)]
def foreground():
 value=adb('shell','dumpsys','activity','activities').decode('utf-8','replace')
 components=resumed_components(value);assert components and set(components)=={ACT},components
 assert b'UNEXPECTED_VISUAL_ACTIVITY' not in adb('logcat','-d','-s','BobSourceScopeQA:E')
def box(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 if m is None:return None
 a=tuple(map(int,m.groups()))
 if a[2]<=a[0] or a[3]<=a[1]:return None
 return a
def visible(n):
 return n.get('package')==pkg and n.get('visible-to-user','true')=='true' and box(n) is not None
def visible_button(n):
 return visible(n) and n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('clickable')=='true'
def named(n,label):
 return n.get('text','')==label or n.get('content-desc','')==label
def one_button(root,label):
 hits=[n for n in root.iter('node') if visible_button(n) and named(n,label)]
 if len(hits)>1:raise AssertionError('ambiguous visible Bob control '+label)
 return hits[0] if hits else None
def source_button(root,label):
 # The saved source control exists only on the latest current research
 # answer. Fresh/visual controls must be its direct siblings in the
 # same visible LinearLayout bubble, never an old source row.
 saved=one_button(root,SAVED_LABEL)
 if saved is None:return None
 parents={c:p for p in root.iter() for c in p}
 parent=parents.get(saved)
 if parent is None or parent.get('class')!='android.widget.LinearLayout' or not visible(parent):return None
 children=[n for n in parent if visible_button(n)]
 # Ensure this is the current per-source bubble, not a collapsed chat list.
 for name in (FRESH_LABEL,VISUAL_LABEL,SAVED_LABEL):
  if sum(named(n,name) for n in children)>1:raise AssertionError('ambiguous current source sibling')
 hits=[n for n in children if named(n,label)]
 if len(hits)!=1:return None
 cb=box(hits[0]);pb=box(parent)
 if not (pb[0]<=cb[0]<cb[2]<=pb[2] and pb[1]<=cb[1]<cb[3]<=pb[3]):return None
 return hits[0]
def scroll_box(root):
 hits=[n for n in root.iter('node') if visible(n) and n.get('class')=='android.widget.ScrollView']
 if len(hits)!=1:return None
 a,b,c,d=box(hits[0]);return (a,b,c,d) if c-a>60 and d-b>100 else None
def snapshot():
 foreground();root=ET.fromstring(dump());foreground();return root
def wait_control(label,source=False,expected=None,scroll=False,act=False):
 selector=source_button if source else one_button
 if source:assert expected is not None and expected[-1]['anchor']['sources']==F.URLS and expected[-1]['role']=='assistant'
 for i in range(20 if scroll else 6):
  if expected is not None:assert journal()==expected
  first=snapshot();n=selector(first,label)
  if n is not None:
   observed_box=box(n)
   # Reobserve exact control, bounds, foreground and current history before action.
   second=snapshot();n2=selector(second,label)
   if n2 is None or box(n2)!=observed_box:continue
   if expected is not None:assert journal()==expected
   if act:
    foreground();tap(n2)
   return n2
  if scroll:
   bounds=scroll_box(first)
   if bounds is None:time.sleep(.4);continue
   if scroll_box(snapshot())!=bounds:continue
   if expected is not None:assert journal()==expected
   a,b,c,d=bounds;x=(a+c)//2;y1,y2=(d-30,b+30) if i<8 else (b+30,d-30)
   foreground();adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450')
  time.sleep(.5)
 capture('unrevealed');raise AssertionError('missing uniquely scoped actual Bob control '+label)
def reveal_text(text,scroll=True):
 for i in range(20 if scroll else 6):
  root=snapshot()
  if any(visible(n) and text in n.get('text','') for n in root.iter('node')):return
  if scroll:
   bounds=scroll_box(root)
   if bounds is not None and scroll_box(snapshot())==bounds:
    a,b,c,d=bounds;x=(a+c)//2;y1,y2=(d-30,b+30) if i<8 else (b+30,d-30)
    foreground();adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450')
  time.sleep(.5)
 capture('unrevealed');raise AssertionError('missing visible Bob text '+text)
def send(q,marker,local=False,stored=None):
 if local:wait_control(STANDARD_SCOPE,act=True);wait_control(LOCAL_SCOPE)
 root=snapshot();fields=[n for n in root.iter('node') if visible(n) and n.get('class')=='android.widget.EditText' and n.get('enabled')=='true'];assert len(fields)==1
 send_exact(q);reveal_text(marker);last_turn(marker,submitted=stored or q);rows=journal();assert rows[-2]['content']==(stored or q)
 wait_control(STANDARD_SCOPE)
 return rows
def clear_dialog_button(root):
 # Native AlertDialog positive button, never a generic label match.
 titles=[n for n in root.iter('node') if visible(n) and n.get('class')=='android.widget.TextView' and n.get('resource-id')=='android:id/alertTitle' and n.get('text')=='Wyczyścić rozmowę?']
 if len(titles)!=1:return None
 all_positive=[n for n in root.iter('node') if visible_button(n) and n.get('resource-id')=='android:id/button1']
 if len(all_positive)!=1:return None
 button=all_positive[0]
 if button.get('text','').casefold()!='wyczyść'.casefold():return None
 return button
def reset_state(root):
 # Bounded synthetic UI metadata, no full screen/history dump in published text.
 keys=('package','class','resource-id','text','enabled','clickable','bounds')
 rows=[{k:n.get(k,'')[:200] for k in keys} for n in root.iter('node') if visible(n) and (n.get('resource-id','').startswith('android:id/') or n.get('text')=='Wyczyścić rozmowę?')][:30]
 return rows
def clear_positive(expected):
 path=Path('result/native-runtime/source-button-scope076-reset-dialog.txt');path.parent.mkdir(exist_ok=True)
 last=None;stage='waiting'
 try:
  for _ in range(6):
   assert journal()==expected and observed()==F.URLS+[F.URLS[0]]
   first=snapshot();last=first;button=clear_dialog_button(first)
   if button is None:time.sleep(.5);continue
   second=snapshot();last=second;confirmed=clear_dialog_button(second)
   if confirmed is None or box(confirmed)!=box(button):time.sleep(.5);continue
   assert journal()==expected and observed()==F.URLS+[F.URLS[0]]
   foreground();stage='exact_native_positive_selected'
   path.write_text(json.dumps({'stage':stage,'actual':reset_state(second),'trace':observed()},ensure_ascii=False),encoding='utf-8')
   tap(confirmed);return
  raise AssertionError('missing exact native clear dialog positive button')
 except Exception as exc:
  path.write_text(json.dumps({'stage':stage,'error':type(exc).__name__,'actual':reset_state(last) if last is not None else [],'trace':observed()},ensure_ascii=False),encoding='utf-8')
  capture('reset-dialog-failed');raise
def clear(expected):
 wait_control('Narzędzia i ustawienia',act=True)
 wait_control('Wyczyść historię rozmowy',scroll=True,act=True)
 reveal_text('Wyczyścić rozmowę?',False);clear_positive(expected)
 wait_control('Czat',act=True);reveal_text('Bob AI',False)
 wait_for(lambda _:journal()==[],timeout=30)
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18720','tcp:18720');adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');reveal_text('Bob AI',False)
  assert observed()==[] and journal(initial=True)==[]
  rows=send(F.QUERY,'Dwa wskazane adresy (bez wyszukiwania).');assert observed()==F.URLS and rows[-1]['anchor']['sources']==F.URLS
  before=send(F.FOLLOW,'Porównuję zapisane źródła',True,F.CANONICAL)
  assert observed()==F.URLS and before[-1]['anchor']['sources']==F.URLS
  for i,r in enumerate(before[-1]['anchor']['read_sources']):assert r['url']==F.URLS[i] and F.TEXT[i] in r['excerpts']
  wait_control(STANDARD_SCOPE,expected=before,act=True);wait_control(LOCAL_SCOPE,expected=before)
  wait_control(FRESH_LABEL,source=True,expected=before,scroll=True,act=True);reveal_text(HOLD,False)
  assert journal()==before and observed()==F.URLS;wait_control(LOCAL_SCOPE,expected=before);foreground();capture('source-scope-local')
  wait_control(VISUAL_LABEL,source=True,expected=before,scroll=True,act=True);reveal_text(HOLD,False);foreground();assert journal()==before and observed()==F.URLS
  wait_control(SAVED_LABEL,source=True,expected=before,scroll=True,act=True);wait_control('WWW: lokalnie (bez nowych połączeń)',expected=before);reveal_text(F.TEXT[0]);foreground();assert journal()==before and observed()==F.URLS;capture('source-scope-saved')
  wait_control('Czat',expected=before,act=True);wait_control(LOCAL_SCOPE,expected=before);assert journal()==before and observed()==F.URLS
  wait_control(LOCAL_SCOPE,expected=before,act=True);wait_control(STANDARD_SCOPE,expected=before)
  wait_control(FRESH_LABEL,source=True,expected=before,scroll=True,act=True);reveal_text(F.TEXT[0]);last_turn(F.TEXT[0],submitted=F.FRESH)
  after=journal();assert len(after)==len(before)+2 and after[-2]['content']==F.FRESH and after[-1]['anchor']['url']==F.URLS[0] and F.TEXT[0] in after[-1]['anchor']['excerpts']
  assert observed()==F.URLS+[F.URLS[0]];foreground();capture('source-scope-standard')
  # Old source bubble must no longer expose a saved-current-source button.
  screen=snapshot();assert not any(visible(n) and 'Zachowany odczyt S1 w WWW' in n.get('text','') for n in screen.iter('node'))
  clear(after);held=send(F.FOLLOW,'Potrzebuję odpowiedzi z potwierdzonymi odczytami',True)
  assert observed()==F.URLS+[F.URLS[0]] and not (held[-1].get('anchor') or {}).get('read_sources');foreground()
  native=Path('result/native-runtime');native.mkdir(exist_ok=True)
  data={'exact_trace':observed(),'local_GET':0,'saved_local_GET':0,'local_history_unchanged':True,'visual_not_launched_local':True,'standard_scope':True,'reset_held':True,'actual_android_ui':True,'source_anchor':after[-1]['anchor']}
  Path('result/source-button-scope076-evidence.txt').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
  (native/'source-button-scope076-android.txt').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
  print('PASS actual Android UI local source click zero GET/history, saved preview local, explicit standard exactly one GET, visual foreground and reset held.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18720');server.terminate();server.wait(timeout=10)
