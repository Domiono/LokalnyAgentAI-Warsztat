"""Actual disposable Android missing-model conversation recovery. No model download."""
import os,time,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,node,tap,wait_for,last_turn,OUT
from android_input065 import send_exact
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
def state():
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')
 return ET.fromstring(raw)
def journal():
 x=state().find("string[@name='chat_history']")
 return json.loads(x.text) if x is not None else []
def send(q,expected,kind=None):
 send_exact(q);node(expected);last_turn(expected,submitted=q)
 rows=journal();a=rows[-1].get('anchor',{})
 if kind:assert a.get('kind')==kind,(q,rows[-1])
 return rows[-1]
# Use only a newly provisioned disposable emulator without installed models.
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
p=OUT/'Tabela.csv';data=b'Nazwa,Cena\nA,1\nB,2\n';p.write_bytes(data);adb('push',str(p),'/sdcard/Documents/BobQA/Tabela.csv')
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
tap(node('Projekt:'))
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)))
node('Projekt: BobQA')
# Valid local read while no text engine is present.
send('Sprawdz strukture CSV w pliku Tabela.csv','CSV:')
first=journal()
send('Napisz krotka opowiesc o jesiennym lesie.','Nie mam teraz dostępnego modelu tekstowego.','interrupted_generation')
capture('native070-missing-model')
# After real force-stop/restart, interrupted pair persists; no implicit public
# source job and no old verified CSV topic borrowed for research.
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert journal()[:len(first)]==first
for q in ('Jakie sa zalety i wady tego rozwiazania?','Przeszukaj internet o tym projekcie','Wyszukaj w internecie'):
 row=send(q,'Nie mam potwierdzonej odpowiedzi, do której mogę się odnieść.','interrupted_generation')
 assert 'query' not in row['anchor'] and 'links' not in row['anchor'] and 'readSources' not in row['anchor']
capture('native070-unbound')
# Explicit new standalone local goal still works, even after three holds.
send('Sprawdz strukture CSV w pliku Tabela.csv','CSV:')
assert adb('exec-out','cat','/sdcard/Documents/BobQA/Tabela.csv')==data
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
capture('native070-new-local')
print('PASS native no-model visible interrupted reply, restarted unbound followups held, valid local tool before/after, unchanged source and no model download',flush=True)
