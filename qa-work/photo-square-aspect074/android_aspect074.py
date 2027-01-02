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
def picker(name):
 tap(text('Wybierz PNG i przygotuj teksturę'))
 def hit(r):return next((x for x in r.iter('node') if 'documentsui' in x.get('package','') and x.get('text')==name and visible(x)),None)
 for _ in range(8):
  r=snapshot();n=hit(r)
  if n is not None:tap(n);break
  docs=next((x for x in r.iter('node') if 'documentsui' in x.get('package','') and x.get('text')=='Downloads' and visible(x)),None)
  root=next((x for x in r.iter('node') if 'documentsui' in x.get('package','') and x.get('content-desc','') in ('Show roots','Open navigation drawer') and visible(x)),None)
  assert docs is not None or root is not None,'actual picker navigation unavailable'
  tap(docs if docs is not None else root);time.sleep(.6)
 else:raise AssertionError('source not visible in Downloads')
 wait_for(lambda r:next((x for x in r.iter('node') if x.get('package')==pkg and x.get('text')=='Przetworzyć wybrany PNG?'),None),timeout=30)
 r=snapshot();messages=[x.get('text','')for x in r.iter('node') if x.get('package')==pkg]
 assert any('centralnego kwadratu bez rozciągania' in s and 'część kadru może zostać pominięta' in s and '256×256' in s for s in messages),messages
 capture('aspect074-confirm-'+name.removesuffix('.png'))
 tap(wait_for(lambda r:next((x for x in r.iter('node') if x.get('package')==pkg and x.get('resource-id')=='android:id/button1' and x.get('text','').casefold()=='generuj' and x.get('enabled')=='true' and x.get('clickable')=='true'),None),timeout=20))
def run():
 adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable');assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
 result=[];paths={}
 with tempfile.TemporaryDirectory() as td:
  for case in CASES:
   name='bob-aspect074-'+case['name']+'.png';file=Path(td)/name;raw=make(case,file);dest='/sdcard/Download/'+name
   # Only exact synthetic files in disposable guest; no overwrite of existing content.
   check=subprocess.run(['adb','shell','test','-e',dest],capture_output=True,timeout=15);assert check.returncode==1 and not check.stdout and not check.stderr
   adb('push',str(file),dest);adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+dest);paths[case['name']]=(name,dest,raw)
  try:
   adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI');tap(node('Narzędzia i ustawienia'));choose_size()
   assert latest() is None and not published()
   for case in CASES:
    name,dest,raw=paths[case['name']];prev=latest();before=published();picker(name)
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
   for _,dest,raw in paths.values():assert adb('exec-out','cat',dest)==raw
   assert not any(n.endswith(('.gguf','.gguf.part'))for n in adb('shell','run-as',pkg,'find','files','-type','f').decode().splitlines())
   print('PASS ASPECT074 actual Android UI six exact map sets, ART square baseline bytes, crop disclosure, partial alpha held, source immutable')
  finally:
   adb('shell','am','force-stop',pkg)
   for _,dest,_ in paths.values():adb('shell','rm','-f',dest)
if __name__=='__main__':
 assert os.getenv('BOB_ASPECT074_REVIEWED_NATIVE_GATE')=='1'
 try:run()
 except BaseException:
  try:capture('aspect074-first-failure')
  except Exception:pass
  raise
