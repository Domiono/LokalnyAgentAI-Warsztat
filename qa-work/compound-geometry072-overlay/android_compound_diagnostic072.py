"""Proposed actual disposable Bob emulator assembly/revision visual form and SAF gate."""
import json,os,re,shlex,time,hashlib,subprocess,xml.etree.ElementTree as ET,base64,zlib,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,OUT
from geometry_ui_cases070 import CASES
from geometry_ui_verify070 import verify
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobCompoundQA'
# Diagnostic observation only: original ADB input commands/strict readback remain.
# Full synthetic XML retained only for current input and failure. Trace records
# actual observed fields, visible owner/dialog and filtered IME/window state.
START=time.monotonic();LIMIT=40*60;TRACE=OUT/'input-trace.raw';TRACE.write_bytes(b'')
TRACE_SUM=OUT/'input-trace-summary.txt';TRACE_SUM.write_text('');SEQ=0;LATEST_RAW=None;INPUT_RAW={};THIRD_PROVEN=False
class DiagnosticLimit(RuntimeError):pass
def budget():
 if time.monotonic()-START>LIMIT:raise DiagnosticLimit('bounded diagnostic time exceeded')
def tree():
 global LATEST_RAW
 LATEST_RAW=dump();return ET.fromstring(LATEST_RAW)
def remember(r):
 global LATEST_RAW
 LATEST_RAW=ET.tostring(r,encoding='unicode');return r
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
 return wait_for(lambda r:find(remember(r),label,kind,part),timeout=20)
def button(label,scroll=False):return locate(label,'android.widget.Button',scroll=scroll)
def bounded_state(*args,keys):
 # Only a synthetic disposable emulator; no broad log or preferences capture.
 raw=adb('shell',*args,timeout=25).decode('utf-8','replace')
 lines=[x.strip()[:260] for x in raw.splitlines() if any(k in x for k in keys)]
 return lines[:18]
def observed_field(n):
 if n is None:return None
 return [n.get('content-desc',''),n.get('text',''),n.get('focused',''),n.get('bounds',''),n.get('enabled',''),n.get('package',''),n.get('class','')]
def record(stage,label,value,part=None,kind='android.widget.EditText',fresh=False,number=None):
 # Capture current field observation before/after each original input action.
 raw=dump() if fresh or LATEST_RAW is None else LATEST_RAW
 r=ET.fromstring(raw);n=find(r,label,kind,part) if label else None
 if label is None:
  hits=[q for q in r.iter('node') if q.get('class')==kind and visible(q)];n=hits[0] if len(hits)==1 else None
 fields=[observed_field(q) for q in r.iter('node') if q.get('class')=='android.widget.EditText' and visible(q)]
 focused=[observed_field(q) for q in r.iter('node') if q.get('focused')=='true' and visible(q)]
 title=[q.get('text','') for q in r.iter('node') if q.get('resource-id')=='android:id/alertTitle' and visible(q)]
 parts=[q.get('text','') for q in r.iter('node') if q.get('text','').endswith(' · osobna część') and visible(q)]
 window=bounded_state('dumpsys','window','windows',keys=('mCurrentFocus=','mFocusedApp=','mImeInputTarget=','mInputMethodTarget=','mImeControlTarget='))
 ime=bounded_state('dumpsys','input_method',keys=('mInputShown=','mShowRequested=','mCurFocusedWindow=','mImeWindowVis=','mServedView=','mInputMethodWindowVisibleHeight='))
 row={'seq':number,'stage':stage,'label':label,'row':part,'expected':str(value),'observed':observed_field(n),'selected_text':[] if n is None else [q.get('text','') for q in n.iter('node') if q.get('text')],'fields':fields,'focus':focused,'title':title,'parts':parts,'window':window,'ime':ime,'xml_sha256':hashlib.sha256(raw.encode()).hexdigest(),'elapsed_ms':int((time.monotonic()-START)*1000)}
 INPUT_RAW[stage]=raw
 line=(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(line)<=24000
 with TRACE.open('ab') as f:f.write(line)
 summary=json.dumps({'seq':number,'stage':stage,'label':label,'row':part,'expected':str(value),'observed':row['observed'],'title':title,'parts':parts,'xml_sha256':row['xml_sha256']},ensure_ascii=False,separators=(',',':'))+'\n'
 with TRACE_SUM.open('a',encoding='utf-8') as f:f.write(summary)
 if TRACE.stat().st_size>8*1024*1024:raise DiagnosticLimit('bounded diagnostic trace cap exceeded')
 return n,row
def begin_input():
 global SEQ
 budget();SEQ+=1;INPUT_RAW.clear();return SEQ
def preserve_failure(label):
 for stage,raw in INPUT_RAW.items():(OUT/('failure-'+stage+'.xml')).write_text(raw,encoding='utf-8')
 try:(OUT/'failure-current.xml').write_text(dump(),encoding='utf-8')
 except Exception:pass
 try:(OUT/'failure-screen.png').write_bytes(adb('exec-out','screencap','-p'))
 except Exception:pass
 try:(OUT/'failure-logcat.txt').write_bytes(adb('logcat','-d','-s','BobGeometry070','chromium','AndroidRuntime')[-18000:])
 except Exception:pass
 print('DIAGNOSTIC HOLD first input mismatch',SEQ,label,flush=True)
def enter(label,value,part=None):
 global THIRD_PROVEN
 seq=begin_input();kind='android.widget.EditText'
 try:
  n=locate(label,kind,part,True);assert n.get('enabled')=='true'
  observed,before=record('before',label,value,part,number=seq);assert observed is not None and observed_field(observed)==observed_field(n),'input target changed before tap'
  if n.get('text')==str(value):
   _,same=record('already_equal',label,value,part,number=seq)
   if label=='Nazwa części (a–z, cyfry, _)' and value=='left' and not THIRD_PROVEN:THIRD_PROVEN=True;print('DIAGNOSTIC previously failing left field already exact',seq,same['xml_sha256'],flush=True)
   return
  tap(n);focused,foc=record('after_tap',label,value,part,fresh=True,number=seq);assert focused is not None and focused.get('focused')=='true','target focus not confirmed before typing'
  adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  adb('shell','input','text',shlex.quote(str(value)));time.sleep(.3)
  record('after_text',label,value,part,fresh=True,number=seq)
  # Same original IME dismissal and exact field readback. No retry or coercion.
  adb('shell','input','keyevent','4');time.sleep(.4)
  actual=locate(label,kind,part,True);observed,after=record('after_readback',label,value,part,number=seq)
  assert observed is not None and observed_field(observed)==observed_field(actual) and actual.get('text')==str(value),(label,value,actual.get('text'))
  if label=='Nazwa części (a–z, cyfry, _)' and value=='left' and not THIRD_PROVEN:
   THIRD_PROVEN=True;print('DIAGNOSTIC previously failing left field exact readback',seq,after['xml_sha256'],flush=True)
 except Exception:preserve_failure(label);raise
 budget()
def pick(label,choice,part=None):
 seq=begin_input();kind='android.widget.Spinner'
 try:
  n=locate(label,kind,part,True);observed,_=record('before',label,choice,part,kind,number=seq);assert observed is not None and observed_field(n)==observed_field(observed)
  tap(n);tap(wait_for(lambda r:next((q for q in r.iter('node') if q.get('text')==choice and visible(q)),None)))
  n=locate(label,kind,part,True);observed,_=record('after_readback',label,choice,part,kind,number=seq);assert observed is not None and observed_field(n)==observed_field(observed) and any(x.get('text')==choice for x in n.iter('node')),(label,choice)
 except Exception:preserve_failure(label);raise
 budget()
def pack_trace():
 raw=TRACE.read_bytes();packed=zlib.compress(raw,9);encoded=base64.b64encode(packed);chunk_size=90000
 # Bound included proof. If full diagnostic trace cannot fit, no functional PASS.
 if len(encoded)>270000:
  (OUT/'input-trace-overflow.json').write_text(json.dumps({'raw_bytes':len(raw),'raw_sha256':hashlib.sha256(raw).hexdigest(),'compressed_bytes':len(packed),'compressed_sha256':hashlib.sha256(packed).hexdigest(),'inputs':SEQ,'third_proven':THIRD_PROVEN}));raise DiagnosticLimit('proof trace exceeded included cap')
 records=[]
 for i in range(0,len(encoded),chunk_size):
  name='input-trace-%02d.txt'%(i//chunk_size+1);b=encoded[i:i+chunk_size];(OUT/name).write_bytes(b);records.append({'name':name,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 (OUT/'input-trace-manifest.json').write_text(json.dumps({'encoding':'zlib+base64 canonical JSONL synthetic observations','raw_sha256':hashlib.sha256(raw).hexdigest(),'raw_bytes':len(raw),'compressed_sha256':hashlib.sha256(packed).hexdigest(),'inputs':SEQ,'third_proven':THIRD_PROVEN,'chunks':records},sort_keys=True))
 # Summary duplicated by compressed complete trace. Remove it only after exact trace is preserved.
 TRACE_SUM.unlink(missing_ok=True)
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
def names():return set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-name','Bob-compound-qa*.glb').decode().splitlines())
def save(name):
 tap(button('Zapisz GLB…'));f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None))
 seq=begin_input()
 try:
  observed,_=record('before',None,name,fresh=True,number=seq);assert observed is not None and observed_field(observed)==observed_field(f),'SAF filename target changed'
  tap(f);focused,_=record('after_tap',None,name,fresh=True,number=seq);assert focused is not None and focused.get('focused')=='true','SAF filename focus not confirmed'
  adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
  actual=wait_for(lambda r:next((n for n in remember(r).iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==name),None));observed,_=record('after_readback',None,name,number=seq);assert observed is not None and observed_field(observed)==observed_field(actual)
 except Exception:preserve_failure('SAF filename');raise
 budget()
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true'),None)))
 node('Zapisano GLB i sprawdzono dokładne bajty.');capture('saved-'+name)
 paths=[p for p in names() if p.endswith('/'+name)];assert len(paths)==1,paths
 return adb('exec-out','cat',paths[0])
# Exact locally proven Java source/result from fresh compound fixture.
ORIG='2ea0b87614a455a70955f2056b4c6cd8e9ac4731096dfacc44628ff0573e9988'
REV='e085820456f4ec147c50c6b81b8de9d1dfd278d6917d04b0c05d95d271a752aa'
def fill_coords(label,values,part=None):
 for axis,v in zip('XYZ',values):enter(label+' '+axis+' (cm)',v,part)
def shape(kind,dims,mat,lo,hi,dist):
 node('Model 3D – lokalny warsztat (test)')
 pick('Kształt','Walec / stożek' if kind=='cylinder' else 'Prostopadłościan','Bryła początkowa')
 for axis,v in zip('ABC',dims):enter('Wymiar '+axis+' (cm)',v,'Bryła początkowa')
 for label,value in zip(('Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'),mat):enter(label+' (0–100%)',value)
 fill_coords('Najniższy punkt',lo);fill_coords('Najwyższy punkt',hi);enter('Liczba otworów przelotowych',0)
 fill_coords('Początek pionowej kontroli',[0,0,30]);pick('Co ma być pod punktem?','Pierwsza powierzchnia');enter('Oczekiwana odległość do powierzchni (cm)',dist)
 tap(button('Sprawdź plan'))
def initial_part(name,origin,pivot,kind,dims,mat,lo,hi,dist):
 enter('Nazwa części (a–z, cyfry, _)',name);fill_coords('Położenie części',origin);fill_coords('Punkt obrotu części',pivot);tap(button('Ustaw i dodaj część',True));shape(kind,dims,mat,lo,hi,dist);locate(name+' · osobna część',scroll=True);print('DIAGNOSTIC exact component label observed',name,flush=True)
def points(row,lower,upper,pts):
 pick('Dolna część',lower,row);pick('Górna część',upper,row)
 for i,point in enumerate(pts,1):fill_coords('Punkt '+str(i),point,row)
def prepare():
 menu();tap(locate('Zestaw edytowalnych części (test)'));node('Zestaw edytowalnych części (test)')
 initial_part('deck',[0,0,2],[2,-3,-2],'box',[60,40,4],[24,28,30,0,85],[-30,-20,-2],[30,20,2],28)
 initial_part('central',[0,0,8],[-1,1,-4],'cylinder',[8,9,9],[60,43,22,10,75],[-9,-9,-4],[9,9,4],26)
 initial_part('left',[-20,0,8],[1,1,-4],'box',[8,10,8],[30,40,50,10,60],[-4,-5,-4],[4,5,4],26)
 tap(button('Dodaj styk',True));points('Styk 1','deck','central',[[-5,-4,4],[5,-4,4],[0,5,4]])
 tap(button('Dodaj styk',True));points('Styk 2','deck','left',[[-22,-3,4],[-18,-3,4],[-20,3,4]])
 tap(button('Sprawdź zestaw części'));node('Uruchomić lokalny zestaw części?');tap(button('Uruchom lokalnie'));wait_for(lambda r:find(r,'Zweryfikowany model 3D'),timeout=95);capture('compound-source-preview')
def compound(bad=False):
 tap(button('Zmień materiały i części',True));node('Zmień materiały i części')
 tap(locate('left','android.widget.CheckBox',scroll=True))
 for label,value in zip(('Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'),(48,53,60,90,35)):enter(label+' (0–100%)',value)
 tap(button('Zastosuj materiał do zaznaczonych',True));locate('Nowy materiał: left',scroll=True)
 pick('Część do zastąpienia','central');tap(button('Ustaw geometrię zastępowanej części',True));shape('box',[16,16,8],[48,53,60,90,35],[-8,-8,-4],[8,8,4],26);locate('Nowa geometria: central',scroll=True)
 enter('Nazwa nowej części','right');fill_coords('Położenie nowej części',[20,0,8]);fill_coords('Punkt obrotu nowej części',[1,1,-4]);tap(button('Ustaw i dodaj nową część',True));shape('box',[8,10,8],[48,53,60,90,35],[-4,-5,-4],[4,5,4],26);locate('Nowa część: right',scroll=True)
 tap(button('Dodaj nowy styk',True));points('Nowy styk 1','deck','right',[[0,0,4],[1,0,4],[0,1,4]] if bad else [[18,-3,4],[22,-3,4],[20,3,4]])
 tap(button('Sprawdź zestaw zmian'));node('Uruchomić lokalny zestaw części?');tap(button('Uruchom lokalnie'))
 if bad:
  wait_for(lambda r:find(r,'Zweryfikowany model 3D'),timeout=95);capture('compound-bad-restored');return
 wait_for(lambda r:find(r,'Zweryfikowane zmiany 3D'),timeout=95);node('Zweryfikowana geometria modelu 3D')
 assert find(tree(),'Zapisz GLB…','android.widget.Button') is None
 capture('compound-candidate-not-saved')
def audit(raw,expected,filename):
 assert hashlib.sha256(raw).hexdigest()==expected,(filename,hashlib.sha256(raw).hexdigest())
 assert raw[:4]==b'glTF';(OUT/filename).write_bytes(raw)
 from scene_render066 import scene
 import struct
 tri,metrics,_=scene(raw);doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert [q['name'] for q in doc['nodes']]==(['deck','central','left'] if expected==ORIG else ['deck','central','left','right'])
 assert len(tri)==(276 if expected==ORIG else 48),len(tri)
 assert all(abs(a-b)<2e-6 for a,b in zip(metrics['lo']+metrics['hi'],[-.3,0,-.2,.3,.12,.2]))
 if expected==REV:
  assert all(q['pbrMetallicRoughness']['metallicFactor']==.9 for q in doc['materials'][1:])
  assert doc['materials'][0]['pbrMetallicRoughness']['metallicFactor']==0
 print('Actual exact compound GLB',filename,expected,len(raw),len(tri),metrics['dims'],flush=True)
def main():
 adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240');adb('shell','am','start','-W','-n',ACT);node('Narzędzia i ustawienia')
 before,initial=prefs(allow_absent=True);flag=None if initial is None else initial.find("boolean[@name='local_geometry_pilot_opt_in070']")
 assert flag is None or flag.get('value')=='false'
 menu();node('Włączyć lokalny warsztat 3D?');tap(button('Włącz'));node('Nowy model')
 # Enabling opens this very workshop dialog; explicitly close it before prepare reopens it.
 node('Warsztat 3D lokalnie');tap(button('ZAMKNIJ'));node('Narzędzia i ustawienia');assert not names()
 prepare();audit(save('Bob-compound-qa1.glb'),ORIG,'source.glb');assert len(names())==1
 prepare();compound(True);assert len(names())==1;audit(save('Bob-compound-qa2.glb'),ORIG,'rollback.glb')
 prepare();compound();tap(button('Odrzuć'));wait_for(lambda r:find(r,'Zweryfikowany model 3D'),timeout=30);assert len(names())==2;audit(save('Bob-compound-qa3.glb'),ORIG,'discard.glb')
 prepare();compound();tap(button('Zachowaj zmiany'));wait_for(lambda r:find(r,'Zweryfikowany model 3D'),timeout=30);assert len(names())==3;audit(save('Bob-compound-qa4.glb'),REV,'kept.glb')
 saved=names();assert len(saved)==4
 for path in saved:
  if path.endswith(('qa1.glb','qa2.glb','qa3.glb')):assert hashlib.sha256(adb('exec-out','cat',path)).hexdigest()==ORIG
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);node('Narzędzia i ustawienia')
 assert prefs()[0]==before and names()==saved and adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
 menu();tap(locate('Wyłącz test'));assert prefs()[1].find("boolean[@name='local_geometry_pilot_opt_in070']").get('value')=='false'
 log=adb('logcat','-d','-s','BobGeometry070','chromium','AndroidRuntime').decode('utf-8','replace')
 (OUT/'compound-native.log').write_text(log[-40000:],encoding='utf-8');assert 'FATAL EXCEPTION' not in log
 assert THIRD_PROVEN,'previously failing field not observed';budget()

if __name__=='__main__':
 try:
  main()
 except DiagnosticLimit as e:
  try:pack_trace()
  except DiagnosticLimit:pass
  print('HOLD COMPOUND072 ANDROID diagnostic-only; full native proof not completed:',str(e), 'third_proven=',THIRD_PROVEN,flush=True);sys.exit(3)
 except Exception:
  # Any non-input exception also preserves exact current owner/dialog UI.
  if not (OUT/'failure-current.xml').exists():preserve_failure('non-input checkpoint')
  try:pack_trace()
  except DiagnosticLimit:pass
  raise
 else:
  try:pack_trace()
  except DiagnosticLimit as e:print('HOLD COMPOUND072 ANDROID diagnostic-only:',str(e),flush=True);sys.exit(3)
  print('PASS COMPOUND072 ANDROID actual native typed material+replace+append, held actual contact rollback, verified candidate discarded, explicit keep + separate exact SAF, original/history unchanged; exact diagnostic input trace',flush=True)
