import os,sys,time,json,re,shlex,hashlib,struct,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,dump,tap,OUT
from audit_glb import audit
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DOCS=('com.android.documentsui','com.google.android.documentsui')
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.environ.get('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554' and adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
sha=lambda b:hashlib.sha256(b).hexdigest();proof=[];last_events=[]
def root():return ET.fromstring(dump())
def bounds(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''));return tuple(map(int,m.groups())) if m else ()
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def fg():
 r=adb('shell','dumpsys','activity','activities').decode('utf-8','replace');hits=set()
 for line in r.splitlines():
  if 'mResumedActivity:' not in line and 'topResumedActivity=' not in line:continue
  m=re.search(r'\bu\d+\s+([A-Za-z0-9._]+)/[^\s}]+',line)
  if m:hits.add(m.group(1))
 return next(iter(hits)) if len(hits)==1 else None
def only(a):return a[0] if len(a)==1 else None
def find(rr,label,cls=None,pkg=PKG):
 return only([n for n in rr.iter('node') if n.get('package')==pkg and visible(n) and (cls is None or n.get('class')==cls) and (n.get('text')==label or n.get('content-desc')==label)])
def fingerprint(n):
 if n is None or not visible(n):return None
 keys=('package','class','resource-id','text','content-desc','enabled','focused','clickable','scrollable','bounds')
 return tuple(n.get(k,'') for k in keys)
def same_control(previous,fresh,owner):
 return owner==PKG and previous is not None and fresh is not None and previous.get('package')==PKG and previous.get('enabled')=='true' and fingerprint(previous)==fingerprint(fresh)
def scroll_control(rr):
 return only([x for x in rr.iter('node') if x.get('package')==PKG and x.get('class')=='android.widget.ScrollView' and x.get('scrollable')=='true' and x.get('enabled')=='true' and visible(x)])
def reobserve(n,label,cls=None):
 fresh=find(root(),label,cls);assert same_control(n,fresh,fg());return fresh
def fresh_tap(n,label,cls=None):
 fresh=reobserve(n,label,cls);assert fg()==PKG;tap(fresh)
def wait(pred,timeout=18):
 end=time.monotonic()+timeout;last=None
 while time.monotonic()<end:
  last=root();v=pred(last)
  if v is not None and v is not False:return v
  time.sleep(.25)
 if last is not None:(OUT/'first-failure.xml').write_bytes(ET.tostring(last,encoding='utf-8'))
 raise AssertionError('Expected exact native state absent')
def locate(label,cls=None,scroll=False):
 assert fg()==PKG
 n=find(root(),label,cls)
 if n is not None:return n
 if scroll:
  for direction in (1,-1):
   for _ in range(5):
    rr=root();v=scroll_control(rr)
    if v is None:break
    fresh_root=root();new_target=find(fresh_root,label,cls)
    if new_target is not None:return new_target
    fresh=scroll_control(fresh_root);assert same_control(v,fresh,fg());a,b,c,d=bounds(fresh);assert d-b>100 and fg()==PKG;mid=(a+c)//2;lo=b+(d-b)//4;hi=b+3*(d-b)//4;adb('shell','input','swipe',str(mid),str(hi if direction==1 else lo),str(mid),str(lo if direction==1 else hi),'300');time.sleep(.2)
    n=find(root(),label,cls)
    if n is not None:return n
 return wait(lambda rr:find(rr,label,cls))
def click(label,cls=None,scroll=False):
 n=locate(label,cls,scroll);fresh_tap(n,label,cls)
def ime():
 r=adb('shell','dumpsys','input_method').decode('utf-8','replace');v=re.findall(r'(?:^|\s)mInputShown=(true|false)(?=\s|$)',r);return v[0]=='true' if len(v)==1 else None
def enter(label,old,new):
 e=locate(label,'android.widget.EditText',True);assert e.get('text')==old and e.get('enabled')=='true'
 if old==new:assert reobserve(e,label,'android.widget.EditText').get('text')==old;return
 fresh_tap(e,label,'android.widget.EditText')
 def exact(rr,val):
  x=find(rr,label,'android.widget.EditText');return x if fg()==PKG and x is not None and x.get('focused')=='true' and x.get('text')==val else None
 def field_now(val):
  n=wait(lambda rr:exact(rr,val));v=exact(root(),val);assert same_control(n,v,fg());return v
 field_now(old);assert fg()==PKG;adb('shell','input','keycombination','113','29');field_now(old);assert fg()==PKG;adb('shell','input','keyevent','67');field_now('');assert fg()==PKG;adb('shell','input','text',shlex.quote(new));field_now(new)
 shown=ime();assert shown is not None
 if shown:field_now(new);assert ime() is True and exact(root(),new) is not None and fg()==PKG;adb('shell','input','keyevent','4');assert ime() is False
 assert locate(label,'android.widget.EditText',True).get('text')==new
 proof.append({'field':label,'before':old,'after':new,'focus_verified':True})
def events():
 global last_events
 log=adb('logcat','-d','-v','threadtime','-s','BobGeometry070:I').decode('utf-8','replace');rows=[x for x in log.splitlines() if 'BobGeometry070' in x and 'HOST_' in x];assert len(rows)<=500 and rows[:len(last_events)]==last_events
 last_events=rows;return sum('HOST_semantic_verified' in x for x in rows),sum('HOST_init_source_hash_checked' in x for x in rows)
def preview():
 wait(lambda rr:find(rr,'Zweryfikowany model 3D'),90);locate('Zweryfikowana geometria modelu 3D');assert fg()==PKG
 # Actual visible preview receipt, not external GLB bytes.
 rr=root();title=find(rr,'Zweryfikowany model 3D');img=find(rr,'Zweryfikowana geometria modelu 3D');assert title is not None and img is not None
 parent={b:a for a in rr.iter() for b in a};a=img
 while a in parent and title not in list(a.iter()):a=parent[a]
 assert title in list(a.iter())
 texts=[n.get('text','') for n in a.iter('node') if n.get('package')==PKG and visible(n) and n.get('text')];assert texts
 return sha(json.dumps(texts,ensure_ascii=False).encode())
def form():
 click('Narzędzia i ustawienia');click('Warsztat 3D lokalnie (test)');locate('Włączyć lokalny warsztat 3D?');assert events()==(0,0);click('Włącz','android.widget.Button');click('Proste części — bez pól technicznych');locate('Proste części — bez pól technicznych')
def new_part(upper):
 click('Dodaj prostą część','android.widget.Button',True);locate('Parametry jednej części')
 if upper:enter('Środek części Z (cm)','2','6')
 click('Potwierdź część','android.widget.Button');locate('Proste części — bez pól technicznych')
def original():
 form();new_part(False);new_part(True);click('Dodaj styk części','android.widget.Button',True);locate('Które części się stykają?');click('Potwierdź styk','android.widget.Button');click('Sprawdź dokładny plan','android.widget.Button');locate('Uruchomić lokalny zestaw części?');assert events()==(0,0);click('Uruchom lokalnie','android.widget.Button');return preview()
def open_revision():
 click('Zmień część','android.widget.Button');locate('Zmień zweryfikowany zestaw')
 rr=root();content='\n'.join(n.get('text','') for n in rr.iter('node') if n.get('package')==PKG);assert 'czesc1' in content and 'czesc2' in content
def same_preview(orig):
 actual=preview();assert actual==orig and events()==(2,2)
def part_edit():click('Zmień część czesc2','android.widget.Button',True);locate('Parametry jednej części')
def invalid_then_valid(orig,started):
 open_revision();click('Anuluj','android.widget.Button');same_preview(orig);proof.append({'cancel_before_plan':True,'old_visible_receipt_same':True,'workers':2})
 open_revision();part_edit();enter('Środek części Z (cm)','6','7');click('Potwierdź część','android.widget.Button');click('Sprawdź dokładny plan','android.widget.Button');wait(lambda rr:find(rr,'Nie potwierdziłem zestawu. Sprawdź wymiary, otwory oraz styki; części nie mogą się nakładać. Niczego nie uruchomiono.'));assert events()==(2,2);proof.append({'invalid_gap_held':True,'workers':2})
 part_edit();enter('Środek części Z (cm)','7','6');enter('Szerokość / średnica (cm)','30','26');click('Dodaj otwór przelotowy','android.widget.Button',True);locate('Otwór przelotowy');click('Potwierdź otwór','android.widget.Button');click('Potwierdź część','android.widget.Button');click('Sprawdź dokładny plan','android.widget.Button');locate('Uruchomić zmieniony zestaw części?');assert events()==(2,2)
 elapsed=time.monotonic()-started;assert elapsed<60,('original review deadline; no extension',elapsed);proof.append({'explicit_revision_review':True,'elapsed_s_since_observed_original_preview_before_run':elapsed,'workers':2});click('Uruchom lokalnie','android.widget.Button');new=preview();assert new!=orig and events()==(3,3);proof.append({'actual_new_preview':new,'old_preview':orig,'initial_workers':2,'revision_new_workers':1,'exact_semantic_worker_verified':True});return time.monotonic()
ROOT_PATHS={'Downloads':'/sdcard/Download','Documents':'/sdcard/Documents'}
def owned_directory(path):
 assert path in ROOT_PATHS.values();canonical='/storage/emulated/0/'+path.rsplit('/',1)[1]
 assert adb('shell','readlink','-f',path).decode().strip()==canonical;adb('shell','test','-d',path);adb('shell','test','!','-L',canonical);return canonical
def inventory(path):
 owned_directory(path);files=adb('shell','find',path,'-maxdepth','1','-type','f').decode().splitlines();assert len(files)==len(set(files)) and all(x.startswith(path+'/') and '/' not in x[len(path)+1:] for x in files);return set(files)
def all_expected(invent,actual,marker_paths):
 return set(invent)==set(actual)==set(marker_paths)==set(ROOT_PATHS.values()) and all(invent[p]==actual[p] and marker_paths[p] in actual[p] for p in ROOT_PATHS.values())
def check_owned(managed,marker_paths,invent):
 # Verify every owned root and exact marker bytes, not just selected root.
 actual={}
 for path in ROOT_PATHS.values():
  canonical=owned_directory(path);name=marker_paths[path];assert name.startswith(path+'/') and '/' not in name[len(path)+1:]
  assert adb('shell','readlink','-f',name).decode().strip()==canonical+'/'+name.rsplit('/',1)[1];adb('shell','test','-f',name);adb('shell','test','!','-L',name)
  assert adb('exec-out','cat',name)==managed;actual[path]=inventory(path)
 assert all_expected(invent,actual,marker_paths);return actual
def provision_markers(managed):
 marker='BobSpatialGate076_'+sha(managed)[:12]+'.glb';marker_paths={};invent={}
 for title,path in ROOT_PATHS.items():
  canonical=owned_directory(path);prior=inventory(path);name=path+'/'+marker;assert name not in prior;adb('shell','test','!','-e',name)
  local=OUT/marker;local.write_bytes(managed);adb('push',str(local),name);assert adb('exec-out','cat',name)==managed;marker_paths[path]=name
  r=adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+canonical+'/'+marker).decode('utf-8','replace');assert 'Broadcast completed:' in r and 'permission denial' not in r.casefold()
  invent[path]=inventory(path);assert invent[path]==prior|{name}
 check_owned(managed,marker_paths,invent);return marker,marker_paths,invent
def picker_scope(rr,owner,marker,want='Bob-model-3D.glb',typing=False):
 if owner not in DOCS:return None
 ns=[n for n in rr.iter('node') if n.get('package')==owner and visible(n)]
 def by(rid,cls):return [n for n in ns if n.get('resource-id')==rid and n.get('class')==cls]
 h=only(by(owner+':id/header_title','android.widget.TextView'));c=only(by(owner+':id/breadcrumb_text','android.widget.TextView'));e=only(by('android:id/title','android.widget.EditText'));saves=by('android:id/button1','android.widget.Button');b=only(saves)
 if h is None or c is None or e is None or len(saves)>1 or c.get('text') not in ROOT_PATHS or h.get('text')!='Files in '+c.get('text') or e.get('text')!=want or e.get('enabled')!='true':return None
 path=ROOT_PATHS[c.get('text')];marks=[n for n in ns if n.get('text')==marker and n.get('class')=='android.widget.TextView' and n.get('resource-id') in ('android:id/title',owner+':id/title')]
 if typing:
  if e.get('focused')!='true' or len([n for n in ns if n.get('class')=='android.widget.EditText' and n.get('focused')=='true'])!=1:return None
 elif len(marks)!=1 or b is None or b.get('text') not in ('SAVE','ZAPISZ') or b.get('enabled')!='true':return None
 return owner,path,e,b
def picker_same(a,b,owner,control):
 return a is not None and b is not None and a[:2]==b[:2] and owner==a[0] and owner in DOCS and fingerprint(a[control]) is not None and fingerprint(a[control])==fingerprint(b[control])
def marker_save(managed,preview_at):
 # Separate optional export. No marker/IME/TTL assumption grants a file write.
 if time.monotonic()-preview_at>=45:
  proof.append({'export':'HOLD_PRE_SAVE_SCOPE','attempted_save':False,'reason':'observed_preview_elapsed_conservative'});return
 try:marker,marker_paths,invent=provision_markers(managed)
 except (AssertionError,OSError,RuntimeError,__import__('subprocess').SubprocessError):
  proof.append({'export':'HOLD_MARKER_PROVISION','attempted_save':False});return
 edited=False;opened=False
 def hold(reason):
  unchanged=False
  try:check_owned(managed,marker_paths,invent);unchanged=True
  except (AssertionError,OSError,RuntimeError,__import__('subprocess').SubprocessError):pass
  proof.append({'export':reason,'attempted_save':False,'picker_opened':opened,'filename_edited_only':edited,'owned_inventory_and_markers_unchanged_verified':unchanged})
 try:
  check_owned(managed,marker_paths,invent);assert time.monotonic()-preview_at<45
  click('Zapisz GLB…','android.widget.Button');opened=True;picker_at=time.monotonic()
  selected=None;end=picker_at+12
  while time.monotonic()<end:
   selected=picker_scope(root(),fg(),marker)
   if selected:break
   time.sleep(.5)
  if selected is None:hold('HOLD_NO_EXACT_VISIBLE_MARKER');return
  o,path,e,b=selected;name='Bob-spatial-revision076.glb';assert all(p+'/'+name not in inv for p,inv in invent.items())
  check_owned(managed,marker_paths,invent)
  current=picker_scope(root(),fg(),marker);assert picker_same(selected,current,fg(),2) and fg()==o;tap(current[2]);edited=True
  def edit(rr,want):
   v=picker_scope(rr,fg(),marker,want,True);return v if v and v[:2]==(o,path) else None
  def field_now(want):
   v=wait(lambda rr:edit(rr,want));fresh=edit(root(),want);assert picker_same(v,fresh,fg(),2);return fresh
  field_now('Bob-model-3D.glb');assert fg()==o;adb('shell','input','keycombination','113','29');field_now('Bob-model-3D.glb');assert fg()==o;adb('shell','input','keyevent','67');field_now('');assert fg()==o;adb('shell','input','text',name);field_now(name)
  shown=ime();assert shown is not None
  if shown:field_now(name);assert ime() is True and edit(root(),name) is not None and fg()==o;adb('shell','input','keyevent','4');assert ime() is False
  v=wait(lambda rr:picker_scope(rr,fg(),marker,name));assert v[:2]==(o,path)
  # Re-read both canonical directories, all marker bytes and pre-existing
  # file inventories; then fresh exact filename/marker/Save and foreground.
  check_owned(managed,marker_paths,invent);assert all(p+'/'+name not in inv for p,inv in invent.items())
  assert time.monotonic()-picker_at<100 and ime() is False
  fresh=picker_scope(root(),fg(),marker,name)
  assert picker_same(v,fresh,fg(),2) and picker_same(v,fresh,fg(),3) and fg()==o and time.monotonic()-picker_at<100
 except (AssertionError,OSError,RuntimeError,__import__('subprocess').SubprocessError):
  hold('HOLD_PRE_SAVE_SCOPE');return
 # No exception can be recast as "no effect" once this explicit Save tap
 # has been attempted. Any later mismatch is a failed actual export gate.
 tap(fresh[3]);wait(lambda rr:find(rr,'Zapisano GLB i sprawdzono dokładne bajty.'),30)
 for directory,inv in invent.items():
  owned_directory(directory);actual=inventory(directory);assert actual-inv==({path+'/'+name} if directory==path else set()) and inv<=actual and adb('exec-out','cat',marker_paths[directory])==managed
 raw=adb('exec-out','cat',path+'/'+name);mesh=audit(raw,True);assert raw==managed;proof.append({'export':'PASS_ACTUAL_NATIVE_EXACT_GLB','observed_path':path,'name':name,'audit':mesh})

try:
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240');adb('shell','am','start','-W','-n',ACT);locate('Narzędzia i ustawienia');orig=original();assert events()==(2,2);t=time.monotonic();new_at=invalid_then_valid(orig,t)
 marker_save(Path(sys.argv[1]).read_bytes(),new_at);(OUT/'native-proof.json').write_text(json.dumps({'actual_API35_preview':True,'proof':proof,'native_stop_exercised':False,'native_stop_distinct_managed_only':True},ensure_ascii=False,indent=2));print('PASS_NATIVE_SPATIAL_PREVIEW076 actual old cancel, invalid contact hold, explicit changed-only worker, new verified preview; native Stop not claimed',flush=True)
except BaseException:
 try:(OUT/'first-failure.xml').write_bytes(ET.tostring(root(),encoding='utf-8'))
 except Exception:pass
 (OUT/'native-partial.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));raise
finally:
 (OUT/'worker-events.txt').write_text('\n'.join(last_events)+'\n');adb('shell','am','force-stop',PKG)
