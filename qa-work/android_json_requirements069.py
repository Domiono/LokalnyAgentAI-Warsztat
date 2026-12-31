"""Actual Android paired role lesson, fresh source values and durable restart."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,hashlib
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from json_requirements_fixture069 import FILES,STEPS,FIXED,verify
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
def put(n,b):
 f=OUT/n;f.write_bytes(b);adb('push',str(f),'/sdcard/Documents/BobQA/'+n)
for n,b in FILES.items():put(n,b)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
def prefs():return ET.fromstring(adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml'))
def history():
 root=prefs();entry=root.find("string[@name='chat_history']")
 return [] if entry is None else json.loads(entry.text or "[]")
def await_reply(text,submitted,before):
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  rows=history()
  if len(rows)>=2 and rows!=before and rows[-2].get("role")=="user" and rows[-2].get("content")==submitted and rows[-1].get("role")=="assistant" and text in rows[-1].get("content",""):
   return
  time.sleep(.5)
 (OUT/"jsonrequirements069-unexpected-history.json").write_text(json.dumps(history()[-4:],ensure_ascii=False,indent=2))
 capture("jsonrequirements069-unexpected-history");raise RuntimeError("Missing exact new saved assistant turn")
def reveal(text):
 for newer,attempts in ((True,8),(False,4)):
  for _ in range(attempts):
   root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter("node"))) if text in x.get("text","")),None)
   if found is not None:return found
   scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView");a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   top=b+max(35,(d-b)//8);bottom=d-max(35,(d-b)//8)
   adb('shell','input','swipe',str(x),str(bottom if newer else top),str(x),str(top if newer else bottom),'450');time.sleep(1)
 (OUT/'jsonrequirements069-unrevealed-history.json').write_text(prefs().findtext("string[@name='chat_history']"))
 capture('jsonrequirements069-unrevealed');raise RuntimeError('Missing actual chat text')
proof={}
for i,(q,e) in enumerate(STEPS):
 if i==4:
  put("config.json",FIXED)
  adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'jsonrequirements069-{i}');p=prefs()
 answer=json.loads(p.find("string[@name='chat_history']").text)[-1]['content'];verify(i,answer,p.findtext("string[@name='json_requirements069']"),proof)
 assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in FILES}==({**FILES,'config.json':FIXED} if i>=4 else FILES)
 print('PASS Android actual JSON requirements',i,e,flush=True)
