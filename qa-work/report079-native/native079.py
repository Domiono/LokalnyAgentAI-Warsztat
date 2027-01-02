"""One disposable owned x86 API35 generated report app; no Bob mobile host UI claim."""
import os,sys,time,json,re,shlex,hashlib,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from picker079 import inspect,PKGS,box
H=lambda b:hashlib.sha256(b).hexdigest()
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_QA_REPORT079')=='1'
gate=Path(os.environ['RUNNER_TEMP']).resolve()/'bob-report079-android';proof=Path(sys.argv[2]).resolve(strict=True)
case=sys.argv[1];assert case in ('equipment','measurements','greenhouse') and proof.name=='result' and proof.parent==Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True)
c=json.loads((Path(__file__).parent/'locked-native079.json').read_bytes())[case]
build=json.loads((gate/'generated-build.json').read_bytes());pkg=build['package'];activity=pkg+'/pl.bob.collection.CollectionReportActivity079'
assert re.fullmatch(r'pl\.bob\.report\.f[a-f0-9]{12}',pkg) and build['case']==case and build['permissions']==[] and build['compiled_on_host'] and not build['phone_compiler'] and not build['runtime_rows_in_source_or_apk']
adbexe=Path(os.environ['ANDROID_HOME'])/'platform-tools/adb';serial='emulator-5554';assert os.environ['ANDROID_SERIAL']==serial
def adb(*args,timeout=35):return subprocess.check_output([str(adbexe),'-s',serial,*map(str,args)],timeout=timeout)
def text(*args,timeout=35):return adb(*args,timeout=timeout).decode('utf-8','strict').replace('\r','').strip()
def need(v,msg='HOLD exact QA control'):
 if not v:raise AssertionError(msg)
need(text('emu','avd','name')=='bobprintreportqa\nOK' and text('shell','getprop','ro.build.version.sdk')=='35' and text('shell','getprop','ro.product.cpu.abi')=='x86_64','guest identity')
def foreground():
 t=text('shell','dumpsys','activity','activities');found=set(re.findall(r'(?:mResumedActivity|topResumedActivity)[:=]\s*ActivityRecord\{[^\n]*?\bu\d+\s+([A-Za-z0-9._]+)/(?:[A-Za-z0-9._]+)',t))
 need(len(found)==1,'ambiguous foreground package');return next(iter(found))
ui_path='/sdcard/BobQA-report079-ui.xml';need(text('shell','test ! -e '+ui_path+' && echo absent')=='absent')
def dump():
 adb('shell','uiautomator','dump',ui_path,timeout=20);b=adb('exec-out','cat',ui_path,timeout=20);need(0<len(b)<=250000,'UI bound');return b,ET.fromstring(b)
def capture(name):
 b,_=dump();(proof/(name+'.xml')).write_bytes(b)
def wait(fn,timeout=35):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  try:
   b,r=dump();value=fn(b,r)
   if value is not None:return value
  except (subprocess.CalledProcessError,subprocess.TimeoutExpired,ET.ParseError):pass
  time.sleep(.25)
 raise AssertionError('timeout exact UI observation')
def visible(n):return box(n) is not None
def matches(n,label,cls,partial=False):
 if n.get('package')!=pkg or not visible(n) or (cls is not None and n.get('class')!=cls):return False
 vals=(n.get('text',''),n.get('content-desc',''))
 if partial:return any(label in t for t in vals)
 return any(label==t or (cls=='android.widget.Button' and label.casefold()==t.casefold()) for t in vals)
def find(r,label,cls=None,partial=False):
 ns=[n for n in r.iter('node') if matches(n,label,cls,partial)];return ns[0] if len(ns)==1 else None
def scroll(r,direction):
 need(foreground()==pkg,'scroll owner')
 views=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)]
 if len(views)!=1:return False
 x,y,X,Y=box(views[0]);need(Y-y>=100);a=y+(Y-y)//4;b=y+(Y-y)*3//4
 adb('shell','input','swipe',(x+X)//2,b if direction>0 else a,(x+X)//2,a if direction>0 else b,250);time.sleep(.25);need(foreground()==pkg);return True
def at(label,cls=None,partial=False):
 need(foreground()==pkg,'locate owner')
 for direction in (1,-1):
  for _ in range(10):
   _,r=dump();n=find(r,label,cls,partial)
   if n is not None:return n
   if not scroll(r,direction):break
 return wait(lambda b,r:find(r,label,cls,partial) if foreground()==pkg else None)
def tap_box(b):
 x,y,X,Y=b;adb('shell','input','tap',(x+X)//2,(y+Y)//2)
def button(label):
 n=at(label,'android.widget.Button');old=box(n);_,r=dump();fresh=find(r,label,'android.widget.Button')
 need(foreground()==pkg and fresh is not None and box(fresh)==old and fresh.get('enabled')=='true' and fresh.get('clickable')=='true','button owner/bounds');tap_box(old)
def fields(r):
 return {n.get('content-desc'):n.get('text','') for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.EditText' and visible(n) and n.get('content-desc')}
def focused(r,label):
 ns=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.EditText' and n.get('focused')=='true' and visible(n)]
 return ns[0] if len(ns)==1 and ns[0].get('content-desc')==label else None
def enter(label,value):
 need(re.fullmatch(r'[A-Za-z0-9 ._=-]{1,200}',value) is not None,'locked ASCII native input')
 n=at(label,'android.widget.EditText');old=box(n);_,r=dump();fresh=find(r,label,'android.widget.EditText');need(foreground()==pkg and fresh is not None and box(fresh)==old,'field owner')
 before=fields(r);tap_box(old);wait(lambda b,r:focused(r,label) if foreground()==pkg else None)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 wait(lambda b,r:focused(r,label) if foreground()==pkg and focused(r,label) is not None and focused(r,label).get('text','')=='' else None)
 for i in range(0,len(value),60):
  _,r=dump();need(foreground()==pkg and focused(r,label) is not None,'focus before input')
  adb('shell','input','text',shlex.quote(value[i:i+60].replace(' ','%s')))
 def done(b,r):
  n=focused(r,label)
  if foreground()!=pkg or n is None or n.get('text')!=value:return None
  after=fields(r);need(all(after[k]==v for k,v in before.items() if k!=label and k in after),'other visible field changed');return n
 wait(done)
 ime=text('shell','dumpsys','input_method')
 if re.search(r'\bmInputShown=true\b',ime):
  need(foreground()==pkg);adb('shell','input','keyevent','4');time.sleep(.3);need(foreground()==pkg,'IME back owner')
 need(at(label,'android.widget.EditText').get('text')==value,'input exact')
 print('PASS exact focused synthetic field',label,'bytes',len(value.encode()),flush=True)
def absence(label):
 need(foreground()==pkg);seen=0
 for direction in (1,-1):
  last=None
  for _ in range(12):
   b,r=dump();need(find(r,label,'android.widget.Button') is None,'stale PDF save still visible')
   v=H(b)
   if v==last:break
   last=v;seen+=1
   if not scroll(r,direction):break
 need(seen>=1)
def network():
 d={k:text('shell','settings','get','global',k) for k in ('airplane_mode_on','wifi_on','mobile_data')};need(d=={'airplane_mode_on':'1','wifi_on':'0','mobile_data':'0'},'network isolation '+json.dumps(d));return d
# Marker must be uniquely visible and exact bytes in every allowed owned public directory, no navigation guesses.
dirs=('Download','Documents','Documents/BobQA');marker='BobReport079Marker_'+{'equipment':'Equipment0000001','measurements':'Measure000000001','greenhouse':'Greenhouse000001'}[case]+'.pdf'
need(re.fullmatch(r'BobReport079Marker_[A-Za-z0-9]{16}\.pdf',marker) is not None)
mark_bytes=b'%PDF-1.4\n% synthetic only, never opened\n';local=gate/'marker.pdf';local.write_bytes(mark_bytes)
for d in dirs:
 adb('shell','mkdir','-p','/sdcard/'+d)
 path='/sdcard/'+d+'/'+marker;need(text('shell','test ! -e '+path+' && echo absent')=='absent')
 adb('push',local,path);need(adb('exec-out','cat',path)==mark_bytes)
prefix='BobReport079_'+case+'_';saved={}
def known_inventory():
 inv={}
 for d in dirs:
  p='/sdcard/'+d;need(adb('exec-out','cat',p+'/'+marker)==mark_bytes,'owned marker changed')
  for path in text('shell','find',p,'-maxdepth','1','-type','f','-name',shlex.quote(prefix+'*.pdf')).splitlines():
   need(path.startswith(p+'/') and '/' not in path[len(p)+1:] and re.fullmatch(re.escape(prefix)+r'[A-Za-z0-9 _()]+\.pdf',path[len(p)+1:]) is not None,'unexpected synthetic output name')
   inv[path]=H(adb('exec-out','cat',path))
 return inv
need(known_inventory()=={},'output not fresh before UI')
device=text('shell','getprop','ro.product.model')
def scope(b,r,typing=False):
 owner=foreground()
 if owner not in PKGS:return None
 s=inspect(b,owner,marker,typing=typing,device=device)
 return s if s is not None and s.marker_verified else None
def stable_scope(typing=False):
 first=wait(lambda b,r:scope(b,r,typing),timeout=30);b,r=dump();second=scope(b,r,typing)
 need(second==first,'picker scope not stable');need(known_inventory()==saved,'source output inventory changed unexpectedly');return second
def pick_cancel():
 button('Zapisz przygotowany PDF');s=stable_scope();capture('cancel-picker')
 for _ in range(4):
  if foreground()==pkg:break
  need(foreground()==s.owner,'cancel escaped picker owner');adb('shell','input','keyevent','4');time.sleep(.3)
 need(foreground()==pkg and known_inventory()==saved,'cancel changed outputs')
def expected_lines(e,title):
 blocks=[]
 for idx,row in enumerate(e['rows'],1):
  b=['Pozycja '+str(idx)]
  for label,value in zip(e['headers'],row):
   t=label+': '+value;b.extend(t[i:i+76] for i in range(0,len(t),76))
  blocks.append(b)
 if not blocks:blocks=[['Brak pozycji']]
 if e['summary']:
  tail=['Podsumowanie']
  for l,v in e['summary']:
   t=l+': '+v;tail.extend(t[i:i+76] for i in range(0,len(t),76))
  blocks.append(tail)
 pages=[]
 for b in blocks:
  if not pages or len(pages[-1])+len(b)+1>44:pages.append(list(b))
  else:pages[-1].extend(['']+b)
 return [[title,e['view'],*[t for t in p if t],f'Strona {i+1} / {len(pages)}'] for i,p in enumerate(pages)]
def verify_pdf(p,e,label):
 data=adb('exec-out','cat',p);need(8<len(data)<=4000000 and data.startswith(b'%PDF-'),'real PDF bytes')
 f=gate/(label+'.pdf');need(not f.exists());f.write_bytes(data)
 info=subprocess.check_output(['pdfinfo',str(f)],timeout=20).decode();pages=expected_lines(e,c['report']['title'])
 need(re.search(r'^Pages:\s+'+str(len(pages))+r'\s*$',info,re.M) and re.search(r'^Page size:\s+595 x 842 pts',info,re.M),'actual A4 page count/size')
 out=subprocess.check_output(['pdftotext','-raw','-enc','UTF-8',str(f),'-'],timeout=20).decode('utf-8','strict')
 observed=[[v for v in x.splitlines() if v] for x in out.split('\f') if x.strip()];need(observed==pages,'PDF text mismatch, actual lines '+json.dumps(observed,ensure_ascii=False)[:2000])
 (proof/(label+'-pdf-text.txt')).write_text(out);r={'label':label,'bytes':len(data),'sha256':H(data),'pages':len(pages),'text_sha256':H(out.encode()),'actual_exact_text':True,'public_path':p};(proof/(label+'-pdf-proof.txt')).write_text(json.dumps(r,sort_keys=True));return r
def export(label,e):
 name=prefix+label+'.pdf';button('Zapisz przygotowany PDF');s=stable_scope();tap_box(s.edit)
 # Clear and type only with exact picker field focus, stable owner/root and marker.
 t=stable_scope(True);need(t.owner==s.owner and t.public_dir==s.public_dir)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');t=stable_scope(True);need(t.filename=='','picker clear')
 adb('shell','input','text',name);t=stable_scope(True);need(t.filename==name,'picker name exact')
 ime=text('shell','dumpsys','input_method')
 if re.search(r'\bmInputShown=true\b',ime):
  need(foreground()==s.owner);adb('shell','input','keyevent','4');time.sleep(.3)
 s=stable_scope();need(s.filename==name and s.public_dir==t.public_dir,'final picker path')
 capture(label+'-save-picker');s=stable_scope();need(s.filename==name)
 tap_box(s.save);wait(lambda b,r:True if foreground()==pkg else None)
 new=known_inventory();need(all(new.get(k)==v for k,v in saved.items()) and len(new)==len(saved)+1,'prior output changed/new count')
 p='/sdcard/'+s.public_dir+'/'+name;need(p in new and p not in saved,'exact actual filename')
 at('PDF zapisany i odczytany kontrolnie: '+name);receipt=verify_pdf(p,e,label);need(new[p]==receipt['sha256']);saved.update(new);return receipt
def query(params,e):
 for f in c['graph']['parameters']:enter('Filtr: '+f['label'],params[f['id']])
 button('Oblicz widoki');at('Widoki obliczone z '+str(len(c['rows']))+' zapisanych wpisów.')
 button('Przygotuj PDF z zapisanych wpisów');at('PDF przygotowany w pamięci. Niczego jeszcze nie zapisano.')
 detail=c['report']['title']+' — '+str(len(e['rows']))+' wybranych zapisanych pozycji, '+str(len(expected_lines(e,c['report']['title'])))+' stron A4. PDF obejmuje cały wybrany widok; nie jest to podgląd pierwszych 20 pozycji. Tylko lokalny zapis, bez drukowania.'
 at(detail);need(known_inventory()==saved,'prepare wrote public file')
def start():
 adb('shell','am','start','-W','-n',activity);wait(lambda b,r:True if foreground()==pkg else None)
def count(n):at('Liczba zapisanych wpisów: '+str(n))
receipts=[]
try:
 need(network()=={'airplane_mode_on':'1','wifi_on':'0','mobile_data':'0'})
 start();count(0);button('Dodaj wpis');at('Nie potwierdziłem operacji. Nie nadpisuję niepotwierdzonych danych.')
 adb('shell','am','force-stop',pkg);start();count(0)
 for i,row in enumerate(c['rows'],1):
  for f,v in zip(c['graph']['fields'],row):enter('Wpis: '+f['label'],v)
  for f,v in zip(c['graph']['fields'],row):need(at('Wpis: '+f['label'],'android.widget.EditText').get('text')==v,'pre-submit exact other field')
  button('Dodaj wpis');at('Wpis zapisany i odczytany kontrolnie. Liczba zapisanych wpisów: '+str(i))
 query(c['parameters'],c['expected']);pick_cancel();receipts.append(export('first',c['expected']))
 # Runtime restart clears volatile report state; stored rows remain.
 adb('shell','am','force-stop',pkg);start();count(len(c['rows']));absence('Zapisz przygotowany PDF')
 if case=='greenhouse':
  query(c['parameters'],c['expected']);enter('Filtr: Stan do wyboru',c['next_parameters']['p1']);absence('Zapisz przygotowany PDF');need(known_inventory()==saved,'stale filter wrote')
  query(c['next_parameters'],c['next_expected']);receipts.append(export('changed',c['next_expected']))
 else:
  query(c['parameters'],c['expected']);receipts.append(export('restart',c['expected']))
 need(known_inventory()==saved and len(saved)==2);need(network()=={'airplane_mode_on':'1','wifi_on':'0','mobile_data':'0'})
 result={'case':case,'status':'PASS_GENERATED_REPORT079_NATIVE_PDF_SAF','receipts':receipts,'source_sha':build['source_sha'],'apk_sha':build['apk_sha'],'record_count':len(c['rows']),'cancel_no_public_file':True,'restart_no_replay':True,'prior_files_unchanged':True,'actual_pdf_text_and_pages':True,'network':network(),'parameter_edit_stale_save_absent':case=='greenhouse','runtime_values_in_source':False,'printing_invoked':False,'phone_compiler':False,'bob_android_host_ui':False}
 (proof/'native-report-summary.txt').write_text(json.dumps(result,sort_keys=True));print(json.dumps(result,sort_keys=True))
except BaseException:
 try:capture('first-failure-ui')
 except Exception:pass
 raise
finally:
 # Only disposable exact known UI dump path, never remove generated user-like output files.
 adb('shell','rm','-f',ui_path)
