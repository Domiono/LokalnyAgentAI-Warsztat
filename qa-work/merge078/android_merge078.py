"""Inert future UI fixture; actual evidence only when root activates an owned guest.
Usage: python qa-work/merge078/android_merge078.py document --phase bob|generated
The 'document' positional arg only selects the exact audited helper module.
"""
import argparse,os,re,time,shlex,json,hashlib,sys,urllib.parse,xml.etree.ElementTree as ET
from pathlib import Path
from locked_gate import *
# Exact previous native helper, no invocation of its setup or injected-picker path.
import android_example077 as old
from android_example077 import adb,root,owner,bounds,visible,one,wait,tap,title,dialog,at,press,edit,choose,prefs,history,media,public_files,start,menu,OUT,PKG,ACT
from android_controls import dump,capture,last_turn
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_QA_MERGE078')=='1'
assert os.environ.get('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'bob-python'))
import program_backend071 as backend
H=lambda b:hashlib.sha256(b).hexdigest()
PICKERS=('com.android.documentsui','com.google.android.documentsui')
DIR='/sdcard/Documents/BobQA';DEVICE=adb('shell','getprop','ro.product.model').decode().strip()
assert re.fullmatch(r'[A-Za-z0-9._ -]{1,80}',DEVICE)
assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1' and adb('shell','settings','get','global','wifi_on').strip()==b'0' and adb('shell','settings','get','global','mobile_data').strip()==b'0'
MARK=b'untouched';assert len(MARK)==9
def nodes(r,pkg,txt=None,rid=None,cls=None,desc=None,enabled=True):
 return [n for n in r.iter('node') if n.get('package')==pkg and visible(n) and (txt is None or n.get('text')==txt) and (rid is None or n.get('resource-id')==rid) and (cls is None or n.get('class')==cls) and (desc is None or n.get('content-desc')==desc) and (not enabled or n.get('enabled')=='true')]
def exact(pkg,txt=None,rid=None,cls=None,desc=None,enabled=True):
 def find(r):return one(nodes(r,pkg,txt,rid,cls,desc,enabled)) if owner()==pkg else None
 n=wait(find);n2=find(root());assert n2 is not None and bounds(n2)==bounds(n);return n2
def click(pkg,**kw):tap(exact(pkg,**kw))
def button(pkg,t):
 def find(r):return one([n for n in nodes(r,pkg,cls='android.widget.Button') if n.get('text','').casefold()==t.casefold()]) if owner()==pkg else None
 n=wait(find);fresh=find(root());assert fresh is not None and bounds(n)==bounds(fresh);tap(fresh)
def wait_owner(pkg):wait(lambda r:True if owner()==pkg and any(n.get('package')==pkg for n in r.iter('node')) else None)
def picker_owner():
 return wait(lambda r:owner() if owner() in PICKERS else None)
def crumb(r,pkg):
 return [n.get('text') for n in nodes(r,pkg,rid=pkg+':id/breadcrumb_text',cls='android.widget.TextView',enabled=False)]
def owned_dir_state():
 assert adb('shell','readlink','-f',DIR).decode().strip()=='/storage/emulated/0/Documents/BobQA'
 names=adb('shell','find',DIR,'-maxdepth','1','-type','f').decode().splitlines();assert all(x.startswith(DIR+'/') and '/' not in x[len(DIR)+1:] for x in names)
 return {p[len(DIR)+1:]:adb('exec-out','cat',p) for p in names}
def require_marker():assert owned_dir_state().get('original.txt')==MARK
def file_in_scope(pkg,name,*,enabled=True):
 def find(r):
  if owner()!=pkg or crumb(r,pkg)!=[DEVICE,'Documents','BobQA']:return None
  return one(nodes(r,pkg,txt=name,rid='android:id/title',enabled=enabled))
 for direction in (1,-1):
  for _ in range(6):
   r=root();n=find(r)
   if n is not None:return n
   assert owner()==pkg and crumb(r,pkg)==[DEVICE,'Documents','BobQA']
   boxes=[n for n in nodes(r,pkg,rid=pkg+':id/dir_list',enabled=False) if n.get('scrollable')=='true']
   if len(boxes)!=1:break
   a,b,c,d=bounds(boxes[0]);y0=int(b+.30*(d-b));y1=int(b+.70*(d-b));assert d-b>=120
   rr=root();fresh=one([n for n in nodes(rr,pkg,rid=pkg+':id/dir_list',enabled=False) if n.get('scrollable')=='true'])
   assert owner()==pkg and crumb(rr,pkg)==[DEVICE,'Documents','BobQA'] and fresh is not None and bounds(fresh)==bounds(boxes[0])
   adb('shell','input','swipe',str((a+c)//2),str(y1 if direction==1 else y0),str((a+c)//2),str(y0 if direction==1 else y1),'350')
 raise AssertionError('exact visible scoped file unavailable: '+name)
def observed_folder_card(r,pkg,device,foreground,location,name,folder_mode):
 # The label itself is not clickable. Require its unique enabled item_root
 # ancestor with real bounds and exact picker identity; duplicate labels hold.
 if foreground!=pkg or pkg not in PICKERS:return None
 if location not in ([device],[device,'Documents']):return None
 if (location==[device] and name!='Documents') or (location==[device,'Documents'] and name!='BobQA'):return None
 if crumb(r,pkg)!=location:return None
 header='Files on '+device if location==[device] else 'Files in Documents'
 if len(nodes(r,pkg,txt=header,rid=pkg+':id/header_title',cls='android.widget.TextView'))!=1:return None
 if folder_mode and location==[device]:
  buttons=nodes(r,pkg,txt='USE THIS FOLDER',rid='android:id/button1',cls='android.widget.Button',enabled=False)
  if len(buttons)!=1 or buttons[0].get('enabled')!='false':return None
 # Count all visible exact title nodes, even disabled duplicates.
 labels=nodes(r,pkg,txt=name,rid='android:id/title',cls='android.widget.TextView',enabled=False)
 if len(labels)!=1 or labels[0].get('enabled')!='true':return None
 label=labels[0];parents={child:parent for parent in r.iter() for child in parent};parent=parents.get(label)
 cards=[]
 while parent is not None and parent.get('package')==pkg:
  if parent.get('resource-id')==pkg+':id/item_root':cards.append(parent)
  parent=parents.get(parent)
 if len(cards)!=1:return None
 card=cards[0];a=bounds(card);b=bounds(label)
 if not visible(card) or card.get('clickable')!='true' or card.get('enabled')!='true' or card.get('class')!='androidx.cardview.widget.CardView':return None
 if not (a[0]<=b[0]<b[2]<=a[2] and a[1]<=b[1]<b[3]<=a[3]):return None
 # Entire clickable card must identify just this one visible named title.
 if [n for n in card.iter('node') if n.get('resource-id')=='android:id/title' and visible(n)]!=[label]:return None
 return card
def stable_folder_card(first,second,pkg,device,first_owner,second_owner,location,name,folder_mode):
 a=observed_folder_card(first,pkg,device,first_owner,location,name,folder_mode)
 b=observed_folder_card(second,pkg,device,second_owner,location,name,folder_mode)
 return b if a is not None and b is not None and bounds(a)==bounds(b) else None
def open_observed_folder(pkg,location,name,folder_mode):
 # No input until independently observed exact scope, two fresh samples,
 # same unique enabled card, same real bounds, same foreground. Never
 # choose a duplicated card or retry a possible navigation action.
 r=root();a=owner();rr=root();b=owner()
 card=stable_folder_card(r,rr,pkg,DEVICE,a,b,location,name,folder_mode)
 assert card is not None and owner()==pkg,'HOLD no stable unique scoped folder card'
 tap(card)
 after=location+[name]
 wait(lambda actual:True if owner()==pkg and crumb(actual,pkg)==after else None)
def picker_bobqa(*,folder_mode=False):
 pkg=picker_owner();rr=root()
 if folder_mode and crumb(rr,pkg)==[DEVICE]:
  require_marker()
  open_observed_folder(pkg,[DEVICE],'Documents',True)
  open_observed_folder(pkg,[DEVICE,'Documents'],'BobQA',True)
 elif folder_mode and crumb(rr,pkg)==[DEVICE,'Documents']:
  require_marker()
  open_observed_folder(pkg,[DEVICE,'Documents'],'BobQA',True)
 elif folder_mode and crumb(rr,pkg)!=[DEVICE,'Documents','BobQA']:
  raise AssertionError('HOLD unrecognized initial project picker location; no drawer navigation')
 elif crumb(rr,pkg)!=[DEVICE,'Documents','BobQA']:
  def roots(r):return one([n for n in nodes(r,pkg) if n.get('content-desc') in ('Show roots','Open navigation drawer')]) if owner()==pkg else None
  n=wait(roots);fresh=roots(root());assert fresh is not None and bounds(fresh)==bounds(n);tap(fresh)
  click(pkg,txt=DEVICE)
  def folder(name):
   def seek(r):return one([n for n in nodes(r,pkg,txt=name) if not n.get('resource-id','').endswith('/breadcrumb_text')]) if owner()==pkg else None
   n=wait(seek);f=seek(root());assert f is not None and bounds(f)==bounds(n);tap(f)
  folder('Documents');wait(lambda r:True if owner()==pkg and 'Documents' in crumb(r,pkg) else None)
  folder('BobQA')
 wait(lambda r:True if owner()==pkg and crumb(r,pkg)==[DEVICE,'Documents','BobQA'] else None)
 require_marker()
 if not folder_mode:
  # File picker may filter original.txt; use one exact already verified CSV marker
  # only when that synthetic file exists. Never infer a root from filename alone.
  state=owned_dir_state();name='merge078-left.csv' if state.get('merge078-left.csv')==FILES['merge078-left.csv'] else 'original.txt'
  rr=root();list_view=one(nodes(rr,pkg,desc='List view'))
  if list_view is not None and owner()==pkg and crumb(rr,pkg)==[DEVICE,'Documents','BobQA']:tap(list_view)
  file_in_scope(pkg,name,enabled=False)
 return pkg
def exact_picker_file(name):
 pkg=picker_bobqa()
 # Only exact actual named visible file under the independently verified scope.
 require_marker();rr=root();assert crumb(rr,pkg)==[DEVICE,'Documents','BobQA']
 n=file_in_scope(pkg,name);rr=root();assert crumb(rr,pkg)==[DEVICE,'Documents','BobQA'] and owner()==pkg
 again=one(nodes(rr,pkg,txt=name,rid='android:id/title'));assert again is not None and bounds(n)==bounds(again);tap(again)
def grants(pkg):
 data=adb('shell','cmd','package','list','packages','-U',pkg).decode(errors='replace');m=re.search(r'(?m)^package:'+re.escape(pkg)+r' uid:(\d+)\s*$',data);assert m
 uid=m.group(1);result=set();seen=[]
 for cmd in (('shell','dumpsys','uri_grants'),('shell','dumpsys','activity','permissions')):
  try:text=adb(*cmd).decode(errors='replace')
  except Exception:continue
  current=None
  for line in text.splitlines():
   x=re.search(r'\bUID\s+(\d+)\s+holds',line,re.I)
   if x:current=x.group(1)
   if current!=uid:continue
   for uri in re.findall(r'content://com\.android\.externalstorage\.documents/document/[^\s}\]]+',line):
    u=urllib.parse.urlsplit(uri.rstrip('),;'));path=urllib.parse.unquote(u.path)
    if not u.query and not u.fragment and path.startswith('/document/primary:Documents/BobQA/') and '/' not in path[len('/document/primary:Documents/BobQA/'):]:
     result.add(path[len('/document/primary:Documents/BobQA/'):]);seen.append(path)
  if result:break
 return result
def picker_save(pkg,name,expected,*,cancel=False):
 before=owned_dir_state();assert name not in before
 p=picker_bobqa();rr=root();assert owner()==p and crumb(rr,p)==[DEVICE,'Documents','BobQA']
 field=exact(p,rid='android:id/title',cls='android.widget.EditText');assert field.get('text')==name
 save=exact(p,rid='android:id/button1',cls='android.widget.Button');assert save.get('text') in ('SAVE','ZAPISZ')
 assert owned_dir_state()==before
 rr=root();assert owner()==p and crumb(rr,p)==[DEVICE,'Documents','BobQA'] and len(nodes(rr,p,rid='android:id/title',cls='android.widget.EditText'))==1
 if cancel:
  assert 'mInputShown=true' not in adb('shell','dumpsys','input_method').decode(errors='replace')
  adb('shell','input','keyevent','4');wait_owner(pkg);assert owned_dir_state()==before;return
 fresh=one(nodes(rr,p,rid='android:id/button1',cls='android.widget.Button'));assert fresh is not None and bounds(fresh)==bounds(save);tap(fresh)
 wait_owner(pkg)
 deadline=time.monotonic()+35
 while time.monotonic()<deadline:
  now=owned_dir_state()
  if set(now)-set(before)=={name} and all(now.get(k)==v for k,v in before.items()) and now[name]==expected:break
  assert set(now)-set(before)<= {name} and all(now.get(k)==v for k,v in before.items()),'ambiguous save result'
  time.sleep(.5)
 else:raise AssertionError('no exact byte-confirmed new public export')
 assert name in grants(pkg),'no exact actual scoped URI grant for saved document'
 return {'filename':name,'sha256':H(expected),'bytes':len(expected),'actual_primary_document_id':'primary:Documents/BobQA/'+name}
def bob_setup():
 adb('shell','mkdir','-p',DIR);assert owned_dir_state()=={}
 f=OUT/'original.txt';f.write_bytes(MARK);adb('push',str(f),DIR+'/original.txt');assert owned_dir_state()=={'original.txt':MARK}
 start();press('Projekt: wybierz folder');p=picker_bobqa(folder_mode=True)
 assert crumb(root(),p)==[DEVICE,'Documents','BobQA'] and owner()==p;require_marker()
 n=exact(p,txt='USE THIS FOLDER',rid='android:id/button1',cls='android.widget.Button');assert n.get('clickable')=='true'
 rr=root();fresh=one(nodes(rr,p,txt='USE THIS FOLDER',rid='android:id/button1',cls='android.widget.Button'))
 assert owner()==p and crumb(rr,p)==[DEVICE,'Documents','BobQA'] and fresh is not None and fresh.get('clickable')=='true' and bounds(fresh)==bounds(n)
 require_marker();tap(fresh);click(p,txt='ALLOW');at('Projekt: BobQA · Zmień')
 menu();dialog('Włączyć tworzenie programu (test lokalny)?');press('Włącz','android.widget.Button');dialog('Tworzenie programu')
def baseline():
 return (history(),media(),owned_dir_state())
def unchanged(b):
 assert history()==b[0] and media()==b[1] and owned_dir_state()==b[2]
def merge_draft():
 if title(root())!='Tworzenie programu':menu()
 dialog('Tworzenie programu');press('Nowy program dokumentów');dialog('Cel programu dokumentów offline');edit('Cel programu dokumentów',ASK);press('Ustaw pola i kroki','android.widget.Button')
 dialog('Pola i kroki dokumentów (bez kodu)');edit('Nazwa programu dokumentów',TITLE);edit('Nazwa dokumentu 1',LEFT);choose('Format dokumentu 1','CSV');choose('Separator CSV 1','Przecinek')
 press('Dodaj dokument',scroll=True);edit('Nazwa dokumentu 2',RIGHT);choose('Format dokumentu 2','CSV');choose('Separator CSV 2','Przecinek')
 press('Dodaj krok',scroll=True);choose('Działanie kroku 1','Połącz dwa CSV według klucza')
 for name in ('Lewy dokument lub krok 1','Prawy dokument lub krok 1'):
  n=at(name,'android.widget.Spinner',True);assert any(x.get('text')=='Wybierz jawnie' for x in n.iter('node'))
 choose('Lewy dokument lub krok 1','f1 · dokument 1');choose('Prawy dokument lub krok 1','f2 · dokument 2')
 edit('Nagłówek klucza lewy 1','Kod');edit('Nagłówek klucza prawy 1','Ref');edit('Kolumny lewe rozdzielone znakiem | 1','Nazwa');edit('Kolumny prawe rozdzielone znakiem | 1','Kwota')
 press('Dodaj wynik',scroll=True);edit('Nazwa wyniku 1','Raport');choose('Źródło wyniku 1','r1 · krok 1');choose('Eksport wyniku 1','CSV')
 press('Pokaż plan','android.widget.Button');dialog('Sprawdź plan programu')
 r=root();expected=backend.merge.graph.description(GOAL)
 assert any(n.get('package')==PKG and expected in n.get('text','') and 'To źródła, nie APK.' in n.get('text','') for n in r.iter('node'))
 (OUT/'merge-review.xml.txt').write_text(dump())
def sample_edit(label,value):
 # Explicit focused multiline visible UI input only; no clipboard/ADB provider
 # injection. Enter inserts a line separator in the existing multiline widget.
 assert all(re.fullmatch(r'[A-Za-z0-9 ,]+',line) for line in value.split('\n'))
 t=title(root());assert t=='Wymyślone dane dokumentów'
 k='android.widget.EditText';n=at(label,k,True)
 def exact_field(r,expected=None):
  xs=[n for n in old.matches(r,label,k) if n.get('focused')=='true' and (expected is None or n.get('text')==expected)]
  return one(xs) if owner()==PKG and title(r)==t else None
 def fields(r):return {n.get('content-desc'):n.get('text','') for n in r.iter('node') if n.get('package')==PKG and n.get('class')==k and n.get('content-desc')}
 before=fields(root());tap(n);wait(exact_field)
 adb('shell','input','keycombination','113','29');assert exact_field(root()) is not None
 adb('shell','input','keyevent','67');assert exact_field(root()) is not None
 assert fields(root()).get(label) in ('',label)
 sofar=''
 for i,line in enumerate(value.split('\n')):
  if i:
   assert exact_field(root(),sofar) is not None;adb('shell','input','keyevent','66');sofar+='\n';wait(lambda r:exact_field(r,sofar))
  for j in range(0,len(line),12):
   part=line[j:j+12];assert exact_field(root(),sofar) is not None or not sofar and exact_field(root()) is not None
   adb('shell','input','text',shlex.quote(part.replace(' ','%s')));sofar+=part;wait(lambda r:exact_field(r,sofar))
 assert exact_field(root(),value) is not None
 after=fields(root());assert after[label]==value
 for k in before.keys()&after.keys()-{label}:assert before[k]==after[k]
 ime=adb('shell','dumpsys','input_method').decode(errors='replace')
 if re.search(r'mInputShown=true|mIsInputViewShown=true|mShowRequested=true',ime):
  adb('shell','input','keyevent','4');dialog(t)
def sample(b):
 press('Próba na przykładzie','android.widget.Button');dialog('Wymyślone dane dokumentów')
 sample_edit(LEFT+' — przykładowa treść CSV',SAMPLE_A);sample_edit(RIGHT+' — przykładowa treść CSV',SAMPLE_B)
 press('Dalej','android.widget.Button');dialog('Sprawdzić oczekiwany wynik?');press('Tylko podgląd','android.widget.Button');dialog('Wyniki próby programu')
 r=root();assert any(n.get('package')==PKG and ('Raport:\n'+SAMPLE_PREVIEW) in n.get('text','') and 'nie kompilacja ani test APK' in n.get('text','') for n in r.iter('node'))
 (OUT/'merge-sample.xml.txt').write_text(dump());press('Wróć do planu','android.widget.Button');dialog('Sprawdź plan programu');unchanged(b)
def keep(b,goal,ask):
 press('Przygotuj źródła','android.widget.Button');dialog('Zachować źródła ZIP?');unchanged(b);press('Zachowaj źródła','android.widget.Button')
 last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=ask);h=history();assert len(h)==len(b[0])+2
 row=h[-1];a=row['anchor'];name=row['archive'];assert name==a['source_sha']+'.zip' and a['archive_sha']==a['source_sha'] and a['build_state']=='source_ready' and 'program_receipt070' in row
 raw=adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+name);assert H(raw)==a['source_sha'] and backend.valid_archive(raw,a) and backend.source_goal(raw)==goal
 assert set(media())-set(b[1])=={name} and owned_dir_state()==b[2]
 return row,raw
def latest_source_button(row):
 def find(r):
  if owner()!=PKG:return None
  hits=[]
  for n in r.iter('node'):
   ch=list(n.findall('node'))
   if any(x.get('text')==row['content'] for x in ch):
    hits.extend(x for x in ch if x.get('package')==PKG and x.get('text','').casefold()=='Zapisz źródła programu offline (ZIP)'.casefold() and x.get('enabled')=='true' and visible(x))
  return one(hits)
 for direction in (1,-1):
  for _ in range(8):
   r=root();n=find(r)
   if n is not None:
    same=find(root());assert same is not None and bounds(same)==bounds(n);tap(same);return
   boxes=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)]
   if len(boxes)!=1:break
   a,b,c,d=bounds(boxes[0]);y0=int(b+.30*(d-b));y1=int(b+.70*(d-b));assert d-b>=120 and owner()==PKG
   adb('shell','input','swipe',str((a+c)//2),str(y1 if direction==1 else y0),str((a+c)//2),str(y0 if direction==1 else y1),'350')
 raise AssertionError('exact newest source bubble not visible')
def phase_bob(target):
 bob_setup();b=baseline();assert b[0]==[] and b[1]==[] and b[2]=={'original.txt':MARK}
 merge_draft();press('Próba na przykładzie','android.widget.Button');dialog('Wymyślone dane dokumentów');press('Wróć do planu','android.widget.Button');dialog('Sprawdź plan programu');unchanged(b)
 press('Próba na przykładzie','android.widget.Button');dialog('Wymyślone dane dokumentów');adb('shell','input','keyevent','3');wait(lambda r:True if owner()!=PKG else None);start()
 # Actual stale modal callback must not create sample or save.
 if title(root())=='Wymyślone dane dokumentów':press('Dalej','android.widget.Button');wait(lambda r:True if title(r) is None else None)
 assert title(root()) not in ('Wyniki próby programu','Sprawdź plan programu','Sprawdzić oczekiwany wynik?');unchanged(b)
 adb('shell','am','force-stop',PKG);start();unchanged(b)
 merge_draft();sample(b);row,raw=keep(b,GOAL,ASK);assert row['anchor']['kind']=='document_merge078'
 with __import__('zipfile').ZipFile(__import__('io').BytesIO(raw)) as z:assert all(b'Jeden' not in z.read(n) and b'Dwa' not in z.read(n) for n in ('assets/goal.json','README.txt'))
 h=history();assert SAMPLE_A not in json.dumps(h) and SAMPLE_B not in json.dumps(h) and not any('Jeden' in (v.text or '') for v in prefs().iter());adb('shell','am','force-stop',PKG);start();assert history()==h and adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+row['archive'])==raw
 latest_source_button(row);picker_save(PKG,SOURCE_NAME,raw,cancel=True);assert history()==h
 latest_source_button(row);receipt=picker_save(PKG,SOURCE_NAME,raw);assert history()==h
 wait(lambda r:True if owner()==PKG and any(n.get('package')==PKG and n.get('text')=='Źródła ZIP zapisane i potwierdzone.' for n in r.iter('node')) else None)
 target.write_bytes(raw);(OUT/'bob-source-receipt.json').write_text(json.dumps({'actual_source':receipt,'source_sha':H(raw),'goal':GOAL,'source_only':True,'phone_compiler':False},ensure_ascii=False))
 # The existing legacy document source route is separately reviewed and kept
 # without adding a new merge op or altering any prior saved source.
 baseline_old=baseline();old.draft();legacy_goal={'platform':'android','network':'none','title':'Podglad protokolu','nodes':[{'id':'f1','op':'file','format':'docx','label':'Protokol'}],'outputs':[{'ref':'f1','label':'Tresc','export':'txt'}]}
 legacy_row,legacy_raw=keep(baseline_old,legacy_goal,old.GOALS['document']);assert legacy_row['anchor']['kind']=='document_flow070' and legacy_raw!=raw
 assert adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+row['archive'])==raw and owned_dir_state()[SOURCE_NAME]==raw
 print('PASS actual visible Bob merge review/sample/cancel/stale/source-only keep/restart/export; old legacy source provider still works')
def phase_generated(apk,proof):
 receipt=json.loads(proof.read_text());pkg=receipt['package'];assert re.fullmatch(r'pl\.bob\.merge\.f[0-9a-f]{12}',pkg) and receipt['apk_sha']==H(apk.read_bytes()) and receipt['compiled_on_host'] is True and receipt['phone_compiler'] is False
 initial=owned_dir_state();assert SOURCE_NAME in initial and H(initial[SOURCE_NAME])==receipt['source_sha']
 assert not any(n in initial for n in FILES)
 for n,data in FILES.items():
  p=OUT/n;p.write_bytes(data);adb('push',str(p),DIR+'/'+n);adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file://'+DIR+'/'+n)
 state={**initial,**FILES};assert owned_dir_state()==state
 assert b'Success' in adb('install',str(apk),timeout=120)
 act=pkg+'/pl.localagent.ai.DocumentFlowActivity'
 def launch():adb('shell','am','start','-W','-n',act);wait_owner(pkg)
 def select(label,name):
  assert owned_dir_state()==state or all(owned_dir_state().get(k)==v for k,v in state.items())
  button(pkg,'Wybierz: '+label);exact_picker_file(name);wait_owner(pkg)
  wait(lambda r:True if owner()==pkg and any(n.get('package')==pkg and n.get('text','').casefold()==('Wybrano: '+label).casefold() for n in r.iter('node')) else None)
  assert name in grants(pkg),'actual selected primary document grant absent'
 def shown(prefix):return wait(lambda r:True if owner()==pkg and any(n.get('package')==pkg and n.get('text','').startswith(prefix) for n in r.iter('node')) else None)
 def has_export():return any(n.get('package')==pkg and n.get('text','').casefold()=='Zapisz Raport (CSV)'.casefold() for n in root().iter('node'))
 launch()
 select(LEFT,'merge078-left.csv');select(RIGHT,'merge078-left.csv');button(pkg,'Przetwórz');shown('Wybierz dwa różne pliki CSV');assert not has_export() and owned_dir_state()==state
 adb('shell','am','force-stop',pkg);launch()
 select(LEFT,'merge078-left.csv');select(RIGHT,'merge078-right.csv')
 observed=grants(pkg);assert {'merge078-left.csv','merge078-right.csv'}<=observed
 button(pkg,'Przetwórz');shown('Wyniki przetworzone lokalnie.')
 r=root();assert any(n.get('package')==pkg and n.get('text')==PREVIEW for n in r.iter('node'))
 assert owned_dir_state()==state
 button(pkg,'Zapisz Raport (CSV)');picker_save(pkg,EXPORT_NAME,EXPECTED_CSV,cancel=True);assert owned_dir_state()==state
 button(pkg,'Zapisz Raport (CSV)');saved=picker_save(pkg,EXPORT_NAME,EXPECTED_CSV);shown('Nowy lokalny plik zapisany i odczytany kontrolnie.')
 state[EXPORT_NAME]=EXPECTED_CSV;assert owned_dir_state()==state
 adb('shell','am','force-stop',pkg);launch()
 select(LEFT,'merge078-blank-left.csv');select(RIGHT,'merge078-blank-right.csv')
 assert {'merge078-blank-left.csv','merge078-blank-right.csv'}<=grants(pkg)
 button(pkg,'Przetwórz');shown('Nie potwierdziłem danych lub formatu:');assert not has_export() and owned_dir_state()==state
 adb('shell','am','force-stop',pkg);launch()
 r=root();assert not has_export() and one([n for n in nodes(r,pkg,cls='android.widget.Button',enabled=False) if n.get('text','').casefold()=='Przetwórz'.casefold()]).get('enabled')=='false'
 assert owned_dir_state()==state
 info=adb('shell','dumpsys','package',pkg).decode(errors='replace');assert 'android.permission.INTERNET' not in info and 'android.permission.WRITE_EXTERNAL_STORAGE' not in info
 (OUT/'generated-result.json').write_text(json.dumps({'source_sha':receipt['source_sha'],'apk_sha':receipt['apk_sha'],'actual_positive_primary_ids':['primary:Documents/BobQA/'+n for n in sorted(observed & {'merge078-left.csv','merge078-right.csv'})],'output':saved,'duplicate_source_held':True,'unicode_blank_held':True,'cancel_preserved':True,'restart_no_replay':True,'source_bytes_unchanged':True,'host_built_test_apk':True,'phone_compiler':False},ensure_ascii=False))
 print('PASS actual separate host-built synthetic generated app two SAF inputs, exact export bytes, blank/alias/cancel/restart/no replay; not phone compile')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('helper_scope',choices=['document']);p.add_argument('--phase',required=True,choices=['bob','generated']);p.add_argument('--source',type=Path);p.add_argument('--apk',type=Path);p.add_argument('--build-proof',type=Path);args=p.parse_args()
 gate=Path(os.environ['RUNNER_TEMP']).resolve()/'bob-merge078-gate';assert gate.is_dir() and not gate.is_symlink()
 if args.phase=='bob':
  assert args.source and args.source.resolve()==gate/'bob-visible-source.zip' and not args.source.exists() and not args.source.is_symlink()
  phase_bob(args.source)
 else:
  assert args.apk and args.build_proof and args.apk.resolve()==gate/'generated-qa.apk' and args.build_proof.resolve()==gate/'generated-build.json'
  assert not args.apk.is_symlink() and not args.build_proof.is_symlink()
  phase_generated(args.apk,args.build_proof)
