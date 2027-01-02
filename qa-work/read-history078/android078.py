"""Actual API35 UI, exact synthetic disposable files + normal real SAF picker. No injection."""
import os,time,re,json,hashlib,subprocess,tempfile,urllib.parse,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,verify_project,OUT
from android_input065 import send_exact
import fixture078 as F
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DOCS={'com.google.android.documentsui','com.android.documentsui'};CP='local_goal_checkpoint068';SCOPE='goal_flow_scope068';LOCAL='Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)';STD='Ta wiadomość: standardowo'
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
sha=lambda b:hashlib.sha256(b).hexdigest();NATIVE=OUT/'native-runtime';NATIVE.mkdir(exist_ok=True);turns=[];expected={n:dict(F.FILES) for n in F.FOLDERS}
def prefs():
 for _ in range(12):
  try:return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
  except (ET.ParseError,subprocess.CalledProcessError):time.sleep(.4)
 raise AssertionError('preferences unavailable')
def raw(k):return prefs().findtext(f"string[@name='{k}']")
def history():
 v=raw('chat_history');return [] if v is None else json.loads(v)
def stored():return (raw(CP),raw(SCOPE))
def state_hash(v):return [sha(x.encode()) if x is not None else None for x in v]
def checkpoint():
 cp,sc=map(json.loads,stored());assert cp['phase']=='done' and cp['next']==len(cp['reports'])==len(cp['ids'])==2 and cp['plan_sha']==sc['plan_sha068'];assert all(x['result']['status']=='verified' for x in cp['reports']);return cp,sc

def owner():
 data=adb('shell','dumpsys','activity','activities').decode('utf-8','strict');ls=[l for l in data.splitlines() if 'mResumedActivity:' in l or 'topResumedActivity=' in l];xs={x for l in ls for x in re.findall(r'(?<![A-Za-z0-9_.])([A-Za-z0-9_.]+/[A-Za-z0-9_.]+)(?![A-Za-z0-9_.])',l)}
 if len(xs)!=1:return None
 c=next(iter(xs));return PKG if c==ACT else c.split('/',1)[0] if c.split('/',1)[0] in DOCS else None

def unique(root,predicate,packages):
 xs=[n for n in root.iter('node') if n.get('package') in packages and n.get('enabled')!='false' and predicate(n)]
 return xs[0] if len(xs)==1 else None

def choose(predicate,packages,timeout=35):
 n=wait_for(lambda r:unique(r,predicate,packages) if owner() in packages else None,timeout=timeout)
 fresh=unique(ET.fromstring(dump()),predicate,packages);assert fresh is not None and fresh.get('bounds')==n.get('bounds') and owner()==fresh.get('package');tap(fresh)

def press(text,packages={PKG}):choose(lambda n:n.get('text','').casefold()==text.casefold(),packages)

def project(name):
 # Proven native SAF folder picker pattern from pending-health074: visible roots only.
 def trigger(r):
  exact=unique(r,lambda n:n.get('text','').startswith('Projekt:'),{PKG})
  compact=unique(r,lambda n:n.get('content-desc')=='Projekt i model rozmowy',{PKG})
  return ('direct',exact) if exact is not None else ('compact',compact) if compact is not None else None
 mode,n=wait_for(trigger,timeout=35)
 if mode=='compact':choose(lambda x:x.get('content-desc')=='Projekt i model rozmowy',{PKG});choose(lambda x:x.get('text','').startswith('Projekt:'),{PKG})
 else:choose(lambda x:x.get('text','').startswith('Projekt:'),{PKG})
 wait_for(lambda r:owner() in DOCS and any(n.get('package') in DOCS for n in r.iter('node')))
 for _ in range(12):
  ns=ET.fromstring(dump());matches=[n for n in ns.iter('node') if n.get('package') in DOCS and n.get('text')==name and n.get('enabled')!='false']
  if len(matches)==1:
   choose(lambda n:n.get('text')==name,DOCS);time.sleep(1)
   choose(lambda n:n.get('text','').upper()=='USE THIS FOLDER' and n.get('enabled')=='true',DOCS)
   choose(lambda n:n.get('text','').upper()=='ALLOW' and n.get('enabled')=='true',DOCS)
   break
  if len(matches)>1:raise AssertionError('ambiguous exact SAF target')
  docs=unique(ns,lambda n:n.get('text')=='Documents' and n.get('clickable')=='true',DOCS)
  if docs is None:docs=unique(ns,lambda n:n.get('text')=='Documents',DOCS)
  if docs is not None:choose(lambda n:n.get('text')=='Documents' and (n.get('clickable')=='true' if docs.get('clickable')=='true' else True),DOCS);time.sleep(1);continue
  storage=unique(ns,lambda n:n.get('text') in ('Internal storage','Pixel 2','sdk_gphone64_x86_64'),DOCS)
  if storage is not None:choose(lambda n:n.get('text')==storage.get('text'),DOCS);time.sleep(1);continue
  roots=unique(ns,lambda n:n.get('content-desc') in ('Show roots','Open navigation drawer','Navigate up'),DOCS)
  if roots is not None:choose(lambda n:n.get('content-desc')==roots.get('content-desc'),DOCS);time.sleep(1);continue
  capture('picker-unresolved');raise AssertionError('cannot navigate exact real SAF picker')
 else:raise AssertionError('bounded SAF navigation exhausted')
 wait_for(lambda r:owner()==PKG and any(n.get('package')==PKG and n.get('class')=='android.widget.EditText' for n in r.iter('node')),timeout=35)
 for _ in range(20):
  u=raw('tree')
  if u and urllib.parse.unquote(u).endswith('primary:Documents/'+name):break
  time.sleep(.5)
 else:raise AssertionError('persisted exact SAF tree not selected')
 print('PASS real persisted SAF project',name,flush=True)

def reveal(fragment):
 for i in range(12):
  root=ET.fromstring(dump());assert owner()==PKG
  if any(n.get('package')==PKG and fragment in n.get('text','') for n in root.iter('node')):return
  scroll=[n for n in root.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView']
  if len(scroll)!=1:time.sleep(.5);continue
  a,b,c,d=map(int,re.findall(r'\d+',scroll[0].get('bounds','')));x=(a+c)//2
  if d-b>100:adb('shell','input','swipe',str(x),str(d-35 if i<6 else b+35),str(x),str(b+35 if i<6 else d-35),'450');time.sleep(.7)
 capture('missing-history-response');raise AssertionError('expected actual visible history reply absent')

def send(q,fragment,label,exact=False):
 assert q.isascii() and owner()==PKG and adb('shell','settings','get','global','airplane_mode_on').strip()==b'1' and adb('shell','settings','get','global','wifi_on').strip()==b'0' and adb('shell','settings','get','global','mobile_data').strip()==b'0'
 # Reuse actual local-only selector; every chat request is explicitly local.
 if unique(ET.fromstring(dump()),lambda n:n.get('text')==STD,{PKG}) is not None:press(STD)
 wait_for(lambda r:unique(r,lambda n:n.get('text')==LOCAL,{PKG}),timeout=35)
 send_exact(q);last_turn(fragment,submitted=q,exact=exact);row=history()[-1];reveal(fragment);capture(label)
 turns.append({'case':label,'submitted_sha256':sha(q.encode()),'answer_sha256':sha(row['content'].encode()),'anchor_kind':row.get('anchor',{}).get('kind'),'checkpoint_scope_sha256':state_hash(stored()),'local_only':True})
 print('PASS actual visible history turn',label,flush=True);return row

def put(folder,name,b):
 with tempfile.TemporaryDirectory() as td:
  path=Path(td)/name;path.write_bytes(b);adb('push',str(path),'/sdcard/Documents/'+folder+'/'+name)
 expected[folder][name]=b

def delete(folder,name):adb('shell','rm','/sdcard/Documents/'+folder+'/'+name);expected[folder].pop(name)
def unchanged():
 for folder,files in expected.items():
  names=adb('shell','ls','-1','/sdcard/Documents/'+folder).decode().splitlines();assert set(names)==set(files),(folder,names)
  for name,data in files.items():assert adb('exec-out','cat','/sdcard/Documents/'+folder+'/'+name)==data

def restart():
 prior=history();before=stored();pid=adb('shell','pidof',PKG).strip();assert pid
 adb('shell','am','force-stop',PKG)
 for _ in range(20):
  x=subprocess.run(['adb','shell','pidof',PKG],capture_output=True,timeout=10)
  if x.returncode==1 and not x.stdout.strip():break
  time.sleep(.3)
 else:raise AssertionError('owned app process did not stop')
 adb('shell','am','start','-W','-n',ACT);wait_for(lambda r:owner()==PKG and unique(r,lambda n:n.get('text')==STD,{PKG}),timeout=60);verify_project();assert history()==prior and stored()==before and adb('shell','pidof',PKG).strip();printf=sha(json.dumps(prior,sort_keys=True,ensure_ascii=False).encode());print('PASS process restart exact history and checkpoint',printf,flush=True)

def historical(row,cp,sc):
 answer=row['content'];a=row.get('anchor',{});assert answer.startswith(F.RESTORED) and F.HISTORICAL in answer and all(x['result']['message'] in answer for x in cp['reports']);assert a=={'kind':'local_chat_history','read_resume_goal078':sc['plan_sha068']};assert not row.get('image') and not row.get('archive') and not row.get('url')

for folder in F.FOLDERS:
 adb('shell','mkdir','-p','/sdcard/Documents/'+folder)
 for name,b in F.FILES.items():put(folder,name,b)
adb('shell','am','start','-W','-n',ACT);wait_for(lambda r:owner()==PKG and unique(r,lambda n:n.get('text')==STD,{PKG}),timeout=60);project('BobQA');verify_project()
send('Zapamietaj, ze fikcyjna skrzynka jest zielona','Zapamiętałem','note-seed')
first=send(F.FIRST,'2/2 ma odczyt','first-local-batch');cp1,sc1=checkpoint();assert first['anchor']['phase068']=='done';msgs1=[x['result']['message'] for x in cp1['reports']];assert any('PNG: 23 × 31 pikseli' in x for x in msgs1) and any('11025' in x for x in msgs1);before1=stored()
send('Oblicz 11*3+2','= 35','unrelated-first');put('BobQA','Karta.png',F.CHANGED['Karta.png']);delete('BobQA','Ton.wav');restart();assert stored()==before1
listed=send(F.LIST,'Zapisany plan lokalny (2 kroków): Karta.png, Ton.wav','first-history-list');assert listed['anchor']['kind']=='local_chat_history' and len(listed['anchor']['read_resume_choices067'])==1
restored=send(F.PICK,F.HISTORICAL,'first-history-pick');historical(restored,cp1,sc1);assert '77 × 88' not in restored['content'] and stored()==before1
latest=send(F.LATEST,F.HISTORICAL,'first-history-latest');historical(latest,cp1,sc1);assert restored['content']==latest['content'] and stored()==before1
legacy=send(F.LEGACY,'Suma: 14','legacy-current-read');mixed=send(F.LIST,'Odczyt pliku Tabela.csv','mixed-history-list');assert '2. Zapisany plan lokalny' in mixed['content'] and stored()==before1
old=send(F.PICK,F.RESTORED,'legacy-history-selection');assert old['content']==F.RESTORED+legacy['content'] and old['anchor']['kind']=='project_read' and 'goal_flow068' not in old['anchor'];assert stored()==before1
second=send(F.SECOND,'2/2 ma odczyt','second-local-batch');cp2,sc2=checkpoint();assert cp2['plan_sha']!=cp1['plan_sha'] and second['anchor']['phase068']=='done';msgs2=[x['result']['message'] for x in cp2['reports']];assert any('CSV: separator' in x for x in msgs2) and any('Powtórzone klucze' in x for x in msgs2);before2=stored()
send('Oblicz 7+8','= 15','unrelated-second');put('BobQA','Tabela.csv',F.CHANGED['Tabela.csv']);delete('BobQA','Uklad.json');restart();assert stored()==before2
secondlist=send(F.LIST,'Zapisany plan lokalny (2 kroków): Tabela.csv, Uklad.json','second-history-list');assert 'Karta.png' not in secondlist['content'] and secondlist['content'].splitlines()[1].startswith('1. Zapisany plan lokalny');secondpick=send(F.PICK,F.HISTORICAL,'second-history-pick');historical(secondpick,cp2,sc2);assert '999' not in secondpick['content'] and stored()==before2
secondlatest=send(F.LATEST,F.HISTORICAL,'second-history-latest');historical(secondlatest,cp2,sc2);assert secondlatest['content']==secondpick['content'] and stored()==before2
send(F.LIST,'Zapisany plan lokalny','stale-list');send('Oblicz 2+3','= 5','unrelated-stale');send(F.PICK,F.PICK_HOLD,'stale-selection-hold',exact=True);assert stored()==before2
# Actual different same-named fixture project; prior project result must not display.
project('BobQA2');send(F.LATEST,F.MISSING,'foreign-project-hold',exact=True)
# Fresh actual batch in second project then explicit successful forget/context reset.
third=send(F.FIRST,'2/2 ma odczyt','second-project-fresh');cp3,sc3=checkpoint();assert sc3['project']!=sc2['project'];send('Zapomnij, ze fikcyjna skrzynka jest zielona','Usunąłem tę informację','explicit-forget');send(F.LATEST,F.MISSING,'forgotten-context-hold',exact=True)
unchanged()
# Actual clear dialog, positive id and exact title/label, not guessed text tap.
press('Narzędzia i ustawienia');choose(lambda n:n.get('text')=='Wyczyść historię rozmowy',{PKG});node('Wyczyścić rozmowę?');choose(lambda n:n.get('resource-id')=='android:id/button1' and n.get('text','').casefold()=='wyczyść' and n.get('clickable')=='true',{PKG});assert history()==[] and stored()==(None,None);press('Czat');send(F.LATEST,F.MISSING,'clear-history-hold',exact=True);unchanged()
proof={'status':'PASS_ACTUAL_ANDROID_HISTORY078','actual_real_scoped_saf':True,'actual_completed_distinct_goal_batches':3,'historical_selected_and_latest':4,'process_restarts':2,'historical_inputs_changed_or_deleted':True,'checkpoint_bytes_unchanged_on_restore':True,'no_new_active_anchor':True,'legacy_selection_exact':True,'stale_pick_foreign_forget_clear_held':True,'source_files_match_explicit_fixture_mutations':True,'guest_airplane_mode':True,'all_turns_explicit_local_only':True,'model_engine_not_packaged':True,'no_provider_or_history_injection':True,'source_read_syscall_counts_not_measured':True,'turns':turns,'final_history_rows':len(history())}
(NATIVE/'read-history078-summary.txt').write_text(json.dumps(proof,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print('PASS actual Android completed local read history list/selection/latest across two process restarts, historical evidence, legacy, project/forget/clear holds.',flush=True)
