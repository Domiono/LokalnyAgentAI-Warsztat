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
def wizard_page(rr):
 titles=[n for n in rr.iter('node') if n.get('package')==PKG and n.get('resource-id')=='android:id/alertTitle' and n.get('text')=='Kreator rejestru (bez kodu)' and visible(n)]
 heads=[n.get('text','') for n in rr.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.TextView' and re.fullmatch(r'[1-9][0-9]*/[1-9][0-9]* · .+',n.get('text','')) and visible(n)]
 if len(titles)!=1 or len(heads)!=1:return None
 match=re.fullmatch(r'([1-9][0-9]*)/([1-9][0-9]*) · (.+?)( · Powiązane późniejsze elementy: tylko podgląd)?',heads[0])
 if not match or int(match[1])>int(match[2]):return None
 return int(match[1]),int(match[2]),match[3],bool(match[4])
def page_expect(heading):
 return wait(lambda rr: p if (p:=wizard_page(rr)) and p[2]==heading and foreground_owner()==PKG else None)
def page_button(name,enabled=True):
 rr=root();p=wizard_page(rr);assert p and foreground_owner()==PKG
 n=find(rr,PKG,name,'android.widget.Button');assert n is not None and (n.get('enabled')=='true')==enabled
 return n
def page_press(name,heading):
 p=page_expect(heading);rr=root();assert wizard_page(rr)==p and foreground_owner()==PKG
 n=find(rr,PKG,name,'android.widget.Button');assert n is not None and n.get('enabled')=='true';tap(n)
def move(direction,heading,target):
 p=page_expect(heading);page_press(direction,heading);q=page_expect(target);assert q[1]==p[1] and q[0]==p[0]+(1 if direction=='Dalej' else -1)
def add_item(kind,heading,target):
 p=page_expect(heading);page_press('Dodaj',heading)
 def choice(rr):
  title=find(rr,PKG,'Dodaj element rejestru','android.widget.TextView')
  n=find(rr,PKG,kind,'android.widget.TextView')
  return n if title is not None and n is not None and foreground_owner()==PKG else None
 n=wait(choice);rr=root();now=choice(rr);assert now is not None and bounds(now)==bounds(n);tap(now)
 q=page_expect(target);assert q[1]==p[1]+1
class AppFieldDriver:
 def __init__(self,pkg,target,known):self.pkg=pkg;self.target=target;self.known=known;self.page=wizard_page(root())
 def owner(self):
  if self.page is not None and wizard_page(root())!=self.page:return None
  return foreground_owner()
 def observe(self):
  rr=root()
  if self.page is not None and wizard_page(rr)!=self.page:raise Hold('wrong wizard page')
  return ET.tostring(rr,encoding='utf-8')
 def inventory(self):
  if self.owner()!=self.pkg:raise Hold('app not resumed for field inventory')
  return [self.observe()] # exactly one manageable page; do not scroll during input
 def seek(self,target):
  if self.owner()!=self.pkg or target!=self.target:raise Hold('wrong owner/target seek')
  if self.page is not None:assert find(root(),self.pkg,target,'android.widget.EditText') is not None
  else:at(self.pkg,target,'android.widget.EditText')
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
 if 'mInputShown=true' in ime and foreground_owner()==pkg:
  rr=root();p=wizard_page(rr)
  if p is not None:
   assert all(find(rr,PKG,x,'android.widget.Button') is not None for x in ('Wstecz','Dalej','Dodaj','Usuń','Anuluj','Pokaż plan')),'wizard footer clipped while keyboard active'
  adb('shell','input','keyevent','4');time.sleep(.25)
  if p is not None:assert wizard_page(root())==p,'keyboard Back changed wizard page'
def spinner_node(root,label,selected=None):
 matches=[n for n in root.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.Spinner' and n.get('content-desc')==label and n.get('clickable')=='true' and visible(n)]
 if len(matches)!=1:return None
 n=matches[0]
 if selected is not None and not any(x.get('text')==selected and visible(x) for x in n.iter('node')):return None
 return n

def spinner_choice(label,value):
 # The preceding TextView has the same visible label but is not clickable.
 # Select only the actual accessible Spinner, then verify its selected child.
 if wizard_page(root()) is not None:assert spinner_node(root(),label) is not None
 else:at(PKG,label,'android.widget.Spinner')
 assert foreground_owner()==PKG;tap(wait(lambda r:spinner_node(r,label)))
 def option(root):
  matches=[n for n in root.iter('node') if n.get('package')==PKG and n.get('class') in ('android.widget.CheckedTextView','android.widget.TextView') and n.get('text')==value and visible(n)]
  return matches[0] if len(matches)==1 else None
 selected=wait(option);capture('program-operator-popup')
 tap(selected)
 # Changing an operation may relayout and move the same spinner off-screen.
 # Re-find it by its exact accessible label; do not tap or choose again.
 if wizard_page(root()) is not None:assert spinner_node(root(),label) is not None
 else:at(PKG,label,'android.widget.Spinner')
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
from picker_scope import inspect as inspect_picker,PKGS,ROOTS
DEVICE_LABEL=adb('shell','getprop','ro.product.model').decode('utf-8','strict').strip()
assert re.fullmatch(r'[A-Za-z0-9._ -]{1,80}',DEVICE_LABEL)
def open_short(spec):
 goal,title=spec['request'],spec['title']
 choose_program_modal('Nowy program rejestru')
 label='Cel programu rejestru';empty={label:'Co program ma robić?'};state=dict(empty);edit(label,goal,empty,state);press('Ustaw pola i kroki')
 assert page_expect('Nazwa programu')[:2]==(1,2)
 def current_edit(label,value,heading):
  page_expect(heading);empty={label:label};state=dict(empty);edit(label,value,empty,state);page_expect(heading)
 current_edit('Nazwa programu rejestru',title,'Nazwa programu')
 move('Dalej','Nazwa programu','Pole wpisu 1');heading='Pole wpisu 1'
 current_edit('Nazwa pola wpisu 1',spec['field'],heading);spinner_choice('Typ pola wpisu 1','Liczba')
 comp=spec['mode']=='computed'
 if comp:
  add_item('Pole wyliczane',heading,'Pole wyliczane 1');heading='Pole wyliczane 1'
  current_edit('Nazwa pola wyliczanego 1','Kwadrat',heading)
  for token in ('Pomiar','*','Pomiar'):
   spinner_choice('Element wzoru 1',token);page_press('Dodaj element wzoru 1',heading)
  assert find(root(),PKG,'Pomiar * Pomiar','android.widget.TextView') is not None
 add_item('Krok rejestru',heading,'Krok rejestru 1');heading='Krok rejestru 1'
 spinner_choice('Działanie rejestru 1','Suma');spinner_choice('Źródło kroku rejestru 1','records · Zapisane wpisy');spinner_choice('Pole działania rejestru 1','c1 · Kwadrat' if comp else 'f1 · Pomiar')
 add_item('Wynik rejestru',heading,'Wynik rejestru 1');heading='Wynik rejestru 1'
 spinner_choice('Źródło wyniku rejestru 1','r1 · Krok 1');current_edit('Nazwa wyniku rejestru 1','Wynik',heading);spinner_choice('Zapis wyniku rejestru 1','TXT')
 page_press('Pokaż plan',heading);mark('Sprawdź plan programu');mark('Zsumuj '+('Kwadrat' if comp else 'Pomiar'))
 if comp:mark('Kwadrat = (Pomiar * Pomiar)')
 return goal
def file_names(directory):
 assert directory in ('/sdcard/Download','/sdcard/Documents',DATA)
 raw=adb('shell','find',directory,'-maxdepth','1','-type','f','-print').decode('utf-8','strict').splitlines()
 assert all(x.startswith(directory+'/') and re.fullmatch(r'[A-Za-z0-9._ -]+',x[len(directory)+1:]) for x in raw), 'unexpected owned directory filename'
 assert len(raw)==len(set(raw));return set(raw)
def exact_bytes(path):
 assert any(path.startswith(x+'/') and re.fullmatch(r'[A-Za-z0-9._ -]+',path[len(x)+1:]) for x in ('/sdcard/Download','/sdcard/Documents',DATA))
 n=int(adb('shell','stat','-c','%s',path).strip());assert 0<n<=65536
 b=adb('exec-out','cat',path);assert len(b)==n;return b
def provision_markers(arm):
 # Real harmless synthetic ZIP markers in sole fresh owned emulator only.
 import io,zipfile
 marker='BobWizardGate_'+sha(('wizard-export-076-'+arm).encode())[:16]+'.zip'
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as z:z.writestr('marker.txt','owned synthetic wizard export '+arm)
 raw=out.getvalue();f=proof/marker;f.write_bytes(raw)
 state={}
 for rootname,short in ROOTS.items():
  directory='/sdcard/'+short
  adb('shell','mkdir','-p',directory)
  assert adb('shell','readlink','-f',directory).decode().strip()=='/storage/emulated/0/'+short,'owned public directory canonical mismatch'
  assert file_names(directory)==set(),'unexpected preexisting public files'
  path=directory+'/'+marker;adb('push',str(f),path);assert file_names(directory)=={path} and exact_bytes(path)==raw
  # Normal guest media scan for synthetic marker visibility in Downloads provider;
  # if picker doesn't display marker the gate holds without a save.
  adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+path)
  state[directory]={path:raw}
 return marker,state
def scope_now(marker,required=True):
 owner=foreground_owner();rr=root()
 if owner not in PKGS:return None
 scope=inspect_picker(ET.tostring(rr,encoding='utf-8'),owner,marker,device=DEVICE_LABEL)
 if scope is None or required and not scope.marker_verified:return None
 return scope
def wait_scope(marker):
 end=time.monotonic()+25
 while time.monotonic()<end:
  selected=scope_now(marker)
  if selected is not None:return selected
  time.sleep(.5)
 (proof/'picker-last.xml').write_bytes(ET.tostring(root(),encoding='utf-8'))
 raise AssertionError('No unique visible owned root marker and filename/save control; no effect')
def check_state(state):
 allowed={'/sdcard/Download','/sdcard/Documents','/sdcard/Documents/BobQA'}
 assert set(state)==allowed
 for directory,files in state.items():
  assert adb('shell','readlink','-f',directory).decode().strip()=='/storage/emulated/0/'+directory[len('/sdcard/'):]
  assert file_names(directory)==set(files)
  for path,raw in files.items():
   assert exact_bytes(path)==raw,'owned directory file bytes changed'
def check_selected(scope,marker,state):
 directory='/sdcard/'+scope.public_dir;assert directory in state and scope.marker_verified
 expected_marker='original.txt' if scope.root=='BobQA' else marker
 assert directory+'/'+expected_marker in state[directory]
 check_state(state)
 assert exact_bytes(directory+'/'+expected_marker)==state[directory][directory+'/'+expected_marker]
 return directory
def edit_picker(marker,initial,name,state):
 assert re.fullmatch(r'Bob-wizard-export076-(legacy|computed)-[12]\.zip',name)
 def same(require_marker=False,want=None,focus=False):
  rr=root();owner=foreground_owner()
  scope=inspect_picker(ET.tostring(rr,encoding='utf-8'),owner,marker,typing=focus,device=DEVICE_LABEL)
  if scope is None or (scope.owner,scope.root,scope.public_dir)!=(initial.owner,initial.root,initial.public_dir) or require_marker and not scope.marker_verified:return None
  nodes=[n for n in rr.iter('node') if n.get('package')==owner and n.get('class')=='android.widget.EditText' and n.get('resource-id')=='android:id/title' and visible(n) and n.get('enabled')=='true']
  if len(nodes)!=1 or tuple(bounds(nodes[0]))!=scope.edit or focus and nodes[0].get('focused')!='true' or want is not None and nodes[0].get('text')!=want:return None
  return scope,nodes[0]
 first=same(require_marker=True,want=initial.filename);assert first is not None
 fresh=same(require_marker=True,want=initial.filename);assert fresh is not None and fresh[0].edit==first[0].edit;tap(fresh[1])
 assert same(want=initial.filename,focus=True) is not None
 adb('shell','input','keycombination','113','29');assert same(want=initial.filename,focus=True) is not None
 adb('shell','input','keyevent','67');assert same(want='',focus=True) is not None
 adb('shell','input','text',name);assert same(want=name,focus=True) is not None
 ime=adb('shell','dumpsys','input_method').decode(errors='replace')
 if 'mInputShown=true' in ime:
  assert same(want=name,focus=True) is not None;adb('shell','input','keyevent','4');time.sleep(.35)
 ready=same(require_marker=True,want=name);assert ready is not None
 check_selected(ready[0],marker,state)
 rr=root();owner=foreground_owner();scope=inspect_picker(ET.tostring(rr,encoding='utf-8'),owner,marker,device=DEVICE_LABEL)
 saves=[n for n in rr.iter('node') if n.get('package')==owner and n.get('resource-id')=='android:id/button1' and n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and visible(n)]
 assert scope==ready[0] and len(saves)==1 and tuple(bounds(saves[0]))==scope.save
 (proof/'picker-last.xml').write_bytes(ET.tostring(rr,encoding='utf-8'));tap(saves[0]);return scope
def export(name,row,marker,state):
 check_state(state);h=history()
 assert len([r for r in h if r.get('archive')==row.get('archive') and r.get('anchor')==row.get('anchor')])==1
 assert all(not any(x.endswith('/'+name) for x in files) for files in state.values())
 tap(at(PKG,'Zapisz źródła programu offline (ZIP)','android.widget.Button'));scope=wait_scope(marker)
 directory=check_selected(scope,marker,state)
 selected=edit_picker(marker,scope,name,state);assert selected.public_dir==scope.public_dir
 end=time.monotonic()+45;new=None
 while time.monotonic()<end:
  observed=file_names(directory);delta=observed-set(state[directory])
  if len(delta)>1 or not set(state[directory])<=observed:raise AssertionError('ambiguous or removed public file')
  if len(delta)==1:
   path=next(iter(delta));assert path.rsplit('/',1)[1]==name,'actual returned filename not exact unique selection'
   try:
    raw=exact_bytes(path)
    if sha(raw)==row['anchor']['source_sha']:new=path;break
   except (ValueError,AssertionError):pass # bounded read-only verification, never repeat save
  time.sleep(.5)
 assert new is not None
 wait(lambda rr:True if foreground_owner()==PKG else None)
 mark('Źródła ZIP zapisane i potwierdzone.');assert history()==h
 state[directory][new]=raw;check_state(state)
 return raw,{'observed_root':scope.root,'actual_public_name':new.rsplit('/',1)[1],'sha256':sha(raw),'bytes':len(raw)}
def cancel_export(marker,state,h):
 check_state(state);tap(at(PKG,'Zapisz źródła programu offline (ZIP)','android.widget.Button'));scope=wait_scope(marker)
 assert scope.owner==foreground_owner() and scope_now(marker)==scope
 ime=adb('shell','dumpsys','input_method').decode(errors='replace');assert 'mInputShown=true' not in ime
 check_selected(scope,marker,state);assert scope_now(marker)==scope and foreground_owner()==scope.owner
 adb('shell','input','keyevent','4')
 wait(lambda rr:True if foreground_owner()==PKG else None)
 mark('Anulowano wybór miejsca zapisu. Nie potwierdzono nowego zapisu.')
 assert history()==h;check_state(state)
def run():
 import computed_record075 as computed,collection_graph071 as legacy,io,zipfile
 assert sys.argv[1:] in (['--legacy'],['--computed'])
 arm=sys.argv[1][2:];spec=next(x for x in json.loads((Path(__file__).parent/'native_spec076.json').read_text(encoding='utf-8')) if x['mode']==arm)
 marker,state=provision_markers(arm)
 adb('shell','mkdir','-p',DATA);assert adb('shell','readlink','-f',DATA).decode().strip()=='/storage/emulated/0/Documents/BobQA'
 assert file_names(DATA)==set(),'unexpected preexisting synthetic project files'
 f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
 assert file_names(DATA)=={DATA+'/original.txt'} and exact_bytes(DATA+'/original.txt')==b'untouched'
 state[DATA]={DATA+'/original.txt':b'untouched'}
 adb('shell','am','start','-W','-n',ACT);time.sleep(5)
 tap(at(PKG,'Projekt:',contains=True))
 tap(wait(lambda rr:next((n for n in rr.iter('node') if 'documentsui' in n.get('package','') and 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
 tap(wait(lambda rr:next((n for n in rr.iter('node') if 'documentsui' in n.get('package','') and n.get('text','').upper()=='ALLOW'),None)));mark('Projekt: BobQA')
 menu();mark('Włączyć tworzenie programu (test lokalny)?');press('Włącz')
 wait(lambda rr:program_modal_item(rr,'Nowy program rejestru'));rr=root();assert foreground_owner()==PKG and program_modal_item(rr,'Nowy program rejestru') is not None
 (proof/'modal-after-enable.xml').write_bytes(ET.tostring(rr,encoding='utf-8'))
 before=history();goal=open_short(spec);assert history()==before
 press('Przygotuj źródła');mark('Zachować źródła ZIP?');assert history()==before;press('Zachowaj źródła')
 last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=goal);h=history();assert len(h)==len(before)+2 and h[:-2]==before
 row=h[-1];assert row['anchor']['kind']==(computed.KIND if arm=='computed' else 'collection_flow071') and 'program_receipt070' in row
 print('PASS short independently typed real review/prepare/keep, exact fresh receipt/history',flush=True)
 raw,one=export('Bob-wizard-export076-'+arm+'-1.zip',row,marker,state)
 provider=computed if arm=='computed' else legacy;g=provider.source_goal(raw);assert g==spec['goal']
 expected_members=provider.members(spec['goal'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(expected_members) and all(z.read(n)==b for n,b in expected_members.items())
 print('PASS first actual marker-bound SAF new file exact source SHA and independent members',flush=True)
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert history()==h
 second,two=export('Bob-wizard-export076-'+arm+'-2.zip',row,marker,state);assert second==raw
 cancel_export(marker,state,h);menu();choose_program_modal('Wyłącz test');assert history()==h;check_state(state)
 assert adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
 (OUT/'computed-host-proof.json').write_text(json.dumps({'kind':row['anchor']['kind'],'sha256':sha(raw),'bytes':len(raw),'goal':g,'restart_exact':True,'exact_member_sha256':{n:sha(b) for n,b in expected_members.items()},'exports':[one,two],'cancel_unchanged':True,'marker_sha256':sha(next(iter(state['/sdcard/Download'].values()))),'original_unchanged':True},ensure_ascii=False,sort_keys=True),encoding='utf-8')
 print('PASS native '+sys.argv[1]+' review/keep/export/restart, unchanged project; no generated app installed or signed',flush=True)
if __name__=='__main__':run()
