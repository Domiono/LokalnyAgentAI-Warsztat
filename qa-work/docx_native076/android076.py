"""Actual marker-owned file selection via visible DocumentsUI; no URI injection."""
import hashlib,json,os,re,shlex,time,urllib.parse,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,dump,wait_for,tap,OUT
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
PKG='pl.localagent.ai.bob'; ACT=PKG+'/pl.localagent.ai.MainActivity'
PICKER_PKGS={'com.google.android.documentsui','com.android.documentsui'}
STEM='BobQA076-DOCX-native'; ROOT='/sdcard/Documents/'+STEM
src=Path(__file__).parent; gold=json.loads((src/'gold.json').read_text())
def match(r,p):
 ns=[n for n in r.iter('node') if p(n) and n.get('enabled')=='true' and re.fullmatch(r'\[\d+,\d+\]\[\d+,\d+\]',n.get('bounds','')) and (lambda b:b[2]>b[0] and b[3]>b[1])(list(map(int,re.findall(r'\d+',n.get('bounds')))))]
 return ns[0] if len(ns)==1 else None
def bob(n):return n.get('package')==PKG
def picker(n):return n.get('package') in PICKER_PKGS
def resumed_package(raw):
 for key in ('topResumedActivity','mResumedActivity'):
  pkgs=set(re.findall(r'(?m)^\s*'+key+r'\s*[:=]\s*ActivityRecord\{[^\n]*?\bu\d+\s+([A-Za-z0-9_.]+)/',raw))
  if pkgs:
   assert len(pkgs)==1,'ambiguous foreground activity';return next(iter(pkgs))
 raise AssertionError('no observed resumed activity')
def foreground():return resumed_package(adb('shell','dumpsys','activity','activities').decode('utf-8','strict'))
def current_node(predicate,allowed,timeout=45):
 def locate(r):
  pkg=foreground()
  return match(r,lambda n:n.get('package')==pkg and pkg in allowed and predicate(n))
 return wait_for(locate,timeout=timeout)
def click_node(predicate,allowed,timeout=45):
 n=current_node(predicate,allowed,timeout)
 pkg=foreground();assert pkg in allowed and pkg==n.get('package')
 # Re-observe the unique accessible node and current bounds immediately before tap.
 now=match(ET.fromstring(dump()),lambda x:x.get('package')==pkg and predicate(x))
 assert now is not None and foreground()==pkg,'stale/ambiguous click target'
 assert all(now.get(k)==n.get(k) for k in ('package','resource-id','class','text','content-desc','bounds')),'changed click target'
 tap(now)
def text_pred(t,p):
 return lambda n:p(n) and (n.get('text')==t or n.get('content-desc')==t or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==t.casefold()))
def text(t,p=bob):
 return current_node(text_pred(t,p),{PKG} if p is bob else PICKER_PKGS)
def seen(t):return any(bob(n) and (n.get('text')==t or n.get('content-desc')==t) for n in ET.fromstring(dump()).iter('node'))
def click(t):click_node(text_pred(t,bob),{PKG})
def prefs_raw():
 # Actual fresh app may have no prefs file until first accepted chat turn.
 state=adb("shell","run-as",PKG,"sh","-c",shlex.quote("if test -f shared_prefs/private_agent.xml; then printf present; elif test ! -e shared_prefs/private_agent.xml; then printf absent; else exit 7; fi")).strip()
 assert state in (b"present",b"absent")
 return adb("exec-out","run-as",PKG,"cat","shared_prefs/private_agent.xml") if state==b"present" else b"<map />"
def history():
 r=ET.fromstring(prefs_raw())
 e=r.find("string[@name='chat_history']")
 return json.loads(e.text) if e is not None else []
def trace():
 lines=adb('logcat','-d','-s','BobDocxQA076:I','*:S').decode().splitlines();out=[]
 for line in lines:
  m=re.search(r'\b(selected|opened|read|receipt|persisted|notpersisted) (content://\S+) (\d+)\s*([a-f0-9]{64})?\s*$',line)
  if m:
   st,uri,size,sha=m.groups();d=urllib.parse.unquote(uri);assert d in [f'content://com.android.externalstorage.documents/document/primary:Documents/{STEM}/{x}/protokol.docx' for x in 'AB']
   out.append([st,uri,int(size),sha or ''])
 return out
def event(st,child):
 return [x for x in trace() if x[0]==st and '/'+child+'/' in urllib.parse.unquote(x[1])]
def root_pred(n):return picker(n) and n.get('content-desc') in ('Show roots','Open navigation drawer')
def root_button():return current_node(root_pred,PICKER_PKGS)
def choose_root():
 click_node(root_pred,PICKER_PKGS)
 model=adb('shell','getprop','ro.product.model').decode().strip();device=adb('shell','settings','get','global','device_name').decode().strip()
 labels={x for x in ['Internal storage','Internal shared storage',model,device] if x and x!='null'}
 predicate=lambda n:picker(n) and n.get('text') in labels and n.get('resource-id','').endswith(('/title','/root_name'))
 root=current_node(predicate,PICKER_PKGS,30);label=root.get('text')
 click_node(lambda n:predicate(n) and n.get('text')==label,PICKER_PKGS,30)
 return label
def stage_visible(label):
 # Require exact visible breadcrumb or header (not an unrelated file row).
 def loc(r):
  pkg=foreground();assert pkg in PICKER_PKGS
  b=match(r,lambda n:n.get('package')==pkg and n.get('resource-id','').endswith('/breadcrumb_text') and n.get('text')==label)
  h=match(r,lambda n:n.get('package')==pkg and n.get('resource-id','').endswith('/header_title') and n.get('text') in ('Files in '+label,label))
  return b if b is not None else h
 wait_for(loc,timeout=30)
def title(t):
 predicate=lambda n:picker(n) and n.get('text')==t and n.get('resource-id','').endswith(('/title','/display_name'))
 for i in range(8):
  pkg=foreground();assert pkg in PICKER_PKGS
  r=ET.fromstring(dump());assert foreground()==pkg
  n=match(r,lambda n:n.get('package')==pkg and predicate(n))
  if n is not None:click_node(predicate,PICKER_PKGS,20);return
  box=match(r,lambda n:n.get('package')==pkg and n.get('resource-id','').endswith('/dir_list'))
  if box is None:break
  a,b,c,d=map(int,re.findall(r'\d+',box.get('bounds')));x=(a+c)//2;assert d-b>100
  fresh=match(ET.fromstring(dump()),lambda n:n.get('package')==pkg and n.get('resource-id')==box.get('resource-id'))
  assert fresh is not None and fresh.get('bounds')==box.get('bounds') and foreground()==pkg
  adb('shell','input','swipe',str(x),str(d-35),str(x),str(b+35),'300');time.sleep(.4)
 click_node(predicate,PICKER_PKGS,20)
def open_picker():
 click('Dodaj dokument DOCX');root_button()
def cancel_picker():
 root=root_button();assert root.get('package')==foreground() and foreground() in PICKER_PKGS
 adb('shell','input','keyevent','4')
def select(child):
 assert child in 'AB';verify_marker()
 open_picker();label=choose_root();stage_visible(label)
 for x in ('Documents',STEM,child):title(x);stage_visible(x)
 title('protokol.docx');text('Odczytać dokument DOCX?');verify_marker()
def grants(child):
 package=adb('shell','cmd','package','list','packages','-U',PKG).decode();m=re.search(r'(?m)^package:'+re.escape(PKG)+r' uid:(\d+)\s*$',package);assert m
 found=[]
 for command in [('shell','dumpsys','uri_grants'),('shell','dumpsys','activity','permissions')]:
  try:data=adb(*command).decode()
  except Exception:continue
  uid=None
  for line in data.splitlines():
   u=re.search(r'\bUID\s+(\d+)\s+holds',line,re.I)
   if u:uid=u.group(1)
   if uid!=m.group(1):continue
   if 'content://com.android.externalstorage.documents/document/' in line and f'primary:Documents/{STEM}/{child}/protokol.docx' in urllib.parse.unquote(line):
    found.append(line.strip())
  if found:break
 assert found,found
 assert event('notpersisted',child) and not event('persisted',child)
 # Actual adapter's selected observation occurs only after system checkUriPermission READ success.
 # OS dump independently supplies app UID + exact returned URI; modes may appear on another line.
 assert all(not re.search(r'\bpersisted=0x[1-9a-f]',x,re.I) for x in found)
 return found
def save_ui(label,raw):
 b=raw.encode('utf-8');assert 0<len(b)<=32768
 (OUT/('native-runtime/'+label+'.txt')).write_bytes(b)
def verify_preview(child):
 g=gold[child.lower()];text('Podgląd dokumentu DOCX')
 raw=dump();r=ET.fromstring(raw)
 # One selectable TextView contains all three exact physical body blocks.
 n=match(r,lambda n:bob(n) and ('SHA-256: '+g['sha']) in n.get('text','') and all(b['location']+' [segment '+str(b['explicit_page_start'])+'–'+str(b['explicit_page_end'])+']\n'+b['text'] in n.get('text','') for b in g['blocks']))
 assert n is not None
 assert len(event('opened',child))==len(event('read',child))==len(event('receipt',child))==1
 assert event('read',child)[0][2:]==[g['bytes'],g['sha']]
 assert event('receipt',child)[0][2:]==[g['bytes'],g['receipt_sha']]
 save_ui('preview-'+child,raw)
CANON='/storage/emulated/0/Documents';MARKER=CANON+'/'+STEM
def canonical(path):return adb('shell','readlink','-f',path).decode().strip()
def source_hash(child):
 assert child in 'AB';p=ROOT+'/'+child+'/protokol.docx'
 assert canonical(p)==MARKER+'/'+child+'/protokol.docx' and adb('shell','test','-f',p)==b'' and adb('shell','test','!','-L',p)==b''
 return hashlib.sha256(adb('exec-out','cat',p)).hexdigest()
def verify_marker():
 assert canonical('/sdcard/Documents')==CANON and canonical(ROOT)==MARKER
 for x in 'AB':
  assert canonical(ROOT+'/'+x)==MARKER+'/'+x and adb('shell','test','-d',ROOT+'/'+x)==b'' and adb('shell','test','!','-L',ROOT+'/'+x)==b''
  assert source_hash(x)==gold[x.lower()]['sha']
owned=False;proof={'checks':[]}
def check(name):
 proof['checks'].append(name);proof['trace']=trace()
 (OUT/'native-runtime/docx076-proof.txt').write_text(json.dumps(proof,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
 print('PASS '+name,flush=True)
(OUT/'native-runtime').mkdir(parents=True,exist_ok=True)
try:
 assert canonical('/sdcard/Documents')==CANON and adb('shell','test','-d',CANON)==b''
 assert adb('shell','test','!','-e',ROOT)==b'' and adb('shell','test','!','-L',ROOT)==b''
 adb('shell','mkdir',ROOT);owned=True
 assert canonical(ROOT)==MARKER and adb('shell','test','!','-L',ROOT)==b''
 adb('shell','mkdir',ROOT+'/A',ROOT+'/B')
 for x in 'AB':
  p=src/f'fixture-{x.lower()}.docx';assert hashlib.sha256(p.read_bytes()).hexdigest()==gold[x.lower()]['sha'];adb('push',str(p),ROOT+'/'+x+'/protokol.docx');assert source_hash(x)==gold[x.lower()]['sha']
 verify_marker()
 adb('logcat','-c')
 adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
 assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
 adb('shell','am','start','-W','-n',ACT);text('Dodaj dokument DOCX');before=history()
 open_picker();cancel_picker();text('Dodaj dokument DOCX');assert not trace() and history()==before
 check('actual picker cancellation without selected receipt/read')
 select('A');proof['grant_A']=grants('A');assert len(event('selected','A'))==1 and not event('opened','A')
 click('Anuluj');text('Dodaj dokument DOCX');assert not event('opened','A') and history()==before
 check('actual selected grant and explicit read cancellation zero open')
 select('A');assert len(event('selected','A'))==2 and not event('opened','A')
 click('Odczytaj dokument');verify_preview('A');click('Zachowaj kontekst');text('Podgląd DOCX');assert history()==before
 check('actual A read exact bytes and complete paragraph/table receipt; accepted only volatile')
 open_picker();cancel_picker();text('Podgląd DOCX');assert len(event('opened','A'))==1 and history()==before
 check('cancel new picker preserves accepted A context')
 select('B');proof['grant_B']=grants('B');assert not event('opened','B');click('Odczytaj dokument');verify_preview('B');click('Zachowaj kontekst');text('Podgląd DOCX')
 click('Podgląd DOCX');text('Zachowany odczyt DOCX');r=ET.fromstring(dump());assert any(gold['b']['sha'] in n.get('text','') for n in r.iter('node')) and not any(gold['a']['sha'] in n.get('text','') for n in r.iter('node'));click('Zamknij')
 assert history()==before
 check('actual same basename B distinct selected URI/bytes replaces old A receipt')
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);text('Dodaj dokument DOCX');assert not seen('Podgląd DOCX') and not seen('Zakończ DOCX') and history()==before
 assert len(event('opened','A'))==len(event('opened','B'))==1
 for x in 'AB':assert source_hash(x)==gold[x.lower()]['sha']
 raw=prefs_raw()
 for g in gold.values():assert g['sha'].encode() not in raw and g['blocks'][0]['text'].encode() not in raw
 save_ui('restart',dump())
 check('actual restart retires volatile context, no extra read/history or source mutation')
finally:
 if owned:
  verify_marker() # hold cleanup if any unexpected path/file replacement; guest still owned/reaped
  adb('shell','rm','-f',ROOT+'/A/protokol.docx',ROOT+'/B/protokol.docx')
  adb('shell','rmdir',ROOT+'/A',ROOT+'/B',ROOT);assert adb('shell','test','!','-e',ROOT)==b''
  proof['marker_cleanup']=True
  (OUT/'native-runtime/docx076-proof.txt').write_text(json.dumps(proof,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print('PASS actual Android DOCX selected-document lifecycle, two exact source receipts, cancel, replacement, restart and cleanup')
