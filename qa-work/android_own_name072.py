"""Inert disposable native ordinary UI test; never a physical user's device."""
import os,time,json,subprocess,shlex,xml.etree.ElementTree as ET
from android_controls import adb,node,tap,capture,last_turn,dump
from android_input065 import send_exact
from own_name_ui_fixture072 import STEPS,STALE,STALE_NOTES,EMPTY,fact
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';act=pkg+'/pl.localagent.ai.MainActivity'
def read_prefs():
    for _ in range(10):
        b=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml')
        try:r=ET.fromstring(b);assert r.tag=='map';return r
        except (ET.ParseError,ValueError):time.sleep(.5)
    raise AssertionError('No valid disposable preferences')
def history(p):return json.loads(p.findtext("string[@name='chat_history']",'[]'))
def notes(p):return json.loads(p.findtext("string[@name='personal_memory']",'[]'))
def restart():
    adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',act);time.sleep(6)
def send(i,item):
    q,e,n=item;send_exact(q);last_turn(e,submitted=q)
    # Last-turn persisted proof plus actual visible reply, not synthetic response.
    node(e);capture('ownname072-'+str(i));p=read_prefs();assert notes(p)==n
    row=history(p)[-1]
    if fact(q):assert row.get('anchor')=={'kind':'local_chat_history','personal_fact':True},row
    print('PASS actual Android own-name UI',i,e,flush=True)
adb('shell','am','start','-W','-n',act);time.sleep(6)
# Explicitly prove empty disposable app profile before any UI write.
presence=subprocess.run(['adb','shell','run-as',pkg,'test','-e','shared_prefs/private_agent.xml'],capture_output=True,timeout=20)
assert presence.returncode in (0,1) and not presence.stdout.strip() and not presence.stderr.strip()
if presence.returncode==0:
    initial=read_prefs();assert notes(initial)==[] and history(initial)==[]
# On fresh disposable app only, first send with known synthetic note; no old profile permitted.
for i,item in enumerate(STEPS):
    if i==4:restart()
    send(i,item)
    if i==0:assert len(history(read_prefs()))==2
# Stale injection: only synthetic exact known note while preserving all old history
# and other prefs, no raw preference or key bytes emitted or copied to public files.
adb('shell','am','force-stop',pkg)
p=read_prefs();assert notes(p)==['mam na imie Ola.'] and history(p)[-1]['content']=='Masz na imię Ola.'
entry=p.find("string[@name='personal_memory']");assert entry is not None
old_history=p.findtext("string[@name='chat_history']");entry.text=json.dumps(STALE_NOTES,ensure_ascii=False)
expected=ET.tostring(p,encoding='utf-8',xml_declaration=True)
command='run-as '+pkg+' sh -c '+shlex.quote('cat > shared_prefs/private_agent.xml')
proc=subprocess.run(['adb','shell',command],input=expected,capture_output=True,timeout=30)
assert proc.returncode==0 and not proc.stdout and not proc.stderr
live=read_prefs();assert notes(live)==STALE_NOTES and live.findtext("string[@name='chat_history']")==old_history
adb('shell','am','start','-W','-n',act);time.sleep(6)
for i,item in enumerate(STALE,len(STEPS)):send(i,item)
# Explicit fresh-owner reset of disposable emulator app only. This proves no
# old note after reset, not a simultaneous separate OS-user/profile test.
assert adb('shell','pm','clear',pkg).strip()==b'Success'
adb('shell','am','start','-W','-n',act);time.sleep(6)
for i,item in enumerate(EMPTY,len(STEPS)+len(STALE)):send(i,item)
print('PASS native Android ordinary own-name source/correction, duplicate/conflict/stale/reset held, disposable fresh app owner reveals no old note',flush=True)
