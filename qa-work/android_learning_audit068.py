"""Actual native Android installed-app synthetic learning audit, no model/project."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,last_turn,OUT
from android_input065 import send_exact as send_text
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump());found=next((n for n in reversed(list(root.iter('node'))) if text in n.get('text','')),None)
  if found is not None:return found
  scroll=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;adb('shell','input','swipe',str(x),str(b+30),str(x),str(d-30),'450');time.sleep(1)
 capture('unrevealed');raise RuntimeError('Missing actual chat text')
def prefs():return ET.fromstring(adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml'))
def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return json.loads(prefs().find("string[@name='chat_history']").text)[-1]['content']
def stored():
 root=prefs();assert tuple(root.findtext("string[@name='"+key+"']") for key in ('intent_corrections066','read_feedback067'))==initial
 raw=root.find("string[@name='learning_audit068']").text;assert 'Miejska' not in raw and 'Suma' not in raw;return json.loads(raw)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
send('Pokaz ostatni test nauki','Nie mam zapisanego','learningaudit068-empty')
initial=tuple(prefs().findtext("string[@name='"+key+"']") for key in ('intent_corrections066','read_feedback067'))
send('Sprawdz wlasna nauke','12/12','learningaudit068-first');assert stored()[0][2]==[1]*12
fault=os.getenv('BOB_AUDIT_EXPECT_FAULT')=='1'
second=send('Sprawdz wlasna nauke','Poprzedni test tej samej wersji zestawu: 12/12','learningaudit068-second');assert len(stored())==2 and stored()[1][2]==[1]*12
if fault:
 assert '6/12' in second and 'UWAGA — pogorszenie' in second and 'Nieudane: CSV: potwierdzenie lekcji' in second and 'HOLD' in second
 assert stored()[0][2]==[0]+[-1]*5+[1]*6
else:assert stored()[0][2]==[1]*12 and '12/12' in second and 'UWAGA — pogorszenie' not in second
adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
assert send('Pokaz ostatni test nauki','6/12' if fault else '12/12','learningaudit068-restart')==second
if fault:
 recovered=send('Sprawdz wlasna nauke','12/12','learningaudit068-recovery');assert 'Poprzedni test tej samej wersji zestawu: 6/12' in recovered and 'UWAGA — pogorszenie' not in recovered;assert stored()[0][2]==[1]*12
send('Usun wyniki testu nauki','Usunąłem tylko oceny','learningaudit068-clear');assert prefs().find("string[@name='learning_audit068']") is None
send('Pokaz ostatni test nauki','Nie mam zapisanego','learningaudit068-cleared')
print('PASS Android actual isolated two-domain self-learning audit, durable bounded assessment, no model or user lessons',flush=True)
