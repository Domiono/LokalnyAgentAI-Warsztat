"""Inert actual native UI gate for disposable API35 emulator. Fake process/transport only."""
import os,json,hashlib,time,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,capture,last_turn
from android_input065 import send_exact
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob'
MESSAGE='Nie przekazałem pytania do modelu, bo potrzebuje poprzedniego tekstu lub wyniku w pełnej postaci. Podaj krótszy fragment i ponów pytanie albo zadaj samodzielne pytanie.'
LONG=('QA dlugi opis fikcyjnej wyspy i zatoki. '*120).strip()
def private(*a):return adb('shell','run-as',pkg,*a)
def journal():
    raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml')
    entry=ET.fromstring(raw).find("string[@name='chat_history']")
    return json.loads(entry.text) if entry is not None else []
def notes():
    raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml')
    entry=ET.fromstring(raw).find("string[@name='personal_memory']")
    return json.loads(entry.text) if entry is not None else []
def trace():return adb('logcat','-d','-s','BobReceiptQA:I').decode()
def start():
    adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
def turn(q,expected,visible=None):
    tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
    send_exact(q);node(visible or expected[:80]);last_turn(expected,submitted=q,exact=True)
    return journal()
adb('shell','am','force-stop',pkg);private('mkdir','-p','files')
private('touch','files/qa-light-coder067','files/qa-draft-receipt072')
adb('logcat','-c')
try:
    start();assert journal()==[]
    h1=turn('Napisz opis: dluga fikcyjna wyspa.',LONG,'QA dlugi opis fikcyjnej wyspy')
    assert h1[-1]['anchor']=={'kind':'writing'}
    h2=turn('Kontynuuj.',MESSAGE,'Nie przekazałem pytania do modelu')
    assert h2[:-2]==h1 and h2[-1]['anchor']['kind']=='interrupted_generation'
    log=trace();assert log.count('complete long')==1 and log.count('count-drop 072')>=1 and 'UNEXPECTED' not in log and log.count('complete ')==1,log
    capture('required-context072-hold')
    adb('shell','am','force-stop',pkg);start();assert journal()==h2
    h3=turn('Napisz opis: nowy temat o lesie.','QA nowy niezalezny temat.')
    assert h3[:-2]==h2
    h4=turn('Napisz opis jeziora w pieciu slowach.','Ciche jezioro odbijalo jasne chmury.')
    assert h4[:-2]==h3
    h5=turn('W trzech slowach.','Jezioro odbija chmury.')
    assert h5[:-2]==h4
    capture('required-context072-retry')
    log=trace()
    assert [log.count('complete '+x) for x in ('long','independent','short','revision-first','revision-retry')]==[1]*5,log
    assert log.count('complete ')==5 and 'UNEXPECTED' not in log,log
    assert 'complete revision-retry rows=6' in log,log
    assert hashlib.sha256(adb('exec-out','run-as',pkg,'cat','files/bielik-15b-chat.gguf')).hexdigest()==hashlib.sha256(b'chat').hexdigest()
    # Original exact five completions above; new memory owner boundary below.
    owner_steps=(
        ('Zapamietaj, ze lubie zielone kubki.','Zapamiętałem',['lubie zielone kubki.']),
        ('Zapamietaj, ze mam na imie Iga.','Zapamiętałem',['mam na imie Iga.','lubie zielone kubki.']),
        ('Jak mam na imie?','Masz na imię Iga.',['mam na imie Iga.','lubie zielone kubki.']),
        ('Napisz opis: temat o latarni.','QA opis fikcyjnej latarni.',['mam na imie Iga.','lubie zielone kubki.']),
        ('Zamiast tego, zapamietaj, ze mam na imie Lena.','Niczego nie zmieniłem',['mam na imie Iga.','lubie zielone kubki.']),
        ('Jak mam na imie?','Masz na imię Iga.',['mam na imie Iga.','lubie zielone kubki.']),
        ('Skad o tym wiesz?','Skorzystałem z Twojej notatki „mam na imie Iga”.',['mam na imie Iga.','lubie zielone kubki.']),
        ('Zamiast tego, zapamietaj, ze mam na imie Lena.','Poprawiłem pamięć',['mam na imie Lena.','lubie zielone kubki.']),
    )
    for i,(query,answer,expected_notes) in enumerate(owner_steps,1):
        before=journal()
        tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
        send_exact(query);node(answer);last_turn(answer,submitted=query)
        after=journal();assert after[:-2]==before and after[-2]['content']==query and answer in after[-1]['content'] and notes()==expected_notes
        node('Ta wiadomość: standardowo');node('Ostatnia wysłana: lokalnie.')
        if i in (3,6,7):assert after[-1]['anchor']=={'kind':'local_chat_history','personal_fact':True}
        if i==4:assert after[-1]['anchor']=={'kind':'writing'}
    # A standard memory read updates the displayed receipt without selecting local.
    before=journal();saved_notes=notes();send_exact('Jak mam na imie?')
    node('Masz na imię Lena.');last_turn('Masz na imię Lena.',submitted='Jak mam na imie?',exact=True)
    assert journal()[:-2]==before and notes()==saved_notes
    node('Ta wiadomość: standardowo');node('Ostatnia wysłana: standardowo.')
    # Refused sensitive command is not an accepted user turn: the selected local
    # ceiling must remain local, last accepted receipt remains standard, no note.
    before=journal();tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
    private_query='Zapamietaj, ze moje haslo to QA syntetyczny wpis.'
    refusal='Nie zapisuję haseł, tokenów ani poufnych numerów w pamięci rozmowy.'
    send_exact(private_query);node(refusal);last_turn(refusal,omitted=private_query)
    assert journal()[:-1]==before and journal()[-1]['role']=='assistant' and notes()==saved_notes
    node('Ta wiadomość: lokalnie');node('Ostatnia wysłana: standardowo.')
    # The pending local selection now belongs to this explicitly sent fact read.
    before=journal();send_exact('Jak mam na imie?')
    node('Masz na imię Lena.');last_turn('Masz na imię Lena.',submitted='Jak mam na imie?',exact=True)
    assert journal()[:-2]==before and notes()==saved_notes
    node('Ta wiadomość: standardowo');node('Ostatnia wysłana: lokalnie.')
    capture('required-context072-owner')
    log=trace();assert log.count('complete ')==6 and log.count('complete memory-independent')==1 and 'UNEXPECTED' not in log,log
    assert hashlib.sha256(adb('exec-out','run-as',pkg,'cat','files/bielik-15b-chat.gguf')).hexdigest()==hashlib.sha256(b'chat').hexdigest()
    Path('result/required-context072-trace.txt').write_text(log)
    print('PASS actual Android UI combined context and current owner: stale name correction held, fresh provenance accepted, unrelated note intact',flush=True)
    print('PASS actual Android UI synthetic transport: exact natural followup held with no completion, restart history exact, independent turn succeeded, both short revisions carried full required source; no model inference',flush=True)
finally:
    adb('shell','am','force-stop',pkg)
    private('rm','-f','files/qa-light-coder067','files/qa-draft-receipt072','files/model.gguf','files/bielik-15b-chat.gguf')
