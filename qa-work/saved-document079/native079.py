"""Native synthetic owned guest QA. Real UI/SAF, one source-only Bob build, no model."""
import os,time,re,json,shlex,hashlib,sys,xml.etree.ElementTree as ET
from pathlib import Path
import android_controls as controls
controls.OUT=Path(os.environ["BOB_QA_PROOF"]).resolve(strict=True)
from android_controls import adb,dump,capture,OUT,last_turn,wait_for as proven_wait_for
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobQA';MARK=b'untouched-saved-document079'
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.environ.get('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
assert os.getenv('BOB_QA_SAVED_DOCUMENT079')=='1'
sha=lambda b:hashlib.sha256(b).hexdigest()
def root():return ET.fromstring(dump())
def owner():
 hits=set()
 for line in adb('shell','dumpsys','activity','activities').decode('utf-8','replace').splitlines():
  if 'mResumedActivity:' in line or 'topResumedActivity=' in line:
   m=re.search(r'\bu\d+\s+([A-Za-z0-9._]+)/[^\s}]+',line)
   if m:hits.add(m.group(1))
 return next(iter(hits)) if len(hits)==1 else None
def bounds(n):return tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def matches(r,label,kind=None,visible_only=True,pkg=PKG):
 return [n for n in r.iter('node') if n.get('package')==pkg and (not kind or n.get('class')==kind) and (not visible_only or visible(n)) and (n.get('content-desc')==label or n.get('text')==label or n.get('class')=='android.widget.Button' and n.get('text','').casefold()==label.casefold())]
def one(xs):return xs[0] if len(xs)==1 else None
def wait(pred,timeout=35):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  r=root();n=pred(r)
  if n is not None and n is not False:return n
  time.sleep(.5)
 (OUT/'last-ui.xml').write_text(dump());raise AssertionError('Expected exact UI unavailable')
def tap(n):
 x,y,X,Y=bounds(n);assert x<X and y<Y
 adb('shell','input','tap',str((x+X)//2),str((y+Y)//2));time.sleep(.35)
def title(r):
 n=one([n for n in r.iter('node') if n.get('package')==PKG and n.get('resource-id')=='android:id/alertTitle'])
 return n.get('text') if n is not None else None
def dialog(t):return wait(lambda r: True if owner()==PKG and title(r)==t else None)
def at(label,kind=None,scroll=False):
 def locate(r):return one(matches(r,label,kind)) if owner()==PKG else None
 r=root();n=locate(r)
 if n is not None:return n
 if scroll:
  expected=title(r);assert expected and owner()==PKG
  for direction in (1,-1):
   for j in range(10):
    r=root();assert title(r)==expected and owner()==PKG
    xs=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)]
    if not xs:break
    box=one(xs);assert box is not None
    b=bounds(box);fresh=root();assert title(fresh)==expected and owner()==PKG
    nx=one([n for n in fresh.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)])
    assert nx is not None and bounds(nx)==b
    x,y,X,Y=b;assert Y-y>=120
    a=int(y+.30*(Y-y));z=int(y+.70*(Y-y));adb('shell','input','swipe',str((x+X)//2),str(z if direction==1 else a),str((x+X)//2),str(a if direction==1 else z),'300');time.sleep(.35)
    n=locate(root())
    if n is not None:return n
 return wait(locate)
def press(label,kind=None,scroll=False):
 n=at(label,kind,scroll);r=root();m=one(matches(r,label,kind));assert owner()==PKG and m is not None and bounds(m)==bounds(n) and m.get('enabled')=='true';tap(m)
def edit(label,value):
 assert value.isascii() and all(c.isalnum() or c in ' -' for c in value),value
 kind='android.widget.EditText';n=at(label,kind,True);t=title(root());assert t
 def state(r):
  assert title(r)==t and owner()==PKG
  return {x.get('content-desc'):x.get('text','') for x in r.iter('node') if x.get('package')==PKG and x.get('class')==kind and x.get('content-desc')}
 before=state(root());assert label in before
 tap(n);wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true']) if owner()==PKG and title(r)==t else None)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true' and x.get('text','') in ('',label,'Co program ma robić?')]) if owner()==PKG and title(r)==t else None)
 for i in range(0,len(value),12):
  r=root();assert owner()==PKG and title(r)==t and one([x for x in matches(r,label,kind) if x.get('focused')=='true']) is not None
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.15)
 wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true' and x.get('text')==value]) if owner()==PKG and title(r)==t else None)
 after=state(root());assert after[label]==value
 for k in (before.keys() & after.keys())-{label}:assert before[k]==after[k],k
 # Back only if keyboard actually served, never blindly dismiss the dialog.
 ime=adb('shell','dumpsys','input_method').decode('utf-8','replace')
 if re.search(r'mInputShown=true|mIsInputViewShown=true|mShowRequested=true',ime):
  adb('shell','input','keyevent','4');time.sleep(.4);assert title(root())==t and owner()==PKG
def choose(label,value):
 k='android.widget.Spinner';n=at(label,k,True)
 def selected(r):
  m=one(matches(r,label,k))
  return m if m is not None and any(x.get('text')==value for x in m.iter('node')) else None
 if selected(root()) is not None:return
 tap(n)
 def opt(r):return one([x for x in matches(r,value) if x.get('class') in ('android.widget.CheckedTextView','android.widget.TextView')]) if owner()==PKG else None
 n=wait(opt);fresh=opt(root());assert fresh is not None and bounds(fresh)==bounds(n);tap(fresh)
 wait(lambda r:selected(r) if owner()==PKG else None)
def prefs():
 for _ in range(10):
  try:return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
  except ET.ParseError:time.sleep(.4)
 raise AssertionError('preferences unavailable')
def history():
 e=prefs().find("string[@name='chat_history']");return json.loads(e.text) if e is not None and e.text else []
def media():
 return adb('shell','run-as',PKG,'sh','-c',shlex.quote('if [ -d files/chat-previews ]; then ls -1 files/chat-previews; fi')).decode().splitlines()
def public_files():
 return sorted(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())
def menu():
 press('Narzędzia i ustawienia');press('Tworzenie programu (test lokalny)')
def start():
 adb('shell','am','start','-W','-n',ACT);proven_wait_for(lambda r:True if owner()==PKG and any(n.get('package')==PKG for n in r.iter('node')) else None,timeout=60)
def setup():
 adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(MARK);adb('push',str(f),DATA+'/original.txt');start()
 # Exact initial URI QA hook only. Actual provider grant and selected project.
 press('Projekt: wybierz folder')
 picker=('com.google.android.documentsui','com.android.documentsui')
 n=wait(lambda r:one([n for n in r.iter('node') if n.get('package') in picker and n.get('text','').upper()=='USE THIS FOLDER' and n.get('enabled')=='true' and visible(n)]))
 r=root();assert any(n.get('package') in picker and n.get('text')=='BobQA' for n in r.iter('node'));tap(n)
 n=wait(lambda r:one([n for n in r.iter('node') if n.get('package') in picker and n.get('text','').upper()=='ALLOW' and visible(n)]));tap(n)
 at('Projekt: BobQA · Zmień');menu();dialog('Włączyć tworzenie programu (test lokalny)?');press('Włącz','android.widget.Button');dialog('Tworzenie programu')
import base64,io,zipfile,subprocess
from android_controls import node
LOCK=json.loads((Path(__file__).parent/'fixture-bytes.json').read_bytes())
FILES={k:base64.b64decode(v['base64']) for k,v in LOCK.items() if 'base64'in v}
for k,b in FILES.items():assert len(b)==LOCK[k]['bytes'] and sha(b)==LOCK[k]['sha256']
DOC='SavedDocs079';CSV='SavedCsv079'
PICKERS=('com.google.android.documentsui','com.android.documentsui')
READ_TAG='BobSavedDoc079QA'
def opens():
 log=adb('logcat','-d','-s',READ_TAG+':I','*:S').decode('utf-8','replace')
 return sum(1 for line in log.splitlines() if re.search(r'\bCONTENT_OPEN\s*$',line))
def scratch_exists():
 return adb('shell','run-as',PKG,'sh','-c',shlex.quote('if [ -e cache/bob-saved-document079 ]; then echo yes; else echo no; fi')).strip()==b'yes'
def source_files():
 return {n:sha(adb('exec-out','cat',DATA+'/'+n)) for n in FILES}
def body_exact(title,expected):
 dialog(title);r=root()
 # UIAutomator exposes the actual text in a single TextView; no fuzzy result acceptance.
 assert one([n for n in r.iter('node') if n.get('package')==PKG and n.get('text')==expected]) is not None
def no_changes(h,m,p):
 assert history()==h and media()==m and public_files()==p and source_files()=={k:sha(v) for k,v in FILES.items()}
 assert adb('exec-out','cat',DATA+'/original.txt')==MARK
# Exact stable picker rows; no hidden URI grants, fallback search, or guessed gestures.
def pick_snapshot():
 r=root();o=owner();assert o in PICKERS;return r,o
def picker_nodes(r,o):return [n for n in r.iter('node') if n.get('package')==o and visible(n)]
def select_stable(get):
 r,o=pick_snapshot();a=get(r,o);assert a is not None and a.get('enabled')=='true'
 q,u=pick_snapshot();b=get(q,u);assert u==o and b is not None and bounds(a)==bounds(b);tap(b)
def by_text(r,o,label,ids=()):
 return one([n for n in picker_nodes(r,o) if n.get('text')==label and (not ids or n.get('resource-id') in ids) and n.get('enabled')=='true'])
def breadcrumb(r,o):
 return [n.get('text') for n in picker_nodes(r,o) if n.get('resource-id')==o+':id/breadcrumb_text']
def header(r,o,label):
 return one([n for n in picker_nodes(r,o) if n.get('resource-id')==o+':id/header_title' and n.get('text')==label]) is not None
def in_owned(r,o):
 c=breadcrumb(r,o);return len(c)==3 and c[0] in ('Internal storage','sdk_gphone64_x86_64','Pixel 2') and c[1:]==['Documents','BobQA'] and header(r,o,'Files in BobQA')
def title_node(r,o,label):
 return by_text(r,o,label,('android:id/title',o+':id/title'))
def picker_target(name):
 assert adb('exec-out','cat',DATA+'/'+name)==FILES[name]
 wait(lambda r: True if owner() in PICKERS else None)
 r,o=pick_snapshot()
 if not in_owned(r,o):
  # Existing known picker directory is usable only with exact observed path.
  c=breadcrumb(r,o)
  if len(c)==2 and c[0] in ('Internal storage','sdk_gphone64_x86_64','Pixel 2') and c[1]=='Documents' and header(r,o,'Files in Documents'):
   select_stable(lambda r,o:title_node(r,o,'BobQA'))
  else:
   select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('content-desc') in ('Show roots','Open navigation drawer')]))
   select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('text') in ('Internal storage','sdk_gphone64_x86_64','Pixel 2') and n.get('resource-id','').endswith(('/root_title','/title','/root_name')) and n.get('enabled')=='true']))
   wait(lambda r:True if owner() in PICKERS and len(breadcrumb(r,owner()))==1 else None)
   select_stable(lambda r,o:title_node(r,o,'Documents') if len(breadcrumb(r,o))==1 and breadcrumb(r,o)[0] in ('Internal storage','sdk_gphone64_x86_64','Pixel 2') else None)
   wait(lambda r:True if owner() in PICKERS and header(r,owner(),'Files in Documents') else None)
   select_stable(lambda r,o:title_node(r,o,'BobQA') if len(breadcrumb(r,o))==2 and breadcrumb(r,o)[1]=='Documents' else None)
 wait(lambda r:True if owner() in PICKERS and in_owned(r,owner()) else None)
 # Use list mode only if actually offered; no scrolling if exact title already visible.
 r,o=pick_snapshot()
 if title_node(r,o,name) is None:
  mode=one([n for n in picker_nodes(r,o) if n.get('content-desc')=='List view'])
  if mode is not None:select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('content-desc')=='List view']))
 for direction in (1,-1):
  for _ in range(6):
   r,o=pick_snapshot();assert in_owned(r,o)
   if title_node(r,o,name) is not None:
    select_stable(lambda r,o:title_node(r,o,name) if in_owned(r,o) else None);return
   grid=one([n for n in picker_nodes(r,o) if n.get('resource-id')==o+':id/dir_list' and n.get('scrollable')=='true'])
   if grid is None:break
   a,b,c,d=bounds(grid);q,u=pick_snapshot();fresh=one([n for n in picker_nodes(q,u) if n.get('resource-id')==u+':id/dir_list' and n.get('scrollable')=='true']);assert u==o and in_owned(q,u) and fresh is not None and bounds(fresh)==(a,b,c,d)
   lo=b+(d-b)//4;hi=d-(d-b)//4;assert d-b>100
   adb('shell','input','swipe',str((a+c)//2),str(hi if direction==1 else lo),str((a+c)//2),str(lo if direction==1 else hi),'400')
   time.sleep(.5)
 raise AssertionError('owned BobQA exact picker file absent')
def picker(slot,name=None):
 dialog('Uruchom lokalnie (bez APK)')
 r=root();n=one([x for x in r.iter('node') if x.get('package')==PKG and visible(x) and x.get('text','').startswith(slot+' (')])
 assert n is not None;label=n.get('text');press(label)
 wait(lambda r:True if owner() in PICKERS else None)
 if name is None:
  adb('shell','input','keyevent','4');wait(lambda r:True if owner()==PKG and title(r) is None else None);return
 picker_target(name);dialog('Uruchom lokalnie (bez APK)')
 r=root();assert one([x for x in r.iter('node') if x.get('package')==PKG and x.get('text','').startswith(slot+' (') and x.get('text','').endswith(' — '+name)]) is not None
def open_saved(label):
 wait(lambda r:True if owner()==PKG and title(r) is None else None)
 r=root();nodes=[n for n in r.iter('node') if n.get('package')==PKG and n.get('text','').startswith('Zachowałem zweryfikowane źródła programu Android (ZIP). '+label+'.')]
 assert len(nodes)==1,'exact saved source row missing'
 # Nearest unique common ancestor only; no guessed old row button.
 parents={c:p for p in r.iter() for c in p};cur=nodes[0];hit=None
 while cur in parents:
  cur=parents[cur]
  options=[n for n in cur.iter('node') if n.get('package')==PKG and visible(n) and n.get('text','').casefold()=='uruchom lokalnie (bez apk)']
  if options:
   assert len(options)==1;hit=options[0];break
 assert hit is not None and hit.get('enabled')=='true';tap(hit);dialog('Uruchom lokalnie (bez APK)')
def keep_graph(label,goal,nodes_out):
 press('Pokaż plan','android.widget.Button');dialog('Sprawdź plan programu')
 h=history();m=media();p=public_files();assert not scratch_exists()
 press('Przygotuj źródła','android.widget.Button');dialog('Zachować źródła ZIP?');no_changes(h,m,p)
 press('Zachowaj źródła','android.widget.Button');last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=goal)
 now=history();assert len(now)==len(h)+2;row=now[-1];a=row['anchor'];name=row['archive']
 assert a['kind']=='document_flow070' and a['build_state']=='source_ready' and name==a['source_sha']+'.zip' and 'program_receipt070'in row
 b=adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+name);assert sha(b)==a['source_sha'] and set(media())-set(m)=={name}
 import program_backend071 as backend
 assert backend.valid_archive(b,a);g=backend.source_goal(b);assert g==nodes_out
 assert public_files()==p and source_files()=={k:sha(v) for k,v in FILES.items()}
 return {'sha':sha(b),'bytes':len(b),'goal':g,'row':row}
def draft_docs():
 if title(root())!='Tworzenie programu':menu()
 press('Nowy program dokumentów');dialog('Cel programu dokumentów offline');edit('Cel programu dokumentów','Czytaj dwa lokalne raporty');press('Ustaw pola i kroki','android.widget.Button')
 dialog('Pola i kroki dokumentów (bez kodu)');edit('Nazwa programu dokumentów',DOC);edit('Nazwa dokumentu 1','Dziennik');choose('Format dokumentu 1','DOCX')
 press('Dodaj dokument',scroll=True);edit('Nazwa dokumentu 2','Trasa');choose('Format dokumentu 2','TXT')
 for i,(name,ref) in enumerate([('Tresc','f1 · dokument 1'),('Droga','f2 · dokument 2')],1):
  press('Dodaj wynik',scroll=True);edit('Nazwa wyniku '+str(i),name);choose('Źródło wyniku '+str(i),ref)
 return keep_graph(DOC,'Czytaj dwa lokalne raporty',{'platform':'android','network':'none','title':DOC,'nodes':[{'id':'f1','op':'file','format':'docx','label':'Dziennik'},{'id':'f2','op':'file','format':'text','label':'Trasa'}],'outputs':[{'ref':'f1','label':'Tresc','export':'none'},{'ref':'f2','label':'Droga','export':'none'}]})
def draft_csv():
 if title(root())!='Tworzenie programu':menu()
 dialog('Tworzenie programu');press('Nowy program dokumentów');dialog('Cel programu dokumentów offline');edit('Cel programu dokumentów','Policz rekordy lokalnego CSV');press('Ustaw pola i kroki','android.widget.Button')
 dialog('Pola i kroki dokumentów (bez kodu)');edit('Nazwa programu dokumentów',CSV);edit('Nazwa dokumentu 1','Ladunki');choose('Format dokumentu 1','CSV');choose('Separator CSV 1','Przecinek')
 press('Dodaj krok',scroll=True);choose('Działanie kroku 1','Policz pozycje');choose('Źródło kroku 1','f1 · dokument 1')
 press('Dodaj wynik',scroll=True);edit('Nazwa wyniku 1','Liczba');choose('Źródło wyniku 1','r1 · krok 1')
 return keep_graph(CSV,'Policz rekordy lokalnego CSV',{'platform':'android','network':'none','title':CSV,'nodes':[{'id':'f1','op':'file','format':'csv','separator':'comma','label':'Ladunki'},{'id':'r1','op':'count','input':'f1'}],'outputs':[{'ref':'r1','label':'Liczba','export':'none'}]})
def expected_result(inputs,outputs):
 s='Odczyt lokalny; nie jest to APK. Nie zapisywałem zmian w plikach wejściowych. SHA dotyczy odczytanej kopii. Wynik nie zostanie zapisany.\n'
 for name in inputs:s+='\nWejście '+name+' — '+str(len(FILES[name]))+' B; SHA-256 '+sha(FILES[name])+'\n'
 for label,value in outputs:s+='\n'+label+':\n'+value+'\n'
 return s
def seed():
 for n in ('notes.docx','route.txt','loads.csv','xxe.docx','malformed.docx','invalid.txt'):
  b=FILES[n];p=Path(os.environ['BOB_QA_INPUTS'])/n;p.write_bytes(b);adb('push',str(p),DATA+'/'+n);assert adb('exec-out','cat',DATA+'/'+n)==b
 # Keep only actually visible/picker-relevant synthetic inputs in inventory.
 for n in list(FILES):
  if n not in ('notes.docx','route.txt','loads.csv','xxe.docx','malformed.docx','invalid.txt'):del FILES[n]
 # Large legitimate source creates longer actual owned scratch lifetime; no manufactured cache.
 large=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(FILES['notes.docx'])) as src,zipfile.ZipFile(large,'w',zipfile.ZIP_STORED) as out:
  for name in src.namelist():out.writestr(name,src.read(name))
  out.writestr('word/media/padding.bin',b'Q'*(14*1024*1024))
 FILES['large.docx']=large.getvalue();p=Path(os.environ['BOB_QA_INPUTS'])/'large.docx';p.write_bytes(FILES['large.docx']);adb('push',str(p),DATA+'/large.docx')
 assert adb('exec-out','cat',DATA+'/large.docx')==FILES['large.docx']
def death_probe(h,m,p):
 # Only actual product-created scratch qualifies. Never seed the owned marker/temp.
 assert not scratch_exists();open_saved(DOC);picker('Dziennik','large.docx');picker('Trasa','route.txt');assert not scratch_exists()
 oldpid=adb('shell','pidof',PKG).strip();assert re.fullmatch(rb'[0-9]+',oldpid)
 # Unrelated synthetic cache, exact content must survive.
 adb('shell','run-as',PKG,'sh','-c',shlex.quote('test ! -e cache/bob-unrelated079 && printf unrelated-synthetic079 > cache/bob-unrelated079'))
 proofscript='''set -eu
i=0
while [ "$i" -lt 400 ]; do
 if run-as pl.localagent.ai.bob test -f cache/bob-saved-document079/docx.tmp && run-as pl.localagent.ai.bob test -f cache/bob-saved-document079/owner.marker; then
  printf 'OBSERVED_PRODUCT_CREATED_SCRATCH\n'
  am force-stop pl.localagent.ai.bob
  if run-as pl.localagent.ai.bob test -f cache/bob-saved-document079/docx.tmp && run-as pl.localagent.ai.bob test -f cache/bob-saved-document079/owner.marker; then echo LEFTOVER_AFTER_ACTUAL_STOP; exit 0; fi
  echo 'HOLD scratch disappeared before force-stop';exit 2
 fi
 i=$((i+1));sleep 0.05
done
echo 'HOLD actual product scratch never observed';exit 3
'''
 monitor=subprocess.Popen(['adb','-s','emulator-5554','shell',proofscript],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:
  press('Przetwórz','android.widget.Button');stdout,stderr=monitor.communicate(timeout=50)
  (OUT/'death-boundary.txt').write_bytes(stdout+stderr);assert monitor.returncode==0 and b'OBSERVED_PRODUCT_CREATED_SCRATCH' in stdout and b'LEFTOVER_AFTER_ACTUAL_STOP' in stdout
 finally:
  if monitor.poll() is None:monitor.kill();monitor.communicate(timeout=5)
 for _ in range(10):
  stopped=subprocess.run(['adb','-s','emulator-5554','shell','pidof',PKG],capture_output=True,timeout=10)
  if stopped.returncode!=0 and not stopped.stdout.strip():break
  time.sleep(.2)
 assert stopped.returncode!=0 and not stopped.stdout.strip()
 assert scratch_exists();marker=adb('exec-out','run-as',PKG,'cat','cache/bob-saved-document079/owner.marker');assert marker==b'Bob saved-document read-only scratch 079\n'
 start();wait(lambda r:True if owner()==PKG and not scratch_exists() else None)
 assert adb('exec-out','run-as',PKG,'cat','cache/bob-unrelated079')==b'unrelated-synthetic079'
 adb('shell','run-as',PKG,'rm','cache/bob-unrelated079')
 no_changes(h,m,p);assert title(root()) is None
 print('PASS actual product-owned scratch observed, real process force-stop leftover, next startup exact cleanup; unrelated intact',flush=True)
def main():
 setup();seed();assert not scratch_exists();adb('logcat','-c');b=draft_csv()
 h,m,p=history(),media(),public_files();assert opens()==0
 open_saved(CSV);picker('Ladunki','loads.csv');assert opens()==0 and not scratch_exists()
 press('Przetwórz','android.widget.Button');body_exact('Wynik lokalny (bez zapisu)',expected_result(['loads.csv'],[('Liczba','3')]))
 assert opens()==1;press('Zamknij','android.widget.Button');no_changes(h,m,p)
 print('PASS actual CSV exact selected bytes SHA and count; no preconfirm read',flush=True)
 a=draft_docs()
 h,m,p=history(),media(),public_files();baseline_opens=opens();assert baseline_opens==1
 # Cancel actual picker, no content open.
 open_saved(DOC);picker('Dziennik',None);assert opens()==baseline_opens and not scratch_exists();no_changes(h,m,p)
 # Selected URI metadata only, then background stale; no auto-run or retained result.
 open_saved(DOC);picker('Dziennik','notes.docx');picker('Trasa','route.txt');assert opens()==baseline_opens and not scratch_exists()
 adb('shell','input','keyevent','3');wait(lambda r:True if owner()!=PKG else None);start();assert title(root()) is None and opens()==baseline_opens;no_changes(h,m,p)
 # Fresh foreground run.
 open_saved(DOC);picker('Dziennik','notes.docx');picker('Trasa','route.txt');assert opens()==baseline_opens and not scratch_exists()
 press('Przetwórz','android.widget.Button')
 body_exact('Wynik lokalny (bez zapisu)',expected_result(['notes.docx','route.txt'],[('Tresc','Kontrola 873\nżuraw gotowy\nKontrola 992\nprzerwa\n'),('Droga','Północ\nKontrola 77\nPołudnie\n')]))
 assert opens()==baseline_opens+2 and not scratch_exists();press('Zamknij','android.widget.Button');no_changes(h,m,p)
 print('PASS actual DOCX+UTF8 exact preview/input SHA, no content opens before confirm',flush=True)
 # Malformed and DTD/XXE, no outcome, no scratch remainder.
 for name in ('malformed.docx','xxe.docx'):
  before=opens();open_saved(DOC);picker('Dziennik',name);picker('Trasa','route.txt');assert opens()==before
  press('Przetwórz','android.widget.Button');wait(lambda r:True if owner()==PKG and title(r) is None and any(n.get('package')==PKG and 'Nie potwierdziłem lokalnego odczytu.' in n.get('text','') for n in r.iter('node')) else None)
  assert opens()==before+1 and not scratch_exists();no_changes(h,m,p)
 # Same owner restart and explicit fresh selection; death test conditional, never fabricated.
 adb('shell','am','force-stop',PKG);start();no_changes(h,m,p);death_probe(h,m,p)
 # Explicit project switch using actual picker. Re-render/restart same original history and assert prior source blocked for new owner.
 adb('shell','mkdir','-p','/sdcard/Documents/BobOther079')
 before=opens();press('Projekt: BobQA · Zmień');wait(lambda r:True if owner() in PICKERS else None)
 r,o=pick_snapshot()
 assert in_owned(r,o) # prior verified initial project-picker URI hook
 select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('resource-id')==o+':id/breadcrumb_text' and n.get('text')=='Documents']))
 wait(lambda r:True if owner() in PICKERS and header(r,owner(),'Files in Documents') else None)
 select_stable(lambda r,o:title_node(r,o,'BobOther079') if len(breadcrumb(r,o))==2 and breadcrumb(r,o)[1]=='Documents' else None)
 wait(lambda r:True if owner() in PICKERS and header(r,owner(),'Files in BobOther079') and breadcrumb(r,owner())[-1]=='BobOther079' else None)
 select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('text','').upper()=='USE THIS FOLDER' and n.get('enabled')=='true']))
 select_stable(lambda r,o:one([n for n in picker_nodes(r,o) if n.get('text','').upper()=='ALLOW' and n.get('enabled')=='true']))
 at('Projekt: BobOther079 · Zmień');assert history()==h
 # Existing view may have stale button until render; explicit old button must HOLD.
 old=matches(root(),'Uruchom lokalnie (bez APK)','android.widget.Button')
 if len(old)==1:
  press('Uruchom lokalnie (bez APK)','android.widget.Button');time.sleep(.5);assert title(root()) is None and opens()==before
 adb('shell','am','force-stop',PKG);start();at('Projekt: BobOther079 · Zmień');assert history()==h and opens()==before
 assert not matches(root(),'Uruchom lokalnie (bez APK)','android.widget.Button',False) and not scratch_exists()
 print('PASS same history/source retained under foreign owner, no runtime control after native restart',flush=True)
 # Explicit clear history means old source receipt/control cannot be reopened; no content opens.
 before=opens();press('Narzędzia i ustawienia');press('Wyczyść historię rozmowy');dialog('Wyczyścić rozmowę?');press('Wyczyść','android.widget.Button');wait(lambda r:True if owner()==PKG and title(r) is None else None)
 assert history()==[] and not matches(root(),'Uruchom lokalnie (bez APK)','android.widget.Button') and opens()==before and not scratch_exists()
 assert source_files()=={k:sha(v) for k,v in FILES.items()} and adb('exec-out','cat',DATA+'/original.txt')==MARK
 (OUT/'saved-document079-summary.txt').write_text(json.dumps({'status':'PASS_ACTUAL_SAVED_DOCUMENT079','source_receipts':[x['sha'] for x in (a,b)],'docx_utf8_exact':True,'csv_exact':True,'zero_content_open_before_explicit':True,'background_and_picker_cancel_held':True,'malformed_xxe_held':True,'actual_process_death_owned_scratch_cleanup':True,'history_clear_held':True,'source_inputs_unchanged':True,'no_model_or_apk_generation':True,'foreign_owner_held':True},sort_keys=True)+'\n')
 print('PASS actual saved-document runtime synthetic native and foreign owner held',flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  try:(OUT/'last-ui.xml').write_text(dump())
  except Exception:pass
  raise
