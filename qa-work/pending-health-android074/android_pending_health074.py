"""Actual disposable API35 UI via real SAF; test-only log/barrier injection required."""
import os,time,shlex,json,hashlib,xml.etree.ElementTree as ET,tempfile,re,subprocess
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,OUT
from fixtures070 import files
from android_input065 import send_exact
from android_controls import last_turn
from goal_contract068 import digest
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';ACTIVE='local_goal_pilot_active070_HOLD';RUN='local_goal_pilot070_native_HOLD'
Q='Sprawdz poprawnosc plikow Logo.png, Mono.wav i Tabela.csv.'
FOLDERS=('BobQA','BobQA2');ORIGINAL=files();expected={n:dict(ORIGINAL) for n in FOLDERS}
def prefs():
 # Transient parse is not empty. Fail after bounded retry.
 for _ in range(12):
  try:return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
  except (ET.ParseError,subprocess.CalledProcessError):time.sleep(.4)
 raise AssertionError('preferences unavailable')
def item(k):
 a=prefs().find(f"string[@name='{k}']");return None if a is None else json.loads(a.text)
def history():return item('chat_history') or []
def signed():
 a=item(ACTIVE);r=item(RUN);assert a and r and set(a)==set(r)=={'format','payload','mac'} and len(a['mac'])==len(r['mac'])==64
 return a['payload'],r['payload']
def tree_uri():return prefs().findtext("string[@name='tree']")
def exact(text):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('text','').casefold()==text.casefold() and n.get('enabled')!='false'),None),timeout=45)
def click(text):tap(exact(text))
def menu():tap(node('Narzędzia i ustawienia'));tap(node('Plan lokalny (test)'))
def edit(value,label='Cel odczytu bez warunków'):
 n=wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('content-desc')==label),None));tap(n)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=25)
def trace(kind):
 return [x.decode().split(kind+' ',1)[1] for x in adb('logcat','-d','-s','BobHealth074:I').splitlines() if (kind+' ').encode() in x]
def opens():return trace('QA_SOURCE_OPEN')
def captures():return trace('QA_SOURCE_CAPTURE')
def flag(name,value):
 cmd="run-as "+PKG+" sh -c "+shlex.quote("mkdir -p files && printf %s "+shlex.quote(value)+" > files/"+name)
 adb('shell',cmd)
def unflag(name):adb('shell','run-as',PKG,'rm','-f','files/'+name)
def barrier(value):
 for _ in range(60):
  if value in trace('QA_BARRIER'):return
  time.sleep(.15)
 raise AssertionError('bounded barrier not observed: '+value)
def restart():
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
def push(folder,name,raw):
 expected[folder][name]=raw
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/name;p.write_bytes(raw);adb('push',str(p),'/sdcard/Documents/'+folder+'/'+name)
def start_preview(q=Q):
 menu();click('Odczyt bez warunków');edit(q);click('Pokaż plan');node('Odczytać te pliki?')
def begin_pending():
 before=history();count=len(opens());start_preview();assert history()==before and len(opens())==count
 click('Uruchom lokalnie');node('Podgląd częściowy — jeszcze nie zapisano')
 a,r=signed();assert a['mode']=='exact_health074' and 'health_final_sha074' not in a;assert r['phase']=='done'
 assert [x['status'] for x in r['steps']].count('verified')==2
 assert history()[:-1]==before and history()[-1]['role']=='user' and history()[-1]['content']==Q and history()[-1]['pilot074_health'] is True
 assert opens()[count:]==['Logo.png','Mono.wav','Mono.wav','Tabela.csv','Tabela.csv']
 return a,r,history()
def operation(label):
 node('Podgląd częściowy — jeszcze nie zapisano');click('Wybierz czynność');click(label);node('Potwierdź wybraną czynność')
def final(expected_status):
 def ready():
  try:
   a,r=signed();h=history()
   return (a,r,h) if a.get('health_final_sha074')==digest(r) and h[-1]['role']=='assistant' and h[-1]['anchor']['status']==expected_status else None
  except (AssertionError,KeyError,IndexError):return None
 for _ in range(80):
  got=ready()
  if got:return got
  time.sleep(.25)
 raise AssertionError('actual final marker/history unavailable')
def project(name):
 # Real SAF user selection only. Navigate bounded visible DocumentsUI controls.
 def trigger(r):
  for n in r.iter("node"):
   if n.get("package")==PKG and n.get("text","").startswith("Projekt:"):return ("direct",n)
   if n.get("package")==PKG and n.get("content-desc")=="Projekt i model rozmowy":return ("compact",n)
 mode,n=wait_for(trigger,timeout=35)
 if mode=="compact":tap(n);n=node("Projekt:")
 tap(n)
 wait_for(lambda r:any("documentsui" in n.get("package","") for n in r.iter("node")))
 for _ in range(12):
  r=ET.fromstring(dump());ns=list(r.iter("node"))
  # The picker may open in last used directory. Click the explicit target folder if visible.
  direct=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")==name),None)
  if direct is not None:
   tap(direct);time.sleep(1)
   use=wait_for(lambda x:next((n for n in x.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None),timeout=30)
   tap(use);tap(wait_for(lambda x:next((n for n in x.iter("node") if n.get("text","").upper()=="ALLOW" and n.get("enabled")=="true"),None),timeout=30))
   break
  # Navigate to Documents from the visible breadcrumbs/roots, never use a fabricated grant.
  docs=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")=="Documents" and n.get("clickable")=="true"),None)
  if docs is None:docs=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")=="Documents"),None)
  if docs is not None:tap(docs);time.sleep(1);continue
  storage=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text","") in ("Internal storage","Pixel 2","sdk_gphone64_x86_64")),None)
  if storage is not None:tap(storage);time.sleep(1);continue
  roots=next((n for n in ns if "documentsui" in n.get("package","") and n.get("content-desc","") in ("Show roots","Open navigation drawer","Navigate up")),None)
  if roots is not None:tap(roots);time.sleep(1);continue
  capture("picker-unresolved");raise AssertionError("cannot navigate real SAF picker")
 else:raise AssertionError("bounded project picker navigation exhausted")
 wait_for(lambda r:any(n.get("package")==PKG and n.get("class")=="android.widget.EditText" for n in r.iter("node")),timeout=35)
 for _ in range(20):
  if tree_uri() and name in tree_uri():break
  time.sleep(.5)
 else:raise AssertionError("persisted SAF scope not updated")
 print("PASS real persisted SAF project",name,flush=True)
# Real fresh picker/grant, no injected history/key.
for folder in FOLDERS:
 adb('shell','mkdir','-p','/sdcard/Documents/'+folder)
 for name,raw in ORIGINAL.items():push(folder,name,raw)
push('BobQA','Logo.png',b'bad PNG')
adb('shell','am','start','-W','-n',ACT);time.sleep(5);project('BobQA')
assert prefs().find("boolean[@name='local_goal_pilot_opt_in070']") is None
adb('logcat','-c');before=history();menu();click('Włącz');node('Plan lokalny')
# Actual preview cancel: default opt-in then review, no source until explicit confirm.
click('Odczyt bez warunków');edit(Q);click('Pokaż plan');node('Odczytać te pliki?')
assert history()==before and item(ACTIVE) is None and item(RUN) is None and not opens();click('Anuluj')
# Mixed scope held, no source effect.
menu();click('Odczyt bez warunków');edit(Q+' a potem usun Tabela.csv');click('Pokaż plan');node('Nie potwierdziłem zakresu lokalnego planu')
assert history()==before and not opens()
a,r,h=begin_pending();capture('health-pending')
assert b'QA_KEY_HANDLE_PRESENT' in adb('logcat','-d','-s','BobHealth074:I');count=len(opens())
restart();menu();click('Wznów zapisany plan');node('Podgląd częściowy — jeszcze nie zapisano')
assert signed()==(a,r) and history()==h and len(opens())==count
# Fix original doc same displayed source; previous WAV changes but historical receipt remains.
push('BobQA','Logo.png',ORIGINAL['Logo.png']);push('BobQA','Mono.wav',ORIGINAL['Mono.wav']+b'outside prior RIFF')
operation('Sprawdź ponowienie: Logo.png');flag('qa_health_barrier074','run:owner');click('Potwierdź');barrier('run owner')
# Force-stop after durable rearm before worker dispatch; actual ready state retained.
ar,rr=signed();assert rr['phase']=='paused' and rr['steps'][0]['status']=='ready' and rr['steps'][0]['attempts']==1 and rr['steps'][1:]==r['steps'][1:] and len(opens())==count
adb('shell','am','force-stop',PKG);unflag('qa_health_barrier074');adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert signed()==(ar,rr) and history()==h
flag('qa_health_barrier074','publish:owner');menu();click('Wznów zapisany plan');barrier('publish owner')
af,rf=signed();assert rf['phase']=='done' and all(x['status']=='verified' for x in rf['steps']) and 'health_final_sha074' not in af and history()==h
assert opens()[count:]==['Logo.png','Logo.png'] and rf['steps'][1:]==r['steps'][1:]
# Real process death after complete receipt, before immutable final publication.
adb('shell','am','force-stop',PKG);unflag('qa_health_barrier074');adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert signed()==(af,rf) and history()==h
menu();click('Wznów zapisany plan');finalA,finalR,finalH=final('verified');assert finalR==rf and finalH[:-1]==h and len(opens())==count+2
assert 'historyczne' in finalH[-1]['content'] and '8000 Hz' in finalH[-1]['content']
restart();menu();click('Wznów zapisany plan');node('Wynik zapisany w rozmowie')
assert signed()==(finalA,finalR) and history()==finalH and len(opens())==count+2
print('PASS actual Android health pending 2/3, real Keystore, restart before dispatch and before final, retry only failed PNG 2 captures, old WAV historical, immutable one final/replay zero',flush=True)
# Actual prior frame must not promote health receipt/draft.
tap(node('Narzędzia i ustawienia'));tap(node('Doprecyzowanie rozmowy (test)'));click('Włącz')
send_exact('Co z tego wynika?');node('Nie mam potwierdzonego wyniku do kontynuacji');click('Anuluj')
assert history()==finalH and len(opens())==count+2
print('PASS actual Android old frame health receipt unbound',flush=True)
# New independent pending plans, explicit partial acceptance and discard.
push('BobQA','Mono.wav',ORIGINAL['Mono.wav']);push('BobQA','Logo.png',b'bad again')
a,r,h=begin_pending();count=len(opens());operation('Sprawdź zapis częściowy');click('Potwierdź');ap,rp,hp=final('inconclusive')
assert rp==r and hp[:-1]==h and len(opens())==count
menu();click('Wznów zapisany plan');node('Wynik zapisany w rozmowie');assert signed()==(ap,rp) and history()==hp
a,r,h=begin_pending();count=len(opens());operation('Sprawdź odrzucenie planu');click('Potwierdź');node('Plan odrzucony')
assert item(ACTIVE) is None and item(RUN) is None and history()==h and len(opens())==count
print('PASS actual Android explicit partial final and exact discard preserve historical chat, zero extra reads',flush=True)
# Old current-criteria route and old frame historical continuation still work.
push('BobQA','Logo.png',ORIGINAL['Logo.png']);count=len(opens());menu();click('Nowy plan');click('Tylko aktualne warunki (bez osobnego celu)')
BODY='Logo.png ma dokladnie 400 x 220 pikseli';edit(BODY,'Warunki porównania');click('Pokaż plan');node('Odczytać te pliki?');click('Uruchom lokalnie')
last_turn('Warunki: 1 spełnionych, 0 niespełnionych.',submitted=BODY)
a,r=signed();assert a['mode']=='fresh_criteria' and 'health_final_sha074' not in a;old=history()
send_exact('Co z tego wynika?');node('Nowe zadanie czy poprzedni potwierdzony wynik?');click('Pokaż poprzedni potwierdzony wynik');node('Poprzedni potwierdzony wynik (nie sprawdzałem go ponownie)')
assert history()==old and len(opens())==count
print('PASS actual Android prior compare and historical frame continuation unchanged',flush=True)
# Actual digest drift between independent source captures, no later source open.
push('BobQA','Logo.png',ORIGINAL['Logo.png']);before=history();count=len(opens());start_preview();flag('qa_health_barrier074','capture:Logo.png');click('Uruchom lokalnie');barrier('capture Logo.png')
push('BobQA','Logo.png',b'capture changed');unflag('qa_health_barrier074')
node('Wstrzymano');a,r=signed();assert r['phase']=='paused' and r['steps'][0]['status']=='failed' and opens()[count:]==['Logo.png','Logo.png'] and history()[:-1]==before and history()[-1]['role']=='user'
# Real SAF selected-tree switch to separate folder with same names, old plan held.
project('BobQA2');count=len(opens());menu();click('Wznów zapisany plan');node('Nie potwierdziłem');assert len(opens())==count
# Return to original selection, new plan and actual persisted read grant release after capture.
project('BobQA');push('BobQA','Logo.png',ORIGINAL['Logo.png']);count=len(opens());start_preview();flag('qa_health_revoke074','Logo.png');click('Uruchom lokalnie')
for _ in range(40):
 if 'Logo.png' in trace('QA_GRANT_READ_RELEASED'):break
 time.sleep(.25)
else:raise AssertionError('actual persisted grant release not observed')
node('Nie potwierdziłem');assert opens()[count:]==['Logo.png']
a,r=signed();assert r['steps'][0]['status']=='failed' and all(x['status']=='ready' for x in r['steps'][1:]) and 'health_final_sha074' not in a
print('PASS actual Android source digest drift stops before later leaves; real selected SAF rebind holds; actual persisted READ grant revoked after capture, no next source',flush=True)
# Re-select actual project; explicit disable erases scope and checkpoint, clear old chat.
project('BobQA');menu();click('Wyłącz test');node('Test planu wyłączony.');assert item(ACTIVE) is None and item(RUN) is None
# Actual clear while a new pending health plan exists; separate from disable.
menu();click('Włącz');node('Plan lokalny');click('Zamknij')
push('BobQA','Logo.png',b'clear test malformed');a,r,h=begin_pending();click('Zamknij')
tap(node('Narzędzia i ustawienia'));tap(node('Wyczyść historię rozmowy'));click('Wyczyść')
for _ in range(20):
 if history()==[] and item(ACTIVE) is None and item(RUN) is None:break
 time.sleep(.25)
else:raise AssertionError('actual clear did not retire pending protected state')
print('PASS actual Android disable and independent clear erase protected scope/run',flush=True)
for folder in FOLDERS:
 for name,raw in expected[folder].items():assert adb('exec-out','cat','/sdcard/Documents/'+folder+'/'+name)==raw
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
# Hash-only source identities and allowlisted semantic counts, no raw prefs/key.
(OUT/'native-runtime').mkdir(exist_ok=True)
(OUT/'native-runtime'/'health-summary.txt').write_text(json.dumps({'capture_count':len(captures()),'open_count':len(opens()),'actual_keystore_handle':True,'actual_grant_released':True,'files':{f+'/'+n:hashlib.sha256(raw).hexdigest() for f,rows in expected.items() for n,raw in rows.items()},'physical_phone':False},sort_keys=True)+'\n')
print('PASS actual Android protected pending health lifecycle; no physical phone claim',flush=True)
