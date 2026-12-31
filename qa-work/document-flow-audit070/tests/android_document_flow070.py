"""One-shot actual disposable Android API35 app UI, real DocumentsUI and exact SAF bytes."""
import base64,io,json,os,re,shlex,tempfile,time,zipfile,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
ROOT=Path(__file__).resolve().parents[1];APPS=ROOT/'artifacts';DIR='/sdcard/Documents'
V=json.loads((ROOT/'TEST-VECTORS.json').read_text())
def decode(x):
 raw=base64.b64decode(x['base64'],validate=True);assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'];return raw
FILES={n:decode(x) for n,x in V['files'].items()}
def bounds(n):
 v=[int(x) for x in re.findall(r'\d+',n.get('bounds',''))];return v if len(v)==4 and v[2]>v[0] and v[3]>v[1] else None
def visible(n):return bounds(n) is not None
def unique(nodes):
 ns=list(nodes);return ns[0] if len(ns)==1 else None
def one(r,p):return unique(n for n in r.iter('node') if visible(n) and p(n))
def app_button(root,pkg,text):
 return one(root,lambda x:x.get('package')==pkg and x.get('class')=='android.widget.Button' and x.get('enabled')=='true' and x.get('text','').casefold()==text.casefold())
def button(pkg,text):tap(wait_for(lambda r:app_button(r,pkg,text)))
def app_text(pkg,text):
 return wait_for(lambda r:one(r,lambda n:n.get('package')==pkg and n.get('text')==text))
def docs(n):return 'documentsui' in n.get('package','')
def title(n,name):return docs(n) and n.get('text')==name and n.get('resource-id')=='android:id/title'
def header(r):
 return one(r,lambda n:docs(n) and n.get('resource-id','').endswith('/header_title') and n.get('text')=='Files in Documents')
def picker_primary():
 # Reuse known actual DocumentsUI root pattern from Bob's SAF collision test.
 if header(ET.fromstring(dump())) is not None:return
 tap(wait_for(lambda r:one(r,lambda n:docs(n) and n.get('content-desc') in ('Show roots','Open navigation drawer'))))
 model=adb('shell','getprop','ro.product.model').decode().strip();device=adb('shell','settings','get','global','device_name').decode().strip()
 labels={x for x in ('Internal storage','Internal shared storage',model,device) if x and x!='null'}
 tap(wait_for(lambda r:one(r,lambda n:docs(n) and n.get('text') in labels)))
 tap(wait_for(lambda r:one(r,lambda n:docs(n) and n.get('text')=='Documents' and not n.get('resource-id','').endswith('/breadcrumb_text'))))
 wait_for(header)
def listing(r):return one(r,lambda n:docs(n) and n.get('resource-id','').endswith(':id/dir_list'))
def swipe(n,direction):
 x1,y1,x2,y2=bounds(n);x=(x1+x2)//2;low=y1+(y2-y1)//4;high=y2-(y2-y1)//4
 start,end=(high,low) if direction==1 else (low,high)
 adb('shell','input','swipe',str(x),str(start),str(x),str(end),'450');time.sleep(.7)
def selectable_file(tree,filename):
 target=one(tree,lambda n:title(n,filename))
 if target is None:return None
 row=unique(n for n in tree.iter('node') if docs(n) and n.get('resource-id','').endswith('/item_root') and any(c is target for c in n.iter('node')))
 if row is None or row.get('enabled')!='true' or row.get('clickable')!='true' or target.get('enabled')!='true':
  raise AssertionError('Exact filename visible but disabled/not selectable: '+filename)
 return target
def choose_file(filename):
 picker_primary();wait_for(listing)
 view=one(ET.fromstring(dump()),lambda n:docs(n) and n.get('content-desc')=='List view')
 if view is not None:tap(view);time.sleep(1)
 for direction in (1,-1):
  for _ in range(8):
   tree=ET.fromstring(dump());target=selectable_file(tree,filename)
   if target is not None:tap(target);return
   grid=listing(tree)
   if grid is None or grid.get('scrollable')!='true':break
   swipe(grid,direction)
 capture('picker-missing-'+filename.split('.')[0]);raise AssertionError('Exact filename not visible: '+filename)
def pick(label,filename,pkg,replace=False):
 button(pkg,('Wybrano: ' if replace else 'Wybierz: ')+label);choose_file(filename)
 wait_for(lambda r:app_button(r,pkg,'Wybrano: '+label))
def process(pkg):
 button(pkg,'Przetwórz');app_text(pkg,'Wyniki przetworzone lokalnie. Eksport CSV neutralizuje komórki formuł apostrofem.')
def norm(s):return ' '.join(s.split())
def result_in(root,pkg,label,preview):
 # Only actual adjacent native title/body TextViews in same result parent.
 # XML platform may normalize newline attributes; export separately checks
 # exact bytes and paragraph breaks.
 matches=[]
 for parent in root.iter('node'):
  rows=[n for n in parent if n.tag=='node' and n.get('package')==pkg]
  for a,b in zip(rows,rows[1:]):
   if a.get('class')=='android.widget.TextView' and a.get('text')==label and visible(a) and b.get('class')=='android.widget.TextView' and visible(b) and norm(b.get('text',''))==norm(preview):matches.append(b)
 return unique(matches)
def read_result(pkg,label,preview):
 for d in (1,-1):
  for i in range(7):
   root=ET.fromstring(dump());found=result_in(root,pkg,label,preview)
   if found is not None:return found
   scroll=one(root,lambda n:n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true')
   if scroll is None:break
   swipe(scroll,d)
 capture('result-missing-'+str(hashlib.sha256(label.encode()).hexdigest()[:8]));raise AssertionError('Exact visible typed result missing: '+label)
def current_files():
 return set(x for x in adb('shell','find',DIR,'-maxdepth','1','-type','f','-name',shlex.quote('bobdoc070-*')).decode().splitlines() if x.startswith(DIR+'/bobdoc070-'))
def read_path(path):
 assert path.startswith(DIR+'/bobdoc070-') and '/' not in path[len(DIR)+1:]
 with tempfile.TemporaryDirectory() as td:
  local=Path(td)/'result.bin';adb('pull',path,str(local));return local.read_bytes()
def export(pkg,result,name,collision=False):
 label=result['label'];fmt=result['format'];expected=decode(result['export'])
 before=current_files();button(pkg,'Zapisz '+label+' ('+fmt.upper()+')');picker_primary()
 field=wait_for(lambda r:one(r,lambda n:docs(n) and n.get('class')=='android.widget.EditText' and n.get('enabled')=='true'))
 tap(field);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:one(r,lambda n:docs(n) and n.get('class')=='android.widget.EditText' and n.get('text')==name))
 tap(wait_for(lambda r:one(r,lambda n:docs(n) and n.get('text','').casefold()=='save' and n.get('enabled')=='true')))
 app_text(pkg,'Nowy lokalny plik zapisany i odczytany kontrolnie.')
 after=current_files();created=after-before;assert len(created)==1 and before<=after
 path=next(iter(created))
 if collision:assert DIR+'/'+name in before and path!=DIR+'/'+name and path.endswith('.'+fmt)
 else:assert path==DIR+'/'+name
 assert read_path(path)==expected
 print('PASS actual SAF output readback',name,hashlib.sha256(expected).hexdigest(),flush=True)
def foreground(pkg):
 until=time.monotonic()+15
 while time.monotonic()<until:
  rows=adb('shell','dumpsys','activity','activities').decode('utf-8','replace').splitlines()
  if any(pkg+'/pl.localagent.ai.DocumentFlowActivity' in row for row in rows if 'mResumedActivity:' in row or 'topResumedActivity=' in row):return
  time.sleep(.25)
 raise AssertionError('Generated app not resumed')
def start(n):
 built=(APPS/f'app{n}-built.zip').read_bytes()
 with zipfile.ZipFile(io.BytesIO(built)) as z:
  proof=json.loads(z.read('build-proof.json'));apk=z.read('Bob-Document.apk')
  assert hashlib.sha256(apk).hexdigest()==proof['apk_sha'] and proof['permissions']==[] and proof['signature_verified'] and proof['test_key_ephemeral']
 path=OUT/f'app{n}.apk';path.write_bytes(apk);pkg=proof['package']
 assert b'Success' in adb('install',str(path),timeout=120)
 adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.DocumentFlowActivity');foreground(pkg)
 actual=adb('shell','dumpsys','package',pkg).decode('utf-8','replace')
 assert 'android.permission.INTERNET' not in actual and 'android.permission.WRITE_EXTERNAL_STORAGE' not in actual
 (OUT/f'app{n}-apk.sha256').write_text(proof['apk_sha'])
 return pkg
def cancellation_state(rows,pkg):
 # Require exact resumed ActivityRecord and current window, plus the picker's
 # same-task resultTo target. A system/launcher overlay or foreign app is held.
 component=pkg+'/pl.localagent.ai.DocumentFlowActivity'
 records=set(re.findall(r'^\s*(?:topResumedActivity=|mResumedActivity:|ResumedActivity:)\s*ActivityRecord\{([0-9a-f]+) u\d+ (\S+) t(\d+)\}',rows,re.M))
 if len(records)!=1:return 'hold'
 token,active,task=next(iter(records))
 if active==component:return 'app'
 allowed={'com.google.android.documentsui/com.android.documentsui.picker.PickActivity','com.android.documentsui/com.android.documentsui.picker.PickActivity'}
 if active not in allowed:return 'hold'
 focus=set(re.findall(r'^\s*mCurrentFocus=Window\{[0-9a-f]+ u\d+ (\S+)\}',rows,re.M))
 if focus!={active}:return 'hold'
 # Exact active picker Hist block, not a stale resultTo in a different task.
 hit=re.search(r'^\s*\* Hist\s+#\d+: ActivityRecord\{'+re.escape(token)+r' u\d+ '+re.escape(active)+r' t'+task+r'\}[^\r\n]*\n(.*?)(?=^\s*\* Hist\s+#\d+:|^\s*\* Task\{|\Z)',rows,re.M|re.S)
 if hit is None:return 'hold'
 body=hit.group(1)
 if not re.search(r'\blaunchedFromPackage='+re.escape(pkg)+r'(?:\s|$)',body):return 'hold'
 if not re.search(r'\bresultTo=ActivityRecord\{[0-9a-f]+ u\d+ '+re.escape(component)+r' t'+task+r'\}[^\r\n]*\bresultCode=100(?:\s|$)',body):return 'hold'
 return 'picker'
def cancel_picker(pkg):
 deadline=time.monotonic()+25;backs=0
 while time.monotonic()<deadline:
  rows=adb('shell','dumpsys','activity','activities').decode('utf-8','replace')
  state=cancellation_state(rows,pkg)
  if state=='app':
   assert backs>0
   print('PASS exact DocsUI cancel returned to app after',backs,'Back action(s)',flush=True);return
  if state=='picker' and backs<4:
   adb('shell','input','keyevent','4');backs+=1
   time.sleep(1.5)
  else:time.sleep(.4)
 raise AssertionError('Exact DocumentsUI cancel not confirmed; no foreign action')
def main():
 adb('shell','mkdir','-p',DIR)
 for name,raw in FILES.items():
  p=OUT/name;p.write_bytes(raw);adb('push',str(p),DIR+'/'+name)
  adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+DIR+'/'+name)
 for app in V['apps']:
  n=app['number'];pkg=start(n);goal=json.loads((ROOT/f'goals/app{n}.json').read_bytes());labels={x['id']:x['label'] for x in goal['nodes'] if x['op']=='file'}
  for id,name in app['inputs'].items():pick(labels[id],name,pkg)
  process(pkg)
  for output in app['outputs']:
   read_result(pkg,output['label'],output['preview'])
   if output['export']:export(pkg,output,f"bobdoc070-result{n}.{output['format']}")
  if n==1:
   # Actual duplicate-named output must be new, not overwrite the source.
   export(pkg,app['outputs'][0],'bobdoc070-notes.txt',collision=True);assert read_path(DIR+'/bobdoc070-notes.txt')==FILES['bobdoc070-notes.txt']
  if n==5:
   # Real cancellation leaves previous verified result; invalid replacement
   # clears prior data and never exposes a stale export.
   button(pkg,'Wybrano: Dokument Word');wait_for(lambda r:one(r,lambda x:docs(x) and x.get('content-desc') in ('Show roots','Open navigation drawer')))
   cancel_picker(pkg);foreground(pkg);read_result(pkg,app['outputs'][0]['label'],app['outputs'][0]['preview'])
   pick('Dokument Word',V['negative']['input'],pkg,replace=True);button(pkg,'Przetwórz');app_text(pkg,V['negative']['expected'])
   r=ET.fromstring(dump());assert not any(x.get('package')==pkg and x.get('text','').startswith('Zapisz Treść dokumentu') for x in r.iter('node'))
  capture('document-app'+str(n));print('PASS actual app UI',n,pkg,flush=True)
 for name,raw in FILES.items():assert read_path(DIR+'/'+name)==raw
 print('PASS actual five generated standalone apps TXT/CSV/DOCX/mixed/direct reader; exact SAF bytes/readback, collision/cancel/invalid hold and originals exact',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  try:capture('document-failure');(OUT/'document-activities.txt').write_bytes(adb('shell','dumpsys','activity','activities')[-131072:])
  except Exception:pass
  raise
