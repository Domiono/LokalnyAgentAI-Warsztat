"""Actual disposable Android tools/SAF UI with exact per-platform expected map pixels."""
import os,sys,re,time,json,subprocess,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from common074 import CASES,NAMES,make,verify,sha
from android_controls import adb,node,tap,capture,dump,wait_for,OUT
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
pkg='pl.localagent.ai.bob'
def snapshot():return ET.fromstring(dump())
def visible(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def reveal(predicate,reverse=False):
 for _ in range(35):
  r=snapshot();n=predicate(r)
  if n is not None:return n
  sv=[x for x in r.iter('node') if x.get('package')==pkg and x.get('class')=='android.widget.ScrollView' and visible(x)]
  assert len(sv)==1,'ambiguous actual tools scroll context'
  x,y,x2,y2=map(int,re.findall(r'\d+',sv[0].get('bounds','')));a=y+(y2-y)//5;b=y+4*(y2-y)//5
  adb('shell','input','swipe',str((x+x2)//2),str(a if reverse else b),str((x+x2)//2),str(b if reverse else a),'450');time.sleep(.4)
 raise AssertionError('actual control not visible')
def text(label,reverse=False):
 return reveal(lambda r:next((n for n in r.iter('node') if n.get('package')==pkg and visible(n) and label in n.get('text','')),None),reverse)
def spinner(r):
 nodes=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.Spinner' and visible(n)]
 for i,n in enumerate(nodes[:-1]):
  if any(x.get('text')=='asphalt' for x in n.iter('node')) and any(x.get('text')=='512' for x in nodes[i+1].iter('node')):return nodes[i+1]
 return None
def choose_size():
 # Material-kind asphalt is the adjacent preceding spinner, not the unrelated photo resolution.
 target=reveal(spinner);tap(target)
 r=ET.fromstring(dump());options=[n for n in r.iter('node') if n.get('package')==pkg and n.get('text') in ('256','512','1024') and visible(n)]
 assert sorted(n.get('text') for n in options)==['1024','256','512'];capture('aspect074-square-options')
 tap(next(n for n in options if n.get('text')=='256'))
 def selected(r):
  nodes=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.Spinner' and visible(n)]
  return next((nodes[i+1]for i,n in enumerate(nodes[:-1])if any(x.get('text')=='asphalt'for x in n.iter('node')) and any(x.get('text')=='256'for x in nodes[i+1].iter('node'))),None)
 wait_for(selected,timeout=20)
def prefs():
 try:return ET.fromstring(adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml'))
 except (subprocess.CalledProcessError,ET.ParseError):return None
def latest():
 p=prefs();return p.findtext("string[@name='last_material_id']") if p is not None else None
def published():
 p=subprocess.run(['adb','shell','run-as',pkg,'find','files/material-jobs','-type','f'],capture_output=True,timeout=30)
 if p.returncode:
  assert b'No such file' in p.stderr or b'No such file' in p.stdout
  return []
 return sorted(x for x in p.stdout.decode().splitlines() if x.endswith('/report.json'))
PICKER_PROOF=[]
def persist_picker(row):
 PICKER_PROOF.append(row);(OUT/'aspect074-picker-proof.json').write_text(json.dumps(PICKER_PROOF,indent=2,sort_keys=True)+'\n')
def picker(name,dest,raw):
 # Verified actual source in the disposable shared folder before opening the real SAF picker.
 assert adb('exec-out','cat',dest)==raw
 row={'name':name,'source_sha256':sha(raw),'source_bytes':len(raw),'source_readback_before':True,'steps':[]}
 def snap_step(label):
  r=snapshot();ns=list(r.iter('node'));docnodes=[n for n in ns if 'documentsui' in n.get('package','') and visible(n)]
  assert docnodes,'actual DocumentsUI not visible'
  row['steps'].append({'step':label,'rows':[{'text':n.get('text',''),'desc':n.get('content-desc',''),'id':n.get('resource-id','')}for n in docnodes if n.get('text')or n.get('content-desc')]})
  return r
 def hit(r):
  candidates=[x for x in r.iter('node') if 'documentsui' in x.get('package','') and visible(x)]
  matches=[x for x in candidates if x.get('text')==name]
  if not matches:matches=[x for x in candidates if x.get('content-desc')==name]
  assert len(matches)<=1,'ambiguous actual exact file label'
  return matches[0] if matches else None
 def root_select(labels):
  # Explicit drawer; never repeatedly tap a Downloads toolbar/breadcrumb.
  r=snap_step('before-open-roots')
  roots=[x for x in r.iter('node') if 'documentsui' in x.get('package','') and visible(x) and x.get('content-desc') in ('Show roots','Open navigation drawer')]
  assert len(roots)==1,'unique actual roots control unavailable';tap(roots[0]);time.sleep(.6)
  r=snap_step('roots-open')
  exact=[x for x in r.iter('node') if 'documentsui' in x.get('package','') and visible(x) and x.get('text') in labels and 'breadcrumb' not in x.get('resource-id','')]
  # Prefer the actual drawer row title if it exists; reject any ambiguous controls.
  known=[x for x in exact if x.get('resource-id','').endswith(('/root_title','/title','/root_name'))]
  if known:exact=known
  if len(exact)!=1:return False
  tap(exact[0]);time.sleep(.6);return True
 def list_mode(r):
  options=[x for x in r.iter('node') if 'documentsui' in x.get('package','') and visible(x) and x.get('content-desc')=='List view']
  if not options:return r
  assert len(options)==1;tap(options[0]);time.sleep(.6);return snap_step('actual-list-mode')
 try:
  tap(text('Wybierz PNG i przygotuj teksturę'))
  wait_for(lambda r:next((x for x in r.iter('node')if 'documentsui' in x.get('package','')),None),timeout=30)
  r=snap_step('initial-picker')
  n=hit(r)
  if n is None:
   r=list_mode(r);n=hit(r)
  # If Downloads provider has no visible source, use the actual supported
  # external-storage DocumentsUI root and its Download directory as a distinct route.
  if n is None:
   if root_select({'Internal storage','Pixel 2','sdk_gphone64_x86_64'}):
    r=snap_step('actual-external-root')
    dirs=[x for x in r.iter('node')if 'documentsui' in x.get('package','')and visible(x)and x.get('text') in ('Download','Downloads')and 'breadcrumb' not in x.get('resource-id','')]
    if len(dirs)==1:
     tap(dirs[0]);time.sleep(.6);r=snap_step('actual-external-download');n=hit(r)
     if n is None:r=list_mode(r);n=hit(r)
   else:
    # No unique visible internal-storage root. Close only the actual drawer
    # just opened, require DocumentsUI still visible, then use its search.
    adb('shell','input','keyevent','4');time.sleep(.6);r=snap_step('roots-dismissed');n=hit(r)
  if n is None:
   # One exact user-visible search in the current document provider, no grant bypass.
   r=snap_step('before-search');search=[x for x in r.iter('node')if 'documentsui' in x.get('package','')and visible(x)and x.get('content-desc')=='Search']
   assert len(search)==1,'no unique actual Search control'
   tap(search[0]);field=wait_for(lambda r:next((x for x in r.iter('node')if 'documentsui' in x.get('package','')and x.get('class')=='android.widget.EditText'and x.get('focused')=='true'and visible(x)),None),timeout=15)
   adb('shell','input','text',name)
   wait_for(lambda r:next((x for x in r.iter('node')if 'documentsui' in x.get('package','')and x.get('class')=='android.widget.EditText'and x.get('focused')=='true'and x.get('text')==name),None),timeout=10)
   adb('shell','input','keyevent','66');time.sleep(1)
   n=wait_for(hit,timeout=20);r=snap_step('exact-search-result')
   n=hit(r);assert n is not None
  assert n is not None,'source not visible in actual supported SAF provider'
  capture('aspect074-picker-selected-'+name.removesuffix('.png'));tap(n)
  wait_for(lambda r:next((x for x in r.iter('node') if x.get('package')==pkg and x.get('text')=='Przetworzyć wybrany PNG?'),None),timeout=30)
  r=snapshot();messages=[x.get('text','')for x in r.iter('node') if x.get('package')==pkg]
  assert any('centralnego kwadratu bez rozciągania' in s and 'część kadru może zostać pominięta' in s and '256×256' in s for s in messages),messages
  capture('aspect074-confirm-'+name.removesuffix('.png'))
  row['actual_confirmed_source_selection']=True;row['source_readback_before_confirm']=adb('exec-out','cat',dest)==raw;assert row['source_readback_before_confirm']
  persist_picker(row)
  tap(wait_for(lambda r:next((x for x in r.iter('node') if x.get('package')==pkg and x.get('resource-id')=='android:id/button1' and x.get('text','').casefold()=='generuj' and x.get('enabled')=='true' and x.get('clickable')=='true'),None),timeout=20))
 except BaseException as e:
  # First failure is captured while the picker and actual source still exist, BEFORE any outer cleanup.
  row['actual_confirmed_source_selection']=False;row['failure_type']=type(e).__name__
  try:row['source_readback_before_cleanup']=adb('exec-out','cat',dest)==raw
  except Exception as read_error:row['source_readback_error_type']=type(read_error).__name__
  try:capture('aspect074-picker-first-failure')
  except Exception as capture_error:row['capture_error_type']=type(capture_error).__name__
  persist_picker(row)
  raise
def run():
 adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable');assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
 result=[];paths={}
 with tempfile.TemporaryDirectory() as td:
  for i,case in enumerate(CASES):
   name=f'a074-{i+1}.png';file=Path(td)/name;raw=make(case,file);dest='/sdcard/Download/'+name
   paths[case['name']]=(name,dest,raw,file)
  pushed=[]
  try:
   adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI');tap(node('Narzędzia i ustawienia'));choose_size()
   assert latest() is None and not published()
   for case in CASES:
    name,dest,raw,file=paths[case['name']]
    check=subprocess.run(['adb','shell','test','-e',dest],capture_output=True,timeout=15);assert check.returncode==1 and not check.stdout and not check.stderr
    adb('push',str(file),dest);pushed.append(dest);assert adb('exec-out','cat',dest)==raw
    adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+dest)
    prev=latest();before=published();picker(name,dest,raw)
    if case.get('negative'):
     text('PNG musi być nieprzezroczysty',reverse=True)
     assert latest()==prev and published()==before and adb('exec-out','cat',dest)==raw
     capture('aspect074-alpha-held');result.append({'case':case['name'],'held':True,'previous_material_unchanged':True,'source_sha256':sha(raw)})
    else:
     until=time.monotonic()+120
     while time.monotonic()<until:
      job=latest()
      if job!=prev and job:break
      time.sleep(.5)
     else:raise AssertionError('no freshly published material')
     assert re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}',job)
     text('Materiał z PNG: cztery mapy',reverse=True)
     maps={n:adb('exec-out','run-as',pkg,'cat','files/material-jobs/'+job+'/'+n)for n in NAMES}
     checked=verify(case,maps,'android')
     assert set(published())==set(before)|{'files/material-jobs/'+job+'/report.json'}
     assert adb('exec-out','cat',dest)==raw and b'bob-png-source-069-' not in adb('shell','run-as',pkg,'ls','cache')
     if case['name']=='square-disk':
      baseline=json.loads((OUT/'art-square-proof.json').read_text());assert baseline['source_sha256']==sha(raw)
      assert baseline['map_file_sha256']=={n:sha(maps[n])for n in NAMES};checked['square_art_baseline_exact_bytes']=True
     checked['source_immutable']=True;checked['actual_ui_disclosure']=True;result.append(checked)
     capture('aspect074-complete-'+case['name'])
    (OUT/'aspect074-cases.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
   assert len(result)==7 and len(published())==6
   for _,dest,raw,_ in paths.values():assert adb('exec-out','cat',dest)==raw
   assert not any(n.endswith(('.gguf','.gguf.part'))for n in adb('shell','run-as',pkg,'find','files','-type','f').decode().splitlines())
   print('PASS ASPECT074 actual Android UI six exact map sets, ART square baseline bytes, crop disclosure, partial alpha held, source immutable')
  except BaseException:
   # Preserve first actual app/picker state before force-stop or deleting any source.
   if not (OUT/'aspect074-picker-first-failure.xml').exists():capture('aspect074-first-failure')
   raise
  finally:
   adb('shell','am','force-stop',pkg)
   for dest in pushed:adb('shell','rm','-f',dest)
if __name__=='__main__':
 assert os.getenv('BOB_ASPECT074_REVIEWED_NATIVE_GATE')=='1'
 try:run()
 except BaseException:
  # Never overwrite the pre-cleanup failure proof.
  if not (OUT/'aspect074-first-failure.xml').exists() and not (OUT/'aspect074-picker-first-failure.xml').exists():
   try:capture('aspect074-post-cleanup-only')
   except Exception:pass
  raise
