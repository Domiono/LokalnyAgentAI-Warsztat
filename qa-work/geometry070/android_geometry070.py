"""Actual disposable Bob emulator visual forms and SAF; no private data/model."""
import json,os,re,shlex,time,hashlib,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,OUT
from geometry_ui_cases070 import CASES
from geometry_ui_verify070 import verify
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobGeometryQA'
def tree():return ET.fromstring(dump())
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def matches(n,label,kind=None):
 return visible(n) and (kind is None or n.get('class')==kind) and (n.get('content-desc')==label or n.get('text','').casefold()==label.casefold())
def find(r,label,kind=None,part=None):
 if part:
  # Select only a row proven by its direct child label, never guess which repeated field.
  rows=[q for q in r.iter('node') if any(x.get('text')==part for x in q.findall('node'))]
  rows=[q for q in rows if any(matches(x,label,kind) for x in q.iter('node'))]
  if len(rows)!=1:return None
  r=rows[0]
 found=[q for q in r.iter('node') if matches(q,label,kind)]
 if len(found)==1:return found[0]
 return None
def locate(label,kind=None,part=None,scroll=False):
 def check():return find(tree(),label,kind,part)
 n=check()
 if n is not None:return n
 if scroll:
  for direction in (-1,1):
   for j in range(18):
    r=tree();boxes=[x for x in r.iter('node') if x.get('class')=='android.widget.ScrollView' and visible(x)]
    if not boxes:break
    b=max(boxes,key=lambda n:bounds(n)[3]-bounds(n)[1]);x,y,x2,y2=bounds(b);m=(x+x2)//2;a=int(y+(y2-y)*.2);c=int(y+(y2-y)*.8)
    adb('shell','input','swipe',str(m),str(c if direction==1 else a),str(m),str(a if direction==1 else c),'350');time.sleep(.4)
    n=check()
    if n is not None:return n
 return wait_for(lambda r:find(r,label,kind,part),timeout=20)
def button(label,scroll=False):return locate(label,'android.widget.Button',scroll=scroll)
def enter(label,value,part=None):
 kind='android.widget.EditText';n=locate(label,kind,part,True);assert n.get('enabled')=='true'
 if n.get('text')==str(value):return
 tap(n);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 adb('shell','input','text',shlex.quote(str(value)));time.sleep(.3)
 # Close keyboard first then confirm exact row/field actually changed.
 adb('shell','input','keyevent','4');time.sleep(.4)
 assert locate(label,kind,part,True).get('text')==str(value),(label,value)
def pick(label,choice,part=None):
 kind='android.widget.Spinner';n=locate(label,kind,part,True)
 tap(n);tap(wait_for(lambda r:next((q for q in r.iter('node') if q.get('text')==choice and visible(q)),None)))
 n=locate(label,kind,part,True);assert any(x.get('text')==choice for x in n.iter('node')),(label,choice)
# Read-only probe of disposable QA app by direct run-as test commands.
# No quoted compound remote shell command. Only status 0/1 with no diagnostic
# proves a Boolean file predicate; all other responses fail closed.
PREF_PATH='shared_prefs/private_agent.xml'
PREF_ABSENT=b'BOB_QA_PREFS_ABSENT'
def diagnostic(label,raw):
 # Synthetic QA only; no full preferences payload or arbitrary credentials.
 print(label, 'bytes='+str(len(raw)), 'sha256='+hashlib.sha256(raw).hexdigest(),
       'prefix_hex='+raw[:16].hex(),flush=True)
def probe_result(r):
 if r.returncode not in (0,1) or r.stdout!=b'' or r.stderr!=b'':
  diagnostic('run-as test stdout',r.stdout);diagnostic('run-as test stderr',r.stderr)
  raise AssertionError('run-as test not a confirmed Boolean; status='+str(r.returncode))
 return r.returncode==0
def probe(flag,path):
 assert flag in ('-e','-L','-d','-r','-x','-f') and path in ('.','shared_prefs',PREF_PATH)
 r=subprocess.run(['adb','shell','run-as',PKG,'test',flag,path],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
 return probe_result(r)
def decode_prefs(raw,allow_absent=False):
 if raw==PREF_ABSENT:
  assert allow_absent,'preferences unexpectedly absent after persisted choice'
  return [],None
 try:
  root=ET.fromstring(raw);assert root.tag=='map'
  for key in ('chat_history','local_geometry_pilot_opt_in070'):assert len(root.findall("*[@name='"+key+"']"))<=1
  h=root.find("string[@name='chat_history']")
  data=[] if h is None else json.loads(h.text);assert isinstance(data,list)
 except (ET.ParseError,AssertionError,ValueError,TypeError):
  diagnostic('malformed synthetic prefs',raw);raise
 return data,root
def prefs(allow_absent=False):
 uid=adb('exec-out','run-as',PKG,'id','-u').strip()
 assert uid.isdigit() and int(uid)>=10000,'run-as debug app identity required'
 assert probe('-d','.') and not probe('-f','.') and probe('-r','.') and probe('-x','.'),'debug app private directory/Boolean probe unconfirmed'
 if probe('-e','shared_prefs') or probe('-L','shared_prefs'):
  assert probe('-d','shared_prefs') and not probe('-L','shared_prefs') and probe('-r','shared_prefs') and probe('-x','shared_prefs'),'invalid prefs directory'
 if not probe('-e',PREF_PATH) and not probe('-L',PREF_PATH):
  return decode_prefs(PREF_ABSENT,allow_absent)
 assert probe('-f',PREF_PATH) and not probe('-L',PREF_PATH) and probe('-r',PREF_PATH),'prefs not regular readable file'
 r=subprocess.run(['adb','exec-out','run-as',PKG,'cat',PREF_PATH],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
 if r.returncode!=0 or r.stderr:
  diagnostic('run-as cat stdout',r.stdout);diagnostic('run-as cat stderr',r.stderr)
  raise AssertionError('prefs read failed')
 # Sentinel can only originate from the verified missing-file branch above;
 # a file containing these bytes is malformed, never absence.
 assert r.stdout!=PREF_ABSENT
 return decode_prefs(r.stdout,False)
def menu():
 tap(node('Narzędzia i ustawienia'));tap(node('Warsztat 3D lokalnie (test)'))
def start_form():
 menu();tap(locate('Nowy model'));node('Model 3D – lokalny warsztat (test)')
def prepare(name,wrong=False):
 f=CASES[name];start_form()
 tap(button('Dodaj kolejną bryłę',True))
 part='Kolejna bryła';r=f['parts'][1]
 pick('Działanie','Wytnij z modelu' if r['op']=='difference' else 'Dodaj do modelu',part)
 pick('Kształt','Walec / stożek' if r['form']=='cylinder' else 'Kula',part)
 for axis,n in zip('ABC',r['dimensions_cm']):
  if r['form']!='sphere' or axis=='A':enter('Wymiar '+axis+' (cm)',n,part)
 for axis,n in zip('XYZ',r['center_cm']):
  if n:enter('Środek '+axis+' (cm)',n,part)
 for label,values in [('Najniższy punkt',f['min_cm']),('Najwyższy punkt',f['max_cm'])]:
  for axis,n in zip('XYZ',values):enter(label+' '+axis+' (cm)',n)
 enter('Liczba otworów przelotowych',f['holes'])
 pick('Co ma być pod punktem?','Pierwsza powierzchnia' if wrong or not f['checks'][0]['clear'] else 'Wolny przelot')
 if wrong:enter('Oczekiwana odległość do powierzchni (cm)',30)
 tap(button('Sprawdź plan'));node('Uruchomić lokalne modelowanie?');capture(name+'-review')
def compute():
 tap(button('Uruchom lokalnie'));node('Zweryfikowany model 3D');node('Zweryfikowana geometria modelu 3D');capture('verified-preview')
def names():return set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-name','Bob-geometry-qa*.glb').decode().splitlines())
def save(name):
 tap(button('Zapisz GLB…'));f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None))
 tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==name),None))
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true'),None)))
 node('Zapisano GLB i sprawdzono dokładne bajty.');capture('saved-'+name)
 paths=[p for p in names() if p.endswith('/'+name)];assert len(paths)==1,paths
 return adb('exec-out','cat',paths[0])
adb('shell','mkdir','-p',DATA)
f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
# Larger disposable screen gives the native visual form a usable viewport.
adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
node('Narzędzia i ustawienia') # actual Bob UI ready, not a guessed startup delay
before,initial=prefs(allow_absent=True)
flag=None if initial is None else initial.find("boolean[@name='local_geometry_pilot_opt_in070']")
assert flag is None or flag.get('value')=='false'
print('Initial preferences genuinely absent' if initial is None else 'Initial preferences XML verified; opt-in false/absent',flush=True)
menu();node('Włączyć lokalny warsztat 3D?');capture('default-off-dialog');tap(button('Włącz'))
node('Nowy model');enabled=prefs()[1].find("boolean[@name='local_geometry_pilot_opt_in070']")
assert enabled is not None and enabled.get('value')=='true' 
# Opt-in immediately opens the next menu. Explicit draft cancellation must not compute/save.
tap(locate('Nowy model'));node('Model 3D – lokalny warsztat (test)');tap(button('Anuluj'))
assert prefs()[0]==before and not names()
prepare('bored-box',wrong=True);tap(button('Uruchom lokalnie'));node('Model niezatwierdzony lub nieaktualny. Niczego nie zapisano.');assert not names()
prepare('bored-box');compute()
tap(button('Zapisz GLB…'));wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None));adb('shell','input','keyevent','4')
time.sleep(2);assert not names()
prepare('bored-box');compute();raw=save('Bob-geometry-qa1.glb');print(json.dumps(verify(raw,'bored-box','java')),flush=True)
saved=names();assert len(saved)==1
# Preview is intentionally ephemeral, not recoverable history. Process restart must preserve source and old export only.
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert prefs()[0]==before and names()==saved
assert not any('Zweryfikowany model 3D'==n.get('text') for n in tree().iter('node'))
prepare('offset-ball');compute();raw2=save('Bob-geometry-qa2.glb');print(json.dumps(verify(raw2,'offset-ball','java')),flush=True)
assert len(names())==2 and prefs()[0]==before and adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
# Test explicit disable after both verified exports.
menu();tap(locate('Wyłącz test'));assert prefs()[1].find("boolean[@name='local_geometry_pilot_opt_in070']").get('value')=='false'
log=adb('logcat','-d','-s','BobGeometry070','chromium','AndroidRuntime').decode('utf-8','replace')
(OUT/'geometry-native.log').write_text(log[-24000:],encoding='utf-8')
assert 'FATAL EXCEPTION' not in log
print('PASS GEOMETRY070 ANDROID actual visual review, wrong check held, canceled SAF no file, two exact reviewed GLB files, ephemeral restart and disable, source/history unchanged',flush=True)
