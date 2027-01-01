"""Actual disposable Bob chat read/create typo contrast and exact SAF source save."""
import os,time,sys,json,hashlib,shlex,re,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from docx_source069 import SOURCE,SOURCE_SHA
PKG='pl.localagent.ai.bob';VIEWER='pl.bob.docxviewer';TARGET='QA073-Latarnia-source.zip'
READ='Odczytaj plik doxc na Androidzie'
CREATE='zrob program do odczytu plikow doxc na androida'
NORMAL='Przygotowałem źródła prostego czytnika DOCX'
def history():
 try:
  raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')
  val=ET.fromstring(raw).find("string[@name='chat_history']")
  return json.loads(val.text) if val is not None else []
 except Exception:return []
def empty():
 # Destructive only on fresh QA package, never real device/data. Check actual history before input.
 assert adb('get-serialno').startswith(b'emulator-') and os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
 assert b'Success' in adb('shell','pm','clear',PKG)
 adb('shell','am','start','-W','-n',PKG+'/pl.localagent.ai.MainActivity');time.sleep(8)
 wait_for(lambda r:any(n.get('package')==PKG and n.get('class')=='android.widget.EditText' for n in r.iter('node')))
 assert history()==[]
 assert adb('shell','pm','list','packages',VIEWER).strip()==b''
def visible_text(text):
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter('node') if n.get('package')==PKG and text in n.get('text','')]
  if hits:return hits[-1]
  sv=next(n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView')
  a,b,c,d=map(int,re.findall(r'\d+',sv.get('bounds','')));x=(a+c)//2
  adb('shell','input','swipe',str(x),str(b+(d-b)//4),str(x),str(d-(d-b)//4),'450');time.sleep(1)
 capture('chain-chat-unrevealed');raise RuntimeError('Exact response not visible')
def exact_new_turn(q):
 send_exact(q)
 end=time.monotonic()+120
 while time.monotonic()<end:
  h=history()
  if len(h)==2 and h[0].get('role')=='user' and h[0].get('content')==q and h[1].get('role')=='assistant' and h[1].get('content'):
   return h[1]
  time.sleep(1)
 capture('chain-chat-missing');raise RuntimeError('Fresh persisted reply missing')
def source_button():
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter('node') if n.get('package')==PKG and n.get('text')=='Zapisz źródła programu (ZIP)']
  if hits:return hits[-1]
  sv=next(n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView')
  a,b,c,d=map(int,re.findall(r'\d+',sv.get('bounds','')));x=(a+c)//2
  adb('shell','input','swipe',str(x),str(d-(d-b)//4),str(x),str(b+(d-b)//4),'450');time.sleep(1)
 raise AssertionError('Missing actual source ZIP save UI')
def paths():return [x for x in adb('shell','find','/sdcard/Download','/sdcard/Documents','-name',TARGET).decode().splitlines() if x.startswith('/sdcard/')]
# Entire chat-to-app gate stays offline; caller runs disposable emulator only.
assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
adb('shell','mkdir','-p','/sdcard/Documents','/sdcard/Download');assert paths()==[]
empty();r=exact_new_turn(READ)
# This is a distinction test, NOT proof Bob can read arbitrary documents.
# No file was selected. Preserve the actual answer, even if poor.
assert not r.get('archive') and not r.get('image') and (r.get('anchor') or {}).get('kind')!='docx_program069' and NORMAL not in r['content']
visible_text(r['content'][:45]);capture('chain-read-no-artifact')
print(json.dumps({'case':'fresh_read_no_file','submitted':READ,'answer':r['content'],'anchor_kind':(r.get('anchor') or {}).get('kind'),'source_created':False,'read_verified':False},ensure_ascii=False),flush=True)
empty();r=exact_new_turn(CREATE);assert NORMAL in r['content'];visible_text(NORMAL);last_turn(NORMAL,submitted=CREATE)
assert r.get('anchor')=={'kind':'docx_program069','archive_sha':SOURCE_SHA,'source_sha':SOURCE_SHA,'build_state':'source_ready'}
assert r.get('archive')==SOURCE_SHA+'.zip' and not r.get('image')
assert adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+r['archive'])==SOURCE
capture('chain-create-typo')
# Distinct explicit APK question confirms truthful source-only state, before host build.
q='Przygotuj apk';send_exact(q);visible_text('Źródła ZIP są gotowe');last_turn('Źródła ZIP są gotowe',submitted=q)
assert history()[-1]['anchor']['build_state']=='source_ready'
assert 'na telefonie nie mam potwierdzonego zestawu Android SDK i JDK' in history()[-1]['content']
assert adb('shell','pm','list','packages',VIEWER).strip()==b''
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',PKG+'/pl.localagent.ai.MainActivity');time.sleep(8)
assert history()[-1]['anchor']['source_sha']==SOURCE_SHA
tap(source_button())
def field(root):return next((n for n in root.iter('node') if 'documentsui' in n.get('package','') and n.get('class')=='android.widget.EditText' and n.get('enabled')=='true'),None)
edit=wait_for(field);name=TARGET if edit.get('text','').endswith('.zip') else TARGET[:-4]
tap(edit);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',shlex.quote(name))
wait_for(lambda r:field(r) if field(r) is not None and field(r).get('text')==name else None)
save=wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('enabled')=='true' and n.get('text','').upper() in ('SAVE','ZAPISZ')),None))
capture('chain-source-picker');tap(save);node('Źródła ZIP zapisane i potwierdzone.')
found=paths();assert len(found)==1,found;raw=adb('exec-out','cat',found[0]);assert raw==SOURCE and hashlib.sha256(raw).hexdigest()==SOURCE_SHA
out=Path(os.environ['BOB_CHAIN_SAVED_SOURCE']);assert not out.exists();out.write_bytes(raw)
capture('chain-source-saved');assert adb('shell','pm','list','packages',VIEWER).strip()==b''
print(json.dumps({'case':'fresh_typo_create_source','submitted':CREATE,'source_sha':SOURCE_SHA,'source_bytes':len(raw),'actual_saf_export':True,'chat_restarted':True,'phone_built_apk':False,'viewer_installed_before_host_build':False},sort_keys=True),flush=True)
