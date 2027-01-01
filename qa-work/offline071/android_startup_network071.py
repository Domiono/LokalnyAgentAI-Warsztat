"""Actual API35 QA startup proof, no real network. Requires isolated patched app + cut."""
import os,time,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,node,tap,wait_for,dump,last_turn,OUT
from android_input065 import send_exact
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';LABEL='Sprawdź / przywróć warsztat GitHub (online)'
def hits():return adb('logcat','-d','-s','BobCeiling071:I').count(b'QA_GITHUB_ENTER')
def locate_scroll(text):
 def find(r):return next((n for n in r.iter('node') if n.get('text','').casefold()==text.casefold() and n.get('enabled')=='true' and bounds(n)),None)
 def bounds(n):
  b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return b if len(b)==4 and b[2]>b[0] and b[3]>b[1] else None
 for direction in (1,-1):
  for _ in range(20):
   r=ET.fromstring(dump());n=find(r)
   if n is not None:return n
   boxes=[bounds(n) for n in r.iter('node') if n.get('class')=='android.widget.ScrollView' and bounds(n)]
   if not boxes:break
   x,y,x2,y2=max(boxes,key=lambda b:b[3]-b[1]);m=(x+x2)//2;lo=int(y+(y2-y)*.25);hi=int(y+(y2-y)*.75)
   adb('shell','input','swipe',str(m),str(hi if direction==1 else lo),str(m),str(lo if direction==1 else hi),'300');time.sleep(.35)
 raise AssertionError('not visible: '+text)
adb('logcat','-c') # before app launch only; preserve all counts thereafter
adb('shell','am','start','-W','-n',ACT);node('Ta wiadomość: standardowo');time.sleep(3);assert hits()==0
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie');send_exact('Czym jest porcelana?');last_turn('Nie mam teraz dostępnego modelu tekstowego',submitted='Czym jest porcelana?');assert hits()==0;capture('startup071-local-zero')
# Independent explicit tools action, not an ordinary local chat turn.
tap(node('Narzędzia i ustawienia'));tap(locate_scroll(LABEL));node('Oczekuje jednorazowej autoryzacji.');assert hits()==1
(OUT/'startup071-github.log').write_bytes(adb('logcat','-d','-s','BobCeiling071:I'));capture('startup071-explicit')
print('PASS native app startup and first local turn zero direct GitHub transport; explicit online action reaches lower cut once')
