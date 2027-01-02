"""Exact generated-app UI/SAF test on owned disposable x86 Android only."""
import hashlib,json,os,re,shlex,subprocess,sys,time,xml.etree.ElementTree as ET
from pathlib import Path
from focused_input075 import nodes as observed_fields, safe_enter, Hold
H=Path(__file__).resolve().parent;proof=Path(sys.argv[1]).resolve(strict=True);apps=Path(sys.argv[2]).resolve(strict=True);serial=os.environ['ANDROID_SERIAL'];assert serial=='emulator-5554' and os.environ.get('BOB_COMPUTED075_DISPOSABLE')=='1';sha=lambda b:hashlib.sha256(b).hexdigest()
def adb(*a,timeout=40):return subprocess.check_output(['adb','-s',serial,*a],timeout=timeout)
assert adb('get-serialno').strip()==serial.encode() and adb('emu','avd','name').replace(b'\r',b'').strip()==b'bobcomputed075qa\nOK' and adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
DIR='/sdcard/Documents';assert adb('shell','mkdir','-p',DIR)==b''
def root():
 adb('shell','uiautomator','dump','/sdcard/bobcomputed075-ui.xml');return ET.fromstring(adb('exec-out','cat','/sdcard/bobcomputed075-ui.xml'))
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def current():return {n.get('package','') for n in root().iter('node') if visible(n)}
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
 b=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and visible(n)];assert len(b)==1,'exact owned scroll view';x,y,x2,y2=bounds(b[0]);v=int(y+(y2-y)*.25);w=int(y+(y2-y)*.75);adb('shell','input','swipe',str((x+x2)//2),str(w if direction==1 else v),str((x+x2)//2),str(v if direction==1 else w),'300');time.sleep(.35)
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
def listfiles():return sorted(adb('shell','find',DIR,'-maxdepth','1','-type','f').decode().splitlines())
def open_picker(pkg,o):tap(at(pkg,'Zapisz '+o['label']+' ('+o['export'].upper()+')','android.widget.Button'))
progress=[]
def record(row):
 progress.append(row);(proof/'export-progress.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8');print('SYNTHETIC_EXPORT_RECEIPT',json.dumps(row,ensure_ascii=False,sort_keys=True),flush=True)
def wait_file(path,expected,timeout=45):
 # Exact file identity and bytes, independently of status viewport.
 assert path.startswith(DIR+'/Bob-QA075-');deadline=time.monotonic()+timeout;last={'exists':False,'bytes':None,'sha256':None}
 while time.monotonic()<deadline:
  if path in listfiles():
   actual=adb('exec-out','cat',path);last={'exists':True,'bytes':len(actual),'sha256':sha(actual)}
   if actual==expected:
    record({'phase':'exact_file_bytes','name':path.rsplit('/',1)[1],**last,'expected_sha256':sha(expected),'exact':True});return actual
  time.sleep(.5)
 record({'phase':'file_verification_failed','name':path.rsplit('/',1)[1],**last,'expected_sha256':sha(expected),'expected_bytes':len(expected),'exact':False});(proof/'last-ui.xml').write_bytes(ET.tostring(root(),encoding='utf-8'));raise AssertionError('Fresh selected file missing or differs')
def require_status(pkg,label):
 # Owner-specific scroll first towards top, then bottom; no conjectured status.
 rr=root();node=find(rr,pkg,label)
 if node is not None:return node
 for direction in (-1,1):
  for _ in range(10):
   rr=root();assert any(n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and visible(n) for n in rr.iter('node')),'exact app not foreground for status';scroll(rr,pkg,direction);rr=root();node=find(rr,pkg,label)
   if node is not None:return node
 return wait(lambda rr:find(rr,pkg,label),timeout=15)
def fresh_export(pkg,o,name,expected):
 path=DIR+'/'+name;assert path not in listfiles();open_picker(pkg,o);picker_name(name);actual=wait_file(path,expected)
 require_status(pkg,'Nowy lokalny plik zapisany i odczytany kontrolnie.');assert adb('exec-out','cat',path)==actual==expected
 record({'phase':'status_visible_after_exact_file','name':name,'sha256':sha(actual),'bytes':len(actual),'exact':True})
 return {'name':name,'sha256':sha(actual),'bytes':len(actual)}
def cancel(pkg,o):
 before=listfiles();open_picker(pkg,o);documents()
 for _ in range(4):
  pkgs=current()
  if pkg in pkgs and not any('documentsui' in p for p in pkgs):break
  assert any('documentsui' in p for p in pkgs),pkgs;adb('shell','input','keyevent','4');time.sleep(.5)
 else:raise AssertionError('cancel did not return')
 at(pkg,'Oblicz widoki','android.widget.Button');assert listfiles()==before
h=json.loads((proof/'host-proof.json').read_bytes());assert h['status']=='PASS_EXACT_FIXED_SOURCE_TEST_APK_BUILD';rows=[]
assert len(h['cases'])==2 and h['cases'][1]['case']==2
for i,r in [(2,h['cases'][1])]:
 f=json.loads((H/f'fixture{i}.json').read_bytes());g=f['goal'];test=f['runtime_fixture'];pkg=r['package'];empty={prefix+f['label']:('RRRR-MM-DD' if f['type']=='data' else f['label']) for prefix,fields in (('Wpis: ',g['fields']),('Filtr: ',g['parameters'])) for f in fields};state=dict(empty);activity=pkg+'/pl.bob.collection.CollectionActivity';apk=apps/f'app{i}.apk';assert sha(apk.read_bytes())==r['apk_sha'] and r['permissions']==[] and r['disposable_test_cert_only'];assert not adb('shell','pm','list','packages',pkg).strip();installed=False
 try:
  adb('install',str(apk),timeout=120);installed=True
  paths=adb('shell','pm','path',pkg).decode().splitlines();assert len(paths)==1 and paths[0].startswith('package:');installed_sha=sha(adb('exec-out','cat',paths[0][8:]));assert installed_sha==r['apk_sha']
  adb('shell','am','start','-W','-n',activity);at(pkg,'Liczba zapisanych wpisów: 0',contains=True)
  for c in g['computed']:
   at(pkg,'Wyliczane automatycznie: '+c['label']);assert not any(n.get('package')==pkg and n.get('class')=='android.widget.EditText' and n.get('content-desc')=='Wpis: '+c['label'] for n in root().iter('node'))
  for j,row in enumerate(test['rows'],1):
   for field,v in zip(g['fields'],row):enter(pkg,'Wpis: '+field['label'],v,empty,state)
   tap(at(pkg,'Dodaj wpis','android.widget.Button'));at(pkg,'Liczba zapisanych wpisów: '+str(j),contains=True)
   for field in g['fields']:state['Wpis: '+field['label']]=empty['Wpis: '+field['label']]
  # Native input fixture: valid lexical numbers but invalid computed result.
  bad=['X','999999999999','999999999999'] if i==1 else ['X','0','30','10']
  for field,v in zip(g['fields'],bad):enter(pkg,'Wpis: '+field['label'],v,empty,state)
  tap(at(pkg,'Dodaj wpis','android.widget.Button'));at(pkg,'Nie potwierdziłem operacji.',contains=True)
  def restart():
   adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',activity);at(pkg,'Liczba zapisanych wpisów: '+str(len(test['rows'])),contains=True);state.clear();state.update(empty)
  def query():
   for p in g['parameters']:enter(pkg,'Filtr: '+p['label'],test['params'][p['id']],empty,state)
   tap(at(pkg,'Oblicz widoki','android.widget.Button'));at(pkg,'Widoki obliczone z '+str(len(test['rows']))+' zapisanych wpisów.',contains=True)
   obs=[]
   for o,expected in zip(g['outputs'],test['expected']):n=at(pkg,o['label']+':\n'+expected['preview']);obs.append(n.get('text'));assert obs[-1]==o['label']+':\n'+expected['preview']
   return obs
  restart();first=query();restart();second=query();assert first==second
  export=[]
  for j,(o,e) in enumerate(zip(g['outputs'],test['expected']),1):export.append(fresh_export(pkg,o,f'Bob-QA075-{i}-{j}.{o["export"]}',e['export'].encode('utf-8')))
  # Existing synthetic result remains byte-identical across cancellation, no extra files.
  cancel(pkg,g['outputs'][0]);assert all(sha(adb('exec-out','cat',DIR+'/'+e['name']))==e['sha256'] for e in export)
  # Deliberate same-name test applies only to our disposable synthetic CSV.
  # If DocumentsUI passes an existing nonempty target, require app refusal and
  # exact original bytes; otherwise new empty distinct document is a provider
  # behavior, not proof the app's nonempty-target branch was exercised.
  before=listfiles();o=g['outputs'][0];same=export[0]['name'];open_picker(pkg,o);picker_name(same)
  def replacement_or_result(rr):
   replace=next((n for n in rr.iter('node') if 'documentsui' in n.get('package','') and n.get('text','').casefold() in ('replace','zastąp') and visible(n)),None)
   if replace is not None:return ('replace',replace)
   if any(n.get('package')==pkg and visible(n) for n in rr.iter('node')) and not any('documentsui' in n.get('package','') and visible(n) for n in rr.iter('node')):return ('generated',None)
  route,replace=wait(replacement_or_result,timeout=30)
  if route=='replace':
   # Explicit synthetic QA approval of picker replacement; the app must not
   # write the existing nonempty file. A provider truncation is a genuine fail.
   tap(replace);require_status(pkg,'Nie potwierdziłem operacji. Nie nadpisuję niepotwierdzonych danych.');assert listfiles()==before;mode='existing_target_returned_and_refused'
  else:
   deadline=time.monotonic()+45;added=set()
   while time.monotonic()<deadline:
    added=set(listfiles())-set(before)
    if added:break
    time.sleep(.5)
   assert len(added)==1 and DIR+'/'+same not in added;new=next(iter(added));expected=test['expected'][0]['export'].encode();actual=wait_file(new,expected);require_status(pkg,'Nowy lokalny plik zapisany i odczytany kontrolnie.');assert adb('exec-out','cat',new)==actual==expected;mode='new_empty_distinct_document'
  assert all(sha(adb('exec-out','cat',DIR+'/'+e['name']))==e['sha256'] for e in export)
  (proof/f'app{i}-ui.xml').write_bytes(ET.tostring(root(),encoding='utf-8'))
  rows.append({'case':i,'package':pkg,'actual_installed_apk_sha256':installed_sha,'invalid_row_held':True,'restart_count':len(test['rows']),'exact_ui_results':second,'exports':export,'cancel_preserved_files':True,'existing_mode':mode,'existing_original_preserved':True,'private_raw_storage_directly_read':False})
 finally:
  if installed:adb('uninstall',pkg,timeout=60);assert not adb('shell','pm','list','packages',pkg).strip()
 assert rows[-1]['package']==pkg;rows[-1]['uninstalled']=True
(proof/'native-proof.json').write_text(json.dumps({'status':'PASS_ACTUAL_X86_API35_COMPUTED_RECORDS_APP2_FOCUSED_UI_RESTART_SAF','cases':rows,'input_receipts':len(input_progress),'phone_compilation':False,'model_inference':False,'physical_S25':False},ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8');print('PASS actual generated blind app2, exact rendered results after process restart and explicit local SAF exports; uninstall',flush=True)
