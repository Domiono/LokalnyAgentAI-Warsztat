"""PROPOSED actual disposable Android UI gate, needs CI emulator + injection."""
import os,time,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,node,tap,wait_for,last_turn,OUT
from android_input065 import send_exact
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
def state():
 return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
def journal():
 x=state().find("string[@name='chat_history']");return json.loads(x.text) if x is not None else []
def attempts():return adb('logcat','-d','-s','BobCeiling071:I').count(b'QA_PUBLIC_ENTER')
def select_local():
 tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
def send(q,expected,local=False):
 if local:select_local()
 send_exact(q);node(expected);last_turn(expected,submitted=q)
 if local:node('Ta wiadomość: standardowo');node('Ostatnia wysłana: lokalnie.')
 return journal()[-1]
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
p=OUT/'Tabela.csv';data=b'Nazwa,Cena\nA,1\nB,2\n';p.write_bytes(data);adb('push',str(p),'/sdcard/Documents/BobQA/Tabela.csv')
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
tap(node('Projekt:'))
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)))
node('Projekt: BobQA');adb('logcat','-c')
send('Sprawdz strukture CSV w pliku Tabela.csv','CSV:',local=True);assert attempts()==0
send('Wyszukaj w Wikipedii dyfuzja','Ta wiadomość jest lokalna',local=True);assert attempts()==0
send('Czym jest porcelana?','Nie mam teraz dostępnego modelu tekstowego.',local=True);assert attempts()==0
# Explicit chat commands formerly escaped thread scope into Activity/dialog.
send('Otworz https://www.iana.org/about w przegladarce','Ta wiadomość jest lokalna',local=True);assert attempts()==0
def focus():return [x.strip() for x in adb('shell','dumpsys','activity','activities').decode('utf-8','replace').splitlines() if 'mResumedActivity:' in x or 'topResumedActivity=' in x]
assert any('MainActivity' in x for x in focus()) and not any('VisualBrowserActivity' in x for x in focus())
assert adb('logcat','-d','-s','BobCeiling071:I').count(b'QA_VISUAL_ENTER')==0
send('Pobierz bielika','Wybór i pobranie modelu otwórz osobno',local=True);assert attempts()==0
node('Napisz wiadomość');assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
# Explicit new message chooses visible standard mode, not replay of previous task.
send('Wyszukaj w Wikipedii dyfuzja','QA transport cut');assert attempts()==1
# Correction after online request: typed scope, not words or inherited state.
send('Wyszukaj w Wikipedii kompresja','Ta wiadomość jest lokalna',local=True);assert attempts()==1
# Fresh explicit standard visual chat request is a separate authority event.
send_exact('Otworz https://www.iana.org/about w przegladarce')
node('QA visual transport cut');assert any('VisualBrowserActivity' in x for x in focus())
assert adb('logcat','-d','-s','BobCeiling071:I').count(b'QA_VISUAL_ENTER')==1
adb('shell','input','keyevent','4');node('Internet Boba')
# Independent WWW control remains, even with no chat-mode authority carried.
tap(node('Otwórz wizualną przeglądarkę Boba'));node('Publiczny podgląd wizualny')
assert any('VisualBrowserActivity' in x for x in focus())
adb('shell','input','keyevent','4')
assert adb('exec-out','cat','/sdcard/Documents/BobQA/Tabela.csv')==data
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
capture('ceiling071-final');print('PASS native UI typed mode, local CSV, unavailable local model, denied public zero lower executor, fresh explicit standard one cut, local correction zero further attempts, originals unchanged')
