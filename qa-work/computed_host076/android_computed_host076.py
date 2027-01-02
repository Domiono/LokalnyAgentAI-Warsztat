"""Proposed actual Bob computed/legacy UI. Only disposable synthetic emulator.
Use owned serial, host full gate sets BOB_DISPOSABLE_HISTORY=1.
Never install or build generated app, never use a real user key/data.
"""
import hashlib,json,os,re,shlex,sys,time,xml.etree.ElementTree as ET
from pathlib import Path
from focused_input075 import nodes as observed_fields, safe_enter, Hold
from scoped_scroll076 import selection as select_viewport, gesture as viewport_gesture
from android_controls import adb,capture,dump,last_turn,OUT
proof=OUT;PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.environ.get('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554' and adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
def root():return ET.fromstring(dump())
def history():
 for _ in range(10):
  try:
   e=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')).find("string[@name='chat_history']")
   return json.loads(e.text) if e is not None else []
  except (ET.ParseError,ValueError):time.sleep(.4)
 raise AssertionError('history unavailable')

def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]

def tap(n):a,b,c,d=bounds(n);assert c>a and d>b;adb('shell','input','tap',str((a+c)//2),str((b+d)//2));time.sleep(.35)
def find(r,pkg,label,kind=None,contains=False):
 hits=[]
 for n in r.iter('node'):
  if n.get('package')!=pkg or not visible(n) or kind and n.get('class')!=kind:continue
  texts=[n.get('text',''),n.get('content-desc','')]
  if any(label in t if contains else (t==label or (n.get('class')=='android.widget.Button' and t.casefold()==label.casefold())) for t in texts):hits.append(n)
 return hits[0] if len(hits)==1 else None
def wait(pred,timeout=30):
 deadline=time.monotonic()+timeout;last=None
 while time.monotonic()<deadline:
  last=root();n=pred(last)
  if n is not None and n is not False:return n
  time.sleep(.5)
 if last is not None:(proof/'last-ui.xml').write_bytes(ET.tostring(last,encoding='utf-8'))
 raise AssertionError('Expected UI not found')
def scroll(r,pkg,direction):
 # Fresh owner-bound candidate on both observations; no arbitrary first scroll.
 try:
  scope=select_viewport(r,pkg,foreground_owner());current=root()
  assert select_viewport(current,pkg,foreground_owner())==scope
  x,y,X,Y=viewport_gesture(scope[1],direction)
 except Exception:
  (proof/'last-ui.xml').write_bytes(ET.tostring(root(),encoding='utf-8'))
  raise
 adb('shell','input','swipe',str(x),str(y),str(X),str(Y),'300');time.sleep(.35)
def at(pkg,label,kind=None,contains=False):
 r=root();n=find(r,pkg,label,kind,contains)
 if n is not None:return n
 for direction in (1,-1):
  for _ in range(10):
   r=root()
   if not any(n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and visible(n) for n in r.iter('node')):break
   scroll(r,pkg,direction);n=find(root(),pkg,label,kind,contains)
   if n is not None:return n
 return wait(lambda r:find(r,pkg,label,kind,contains),timeout=15)
def foreground_owner():
 # Actual resumed activity, not assumed from the coordinate target. Multiple
 # duplicate records of the same resumed package are acceptable, conflicts HOLD.
 raw=adb('shell','dumpsys','activity','activities').decode('utf-8','replace')
 hits=set()
 for line in raw.splitlines():
  if 'mResumedActivity:' not in line and 'topResumedActivity=' not in line:continue
  m=re.search(r'\bu\d+\s+([A-Za-z0-9._]+)/[^\s}]+',line)
  if m:hits.add(m.group(1))
 return next(iter(hits)) if len(hits)==1 else None
class AppFieldDriver:
 def __init__(self,pkg,target,known):self.pkg=pkg;self.target=target;self.known=known
 def owner(self):return foreground_owner()
 def observe(self):return ET.tostring(root(),encoding='utf-8')
 def inventory(self):
  if self.owner()!=self.pkg:raise Hold('app not resumed for field inventory')
  pages=[];seen=set()
  def append_page(rr):
   x=ET.tostring(rr,encoding='utf-8');pages.append(x);seen.update(observed_fields(x,self.pkg,self.known));return seen==self.known
  if append_page(root()):return pages
  for direction in (-1,1):
   for _ in range(10):
    if self.owner()!=self.pkg:raise Hold('app lost foreground during inventory')
    rr=root();scroll(rr,self.pkg,direction)
    if append_page(root()):return pages
  return pages # helper checks completeness and refuses missing observations
 def seek(self,target):
  if self.owner()!=self.pkg or target!=self.target:raise Hold('wrong owner/target seek')
  at(self.pkg,target,'android.widget.EditText')
 def tap(self,b):
  # The helper supplied an exact fresh node rectangle; re-read actual target
  # bounds before action and refuse layout movement rather than guessing.
  if self.owner()!=self.pkg:raise Hold('app lost foreground before tap')
  rr=root();f=observed_fields(ET.tostring(rr,encoding='utf-8'),self.pkg,self.known).get(self.target)
  if f is None or f.bounds!=b:raise Hold('field moved before focus tap')
  a,y,c,d=b;adb('shell','input','tap',str((a+c)//2),str((y+d)//2));time.sleep(.35)
 def _focus(self):
  if self.owner()!=self.pkg:raise Hold('app lost foreground before input')
  row=observed_fields(self.observe(),self.pkg,self.known);f=row.get(self.target)
  if f is None or not f.focused or sum(i.focused for i in row.values())!=1:raise Hold('exact target not focused')
  return f
 def clear(self):
  before=self._focus();adb('shell','input','keycombination','113','29');after=self._focus()
  if before.text!=after.text:raise Hold('unexpected text after selection',True)
  adb('shell','input','keyevent','67')
 def append(self,value):
  self._focus();adb('shell','input','text',shlex.quote(value.replace(' ','%s')));time.sleep(.15)
input_progress=[]
def enter(pkg,label,value,empty,state):
 try:r=safe_enter(AppFieldDriver(pkg,label,set(empty)),pkg,label,value,empty,state)
 except Exception as e:
  input_progress.append({'target':label,'outcome':'HOLD','reason':str(e) if isinstance(e,Hold) else type(e).__name__,'mutation_possible':e.mutation_possible if isinstance(e,Hold) else True});(proof/'input-progress.json').write_text(json.dumps(input_progress,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
  try:(proof/'last-ui.xml').write_bytes(ET.tostring(root(),encoding='utf-8'))
  except Exception:pass
  raise
 assert r['other_fields_unchanged'] and not r['submitted'];state.clear();state.update(r['observed']);input_progress.append({'target':label,'outcome':'PASS','text_sha256':sha(value.encode()),'bytes':len(value.encode()),'all_known_fields_unchanged_except_target':True});(proof/'input-progress.json').write_text(json.dumps(input_progress,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
 # Gesture Back is not a text effect: only close verified visible input method
 # while exact generated app remains resumed. If uncertain, keep viewport.
 ime=adb('shell','dumpsys','input_method').decode(errors='replace')
 if ('mInputShown=true' in ime or 'mShowRequested=true' in ime) and foreground_owner()==pkg:adb('shell','input','keyevent','4');time.sleep(.25)
def docs_field(r):return next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('class')=='android.widget.EditText' and visible(n)),None)
def docs_folder(r):return next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('resource-id','').endswith('/header_title') and n.get('text')=='Files in Documents'),None)
def documents():
 wait(docs_field)
 if docs_folder(root()) is None:
  tap(wait(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('content-desc')=='Show roots'),None)))
  labels={'Internal storage','Internal shared storage',adb('shell','getprop','ro.product.model').decode().strip(),adb('shell','settings','get','global','device_name').decode().strip()}
  tap(wait(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text') in labels),None)))
  tap(wait(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text')=='Documents' and not n.get('resource-id','').endswith('/breadcrumb_text')),None)));wait(docs_folder)
 return wait(docs_field)
def picker_name(name):
 n=documents();pkg=n.get('package');rid=n.get('resource-id');assert pkg in ('com.android.documentsui','com.google.android.documentsui') and rid and foreground_owner()==pkg
 def exact_picker(rr,want=None,focus=False):
  edits=[x for x in rr.iter('node') if x.get('package')==pkg and x.get('class')=='android.widget.EditText' and visible(x)]
  if len(edits)!=1:return None
  x=edits[0];return x if x.get('resource-id')==rid and (not focus or x.get('focused')=='true') and (want is None or x.get('text')==want) else None
 rr=root();(proof/'picker-last.xml').write_bytes(ET.tostring(rr,encoding='utf-8'));before=exact_picker(rr);assert before is not None and foreground_owner()==pkg
 tap(before);f=wait(lambda rr:exact_picker(rr,focus=True));assert foreground_owner()==pkg and f.get('text')==before.get('text')
 # No retry after any selection/delete or text input. Require same focused
 # input before every primitive and exact observed empty/content after.
 rr=root();(proof/'picker-last.xml').write_bytes(ET.tostring(rr,encoding='utf-8'));assert exact_picker(rr,f.get('text'),True) is not None and foreground_owner()==pkg;adb('shell','input','keycombination','113','29')
 assert exact_picker(root(),f.get('text'),True) is not None and foreground_owner()==pkg;adb('shell','input','keyevent','67')
 wait(lambda rr:exact_picker(rr,'',True));rr=root();(proof/'picker-last.xml').write_bytes(ET.tostring(rr,encoding='utf-8'));assert exact_picker(rr,'',True) is not None and foreground_owner()==pkg
 adb('shell','input','text',name);wait(lambda rr:exact_picker(rr,name,True));assert exact_picker(root(),name,True) is not None and foreground_owner()==pkg
 (proof/'picker-last.xml').write_bytes(ET.tostring(root(),encoding='utf-8'));tap(wait(lambda r:next((n for n in r.iter('node') if n.get('package')==pkg and n.get('text','').upper() in ('SAVE','ZAPISZ') and visible(n)),None)))
def spinner_node(root,label,selected=None):
 matches=[n for n in root.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.Spinner' and n.get('content-desc')==label and n.get('clickable')=='true' and visible(n)]
 if len(matches)!=1:return None
 n=matches[0]
 if selected is not None and not any(x.get('text')==selected and visible(x) for x in n.iter('node')):return None
 return n

def spinner_choice(label,value):
 # The preceding TextView has the same visible label but is not clickable.
 # Select only the actual accessible Spinner, then verify its selected child.
 at(PKG,label,'android.widget.Spinner')
 assert foreground_owner()==PKG;tap(wait(lambda r:spinner_node(r,label)))
 def option(root):
  matches=[n for n in root.iter('node') if n.get('package')==PKG and n.get('class') in ('android.widget.CheckedTextView','android.widget.TextView') and n.get('text')==value and visible(n)]
  return matches[0] if len(matches)==1 else None
 selected=wait(option);capture('program-operator-popup')
 tap(selected)
 # Changing an operation may relayout and move the same spinner off-screen.
 # Re-find it by its exact accessible label; do not tap or choose again.
 at(PKG,label,'android.widget.Spinner')
 wait(lambda r:spinner_node(r,label,value));capture('program-operator-selected')

def menu():
 tap(at(PKG,'Narzędzia i ustawienia'));tap(at(PKG,'Tworzenie programu (test lokalny)'))



def program_modal_item(rr,label):
 # Exact already-visible modal from actual R2 XML. No fallback to an
 # underlying chat/menu, no guessed coordinates or duplicate clicks.
 choices=['Nowy program','Nowy program dokumentów','Nowy program rejestru','Wyłącz test']
 if label not in choices:return None
 def owned(n,cls,rid):
  return n.get('package')==PKG and n.get('class')==cls and n.get('resource-id')==rid and n.get('enabled')=='true' and visible(n)
 titles=[n for n in rr.iter('node') if owned(n,'android.widget.TextView','android:id/alertTitle') and n.get('text')=='Tworzenie programu']
 lists=[n for n in rr.iter('node') if owned(n,'android.widget.ListView','android:id/select_dialog_listview')]
 closes=[n for n in rr.iter('node') if owned(n,'android.widget.Button','android:id/button2') and n.get('text','').casefold()=='zamknij']
 if len(titles)!=1 or len(lists)!=1 or len(closes)!=1:return None
 items=[n for n in lists[0].iter('node') if owned(n,'android.widget.TextView','android:id/text1')]
 if [n.get('text') for n in items]!=choices:return None
 return items[choices.index(label)]
def choose_program_modal(label):
 expected=wait(lambda rr:program_modal_item(rr,label));assert foreground_owner()==PKG
 rr=root();current=program_modal_item(rr,label)
 assert current is not None and bounds(current)==bounds(expected) and foreground_owner()==PKG
 tap(current)

def press(label):tap(at(PKG,label,'android.widget.Button'))
def mark(label):assert at(PKG,label,contains=True) is not None
def new_field(empty,state,label):assert label not in state;empty[label]=label;state[label]=label
def edit(label,value,empty,state):enter(PKG,label,value,empty,state)
def draft(computed):
 goal='Rejestr oblicza mase i bialko z porcji.' if computed else 'Rejestr sumuje wpisane oplaty.'
 choose_program_modal('Nowy program rejestru')
 label='Cel programu rejestru';empty={label:'Co program ma robić?'};state=dict(empty);edit(label,goal,empty,state);press('Ustaw pola i kroki')
 empty={x:x for x in ('Nazwa programu rejestru','Nazwa pola wpisu 1')};state=dict(empty)
 title='Rejestr porcji' if computed else 'Rejestr oplat'
 edit('Nazwa programu rejestru',title,empty,state);edit('Nazwa pola wpisu 1','Porcje' if computed else 'Oplata',empty,state);spinner_choice('Typ pola wpisu 1','Liczba')
 if computed:
  press('Dodaj pole wpisu');new_field(empty,state,'Nazwa pola wpisu 2');edit('Nazwa pola wpisu 2','Gramy',empty,state);spinner_choice('Typ pola wpisu 2','Liczba')
  press('Dodaj pole wpisu');new_field(empty,state,'Nazwa pola wpisu 3');edit('Nazwa pola wpisu 3','BialkoNaGram',empty,state);spinner_choice('Typ pola wpisu 3','Liczba')
  press('Dodaj pole wyliczane');new_field(empty,state,'Nazwa pola wyliczanego 1');edit('Nazwa pola wyliczanego 1','Masa',empty,state)
  for token in ('Porcje','*','Gramy'):
   spinner_choice('Element wzoru 1',token);press('Dodaj element wzoru 1')
  mark('Porcje * Gramy')
  press('Dodaj pole wyliczane');new_field(empty,state,'Nazwa pola wyliczanego 2');edit('Nazwa pola wyliczanego 2','Bialko',empty,state)
  for token in ('Masa','*','BialkoNaGram'):
   spinner_choice('Element wzoru 2',token);press('Dodaj element wzoru 2')
  mark('Masa * BialkoNaGram')
 press('Dodaj krok rejestru');spinner_choice('Działanie rejestru 1','Suma');spinner_choice('Źródło kroku rejestru 1','records · Zapisane wpisy');spinner_choice('Pole działania rejestru 1','c2 · Bialko' if computed else 'f1 · Oplata')
 press('Dodaj wynik rejestru');spinner_choice('Źródło wyniku rejestru 1','r1 · Krok 1');new_field(empty,state,'Nazwa wyniku rejestru 1');edit('Nazwa wyniku rejestru 1','Lacznie',empty,state);spinner_choice('Zapis wyniku rejestru 1','TXT')
 press('Pokaż plan');mark('Sprawdź plan programu');mark('Zsumuj '+('Bialko' if computed else 'Oplata'))
 if computed:mark('Masa = (Porcje * Gramy)');mark('Bialko = (Masa * BialkoNaGram)')
 capture('computed-review' if computed else 'legacy-review');return goal,title
def export(name,row):
 # Only export the currently newest reviewed source. Strict exact digest and
 # unique actual resulting picker file; no inferred directory or stale file.
 path='/sdcard/Documents/'+name
 assert path not in adb('shell','find','/sdcard/Documents','-maxdepth','1','-type','f').decode().splitlines()
 tap(at(PKG,'Zapisz źródła programu offline (ZIP)','android.widget.Button'))
 picker_name(name)
 end=time.monotonic()+45
 while time.monotonic()<end:
  files=adb('shell','find','/sdcard/Documents','-maxdepth','1','-type','f').decode().splitlines()
  if path in files:
   raw=adb('exec-out','cat',path)
   if sha(raw)==row['anchor']['source_sha']:break
  time.sleep(.5)
 else:raise AssertionError('Fresh selected source ZIP missing or SHA differs')
 mark('Źródła ZIP zapisane i potwierdzone.');assert adb('exec-out','cat',path)==raw;return raw
def run():
 import computed_record075 as computed,collection_graph071 as legacy
 adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
 adb('shell','am','start','-W','-n',ACT);time.sleep(5)
 tap(at(PKG,'Projekt:',contains=True))
 tap(wait(lambda rr:next((n for n in rr.iter('node') if 'documentsui' in n.get('package','') and 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
 tap(wait(lambda rr:next((n for n in rr.iter('node') if 'documentsui' in n.get('package','') and n.get('text','').upper()=='ALLOW'),None)));mark('Projekt: BobQA')
 menu();mark('Włączyć tworzenie programu (test lokalny)?');press('Włącz')
 proof_rows=[]
 assert sys.argv[1:] in (['--legacy'],['--computed'])
 for is_comp in (sys.argv[1]=='--computed',):
  # Enable callback already opened the exact modal; verify it without re-opening.
  wait(lambda rr:program_modal_item(rr,'Nowy program rejestru'));rr=root()
  assert foreground_owner()==PKG and program_modal_item(rr,'Nowy program rejestru') is not None
  (proof/'modal-after-enable.xml').write_bytes(ET.tostring(rr,encoding='utf-8'))
  goal,title=draft(is_comp);before=history();press('Anuluj');assert history()==before
  menu();assert draft(is_comp)==(goal,title);press('Przygotuj źródła');mark('Zachować źródła ZIP?');assert history()==before;press('Zachowaj źródła')
  last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=goal);h=history();assert len(h)==len(before)+2 and h[:-2]==before
  row=h[-1];assert row['anchor']['kind']==(computed.KIND if is_comp else 'collection_flow071') and 'program_receipt070' in row
  # Separate newly installed disposable Bob profile for each arm; only one
  # kept source exists, and the SHA is independently checked.
  suffix='computed' if is_comp else 'legacy';raw=export('Bob-host076-'+suffix+'-1.zip',row)
  g=(computed.source_goal if is_comp else legacy.source_goal)(raw);assert g and g['title']==title
  locked=json.loads((Path(__file__).parent/'native_spec076.json').read_text(encoding='utf-8'));expect=next(x['goal'] for x in locked if x['mode']==suffix);assert g==expect
  assert g['nodes'][-1]['op']=='sum' and g['nodes'][-1]['field']==('c2' if is_comp else 'f1')
  assert g['outputs']==[{'ref':'r1','label':'Lacznie','export':'txt'}]
  if is_comp:assert g['computed']==[{'id':'c1','label':'Masa','formula':'f1 * f2'},{'id':'c2','label':'Bialko','formula':'c1 * f3'}]
  adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert history()==h
  assert export('Bob-host076-'+suffix+'-2.zip',row)==raw
  proof_rows.append({'kind':row['anchor']['kind'],'sha256':sha(raw),'bytes':len(raw),'goal':g,'restart_exact':True})
 menu();choose_program_modal('Wyłącz test');assert history()==h
 assert adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
 (OUT/'computed-host-proof.json').write_text(json.dumps(proof_rows,ensure_ascii=False,sort_keys=True),encoding='utf-8')
 print('PASS native '+sys.argv[1]+' review/keep/export/restart, unchanged project; no generated app installed or signed',flush=True)
if __name__=='__main__':run()
