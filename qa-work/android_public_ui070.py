"""Actual disposable Android UI gate (proposed; not executed in author environment)."""
import os,time,shlex,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,wait_for,node,tap
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
A='https://a.example.org/doc';B='https://b.example.org/doc'
def item(key):
 x=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')).find("string[@name='"+key+"']")
 return None if x is None else json.loads(x.text)
def trace():
 return re.findall(rb'BobPublic070QA.*?GET (https://[^ \r\n]+)',adb('logcat','-d','-s','BobPublic070QA:I','*:S'))
def exact(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=20)
def button(text):
 def find(root):
  hits=[n for n in root.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()]
  return hits[0] if len(hits)==1 else None
 return wait_for(find,timeout=20)
def menu():
 tap(node('Narzędzia i ustawienia'));tap(node('Plan publiczny (test)'))
def field(label):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None),timeout=7)
def enter(label,value):
 for i in range(5):
  try:f=field(label);break
  except Exception:adb('shell','input','swipe','500','1500','500','900','400')
 else:raise AssertionError(label)
 tap(f)
 for i in range(0,len(value),12):
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=15)
 adb('shell','input','keyevent','4')
def checkpoint():
 x=item('public_capture_state070_HOLD');return x['payload'] if x else None
def wait_checkpoint(states):
 until=time.monotonic()+45
 while time.monotonic()<until:
  x=checkpoint()
  if x and [s['state'] for s in x['slots']]==states:return x
  time.sleep(.25)
 raise AssertionError('No matching actual signed checkpoint')
adb('logcat','-c')
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
menu();node('Włączyć test publicznego odczytu?');tap(button('Włącz'));tap(exact('Nowy plan publiczny'))
for label,value in [('Adres źródła A',A),('Adres źródła B',B),('Wspólny temat','masy Lira bez akumulatora'),('Dosłowny fragment (opcjonalny)','Obudowa Lira jest aluminiowa.'),('Tekst przed liczbą (opcjonalny)','Masa Lira bez akumulatora wynosi'),('Jednostka (opcjonalna)','kg'),('Tekst po jednostce (opcjonalny)','w obudowie.')]:enter(label,value)
tap(button('Pokaż plan'))
node('Zatwierdź dokładny publiczny odczyt');node(A);node(B);capture('public070-preview')
assert trace()==[] and checkpoint() is None
tap(button('Odczytaj zatwierdzone adresy'))
node('Odczyt publiczny (nie werdykt)');node('5 kg');node('brak odczytanego dowodu');capture('public070-partial')
row=wait_checkpoint(['captured','unavailable']);assert trace()==[A.encode(),B.encode()]
tap(button('Zamknij'));menu();tap(exact('Odczytaj zapisany wynik'));node('5 kg')
assert trace()==[A.encode(),B.encode()] and checkpoint()==row
tap(button('Ponów brakujące'));node('Ponowić tylko brakujące adresy?')
retry_message=wait_for(lambda r:next((n for n in r.iter('node') if n.get('resource-id')=='android:id/message' and n.get('text')==B),None),timeout=20)
assert retry_message.get('text')==B
capture('public070-retry-review')
assert trace()==[A.encode(),B.encode()] and checkpoint()==row
tap(button('Ponów odczyt'));node('sprzeczne deklaracje');node('7 kg')
final=wait_checkpoint(['captured','captured']);assert trace()==[A.encode(),B.encode(),B.encode()]
assert final['slots'][0]['receipt']==row['slots'][0]['receipt']
capture('public070-conflict')
tap(button('Zamknij'))
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert trace()==[A.encode(),B.encode(),B.encode()]
menu();tap(exact('Odczytaj zapisany wynik'));node('sprzeczne deklaracje');node('5 kg');node('7 kg');capture('public070-recovered')
assert trace()==[A.encode(),B.encode(),B.encode()] and checkpoint()==final
tap(button('Zapisz w rozmowie'));node('Zapisano publiczne cytaty')
history=item('chat_history');a=history[-1]
assert a['role']=='assistant' and a['anchor']['kind']=='public_capture070_HOLD' and a['anchor']['truth_verified'] is False
assert 'sprzeczne deklaracje' in a['content'] and '5 kg' in a['content'] and '7 kg' in a['content'] and '90 kg' not in a['content'] and '20 kg' not in a['content']
assert {x['url'] for x in a['anchor']['source_refs']}=={A,B}
assert checkpoint() is None and item('public_capture_scope070_HOLD') is None and trace()==[A.encode(),B.encode(),B.encode()]
capture('public070-published')
print('PASS actual Android UI approved exact public capture, partial local reuse, missing-only retry, restart local-only, signed published conflict, no automatic GET. Synthetic sources.')
