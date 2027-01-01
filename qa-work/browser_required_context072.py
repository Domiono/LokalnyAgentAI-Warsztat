"""Inert actual Windows Chromium gate. Requires reviewed disposable local source overlay."""
import os,sys,tempfile,subprocess,json,sqlite3,threading,queue
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
QA=Path(__file__).resolve().parent
MESSAGE='Nie przekazałem pytania do modelu, bo potrzebuje poprzedniego tekstu lub wyniku w pełnej postaci. Podaj krótszy fragment i ponów pytanie albo zadaj samodzielne pytanie.'
LONG=('QA dlugi opis fikcyjnej wyspy i zatoki. '*120).strip()
assert os.environ.get('BOB_TEST_ONLY')=='1'
output=Path(os.environ.get('BOB_QA_PROOF_DIR','result')).resolve();output.mkdir(parents=True,exist_ok=True)
def history(root):
    db=sqlite3.connect(str(root/'memory.sqlite'))
    try:return db.execute('SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id').fetchall()
    finally:db.close()
def notes(root):
    db=sqlite3.connect(str(root/'memory.sqlite'))
    try:
        row=db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()
        return json.loads(row[0]) if row else []
    finally:db.close()
def trace(root):
    p=root/'wire.jsonl';return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()] if p.exists() else []
def begin(root):
    (root/'stop.request').unlink(missing_ok=True)
    env={**os.environ,'HOME':str(root),'USERPROFILE':str(root),'BOB_QA_ROOT':str(root)}
    p=subprocess.Popen([sys.executable,str(QA/'required_context_desktop_server072.py')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,text=True)
    result=queue.Queue(maxsize=1);threading.Thread(target=lambda:result.put(p.stdout.readline()),daemon=True).start()
    try:line=result.get(timeout=20)
    except queue.Empty:
        (root/'stop.request').touch();p.communicate(timeout=20);raise AssertionError('QA GUI startup timed out')
    assert 'adres: http://127.0.0.1:' in line
    return p,line.strip().split('adres: ',1)[1]
def stop(root,p):
    (root/'stop.request').touch()
    stdout,stderr=p.communicate(timeout=20)
    assert p.returncode==0 and 'QA_MANAGED_CHILDREN_STOPPED' in stdout,stderr
    for f in (p.stdout,p.stderr):
        if f is not None:f.close()
with tempfile.TemporaryDirectory() as td:
    root=Path(td);(root/'qa-receipt-disposable').write_text('synthetic-only');source=root/'source.txt';source.write_bytes(b'unchanged synthetic')
    p,url=begin(root)
    try:
        with sync_playwright() as pw:
            kwargs={'headless':True}
            if os.environ.get('BOB_QA_CHROMIUM'):kwargs['executable_path']=os.environ['BOB_QA_CHROMIUM']
            browser=pw.chromium.launch(**kwargs);page=browser.new_page(viewport={'width':480,'height':920});expect.set_options(timeout=60000)
            page.goto(url);expect(page.locator('#chat-history .bubble')).to_have_count(0)
            def turn(q,n,answer):
                page.locator('#turn-ceiling071').select_option('local_only')
                page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
                expect(page.locator('#chat-history .bubble')).to_have_count(n)
                expect(page.locator('#chat-send')).to_be_enabled()
                expect(page.locator('#chat-history .bubble').last).to_contain_text(answer)
            turn('Napisz opis: dluga fikcyjna wyspa.',2,LONG[:80])
            h1=history(root);assert h1[-1][1]==LONG and json.loads(h1[-1][3])=={'kind':'writing'}
            turn('Kontynuuj.',4,MESSAGE)
            h2=history(root);assert h2[:-2]==h1 and h2[-2][1]=='Kontynuuj.' and h2[-1][1]==MESSAGE and json.loads(h2[-1][3])['kind']=='interrupted_generation'
            t=trace(root);assert [r['completion'] for r in t if 'completion'in r]==['long'] and any(r.get('count_drop') for r in t)
            page.screenshot(path=str(output/'receipt072-held.png'))
            # Actual server shutdown, new session on same disposable SQLite.
            page.close();stop(root,p);p,url=begin(root)
            page=browser.new_page(viewport={'width':480,'height':920});page.goto(url)
            expect(page.locator('#chat-history .bubble')).to_have_count(4);assert history(root)==h2
            turn('Napisz opis: nowy temat o lesie.',6,'QA nowy niezalezny temat.')
            turn('Napisz opis jeziora w pieciu slowach.',8,'Ciche jezioro odbijalo jasne chmury.')
            turn('W trzech slowach.',10,'Jezioro odbija chmury.')
            h5=history(root);assert h5[:4]==h2 and h5[-2][1]=='W trzech slowach.' and h5[-1][1]=='Jezioro odbija chmury.'
            t=trace(root);assert [r['completion'] for r in t if 'completion'in r]==['long','independent','short','revision-first','revision-retry']
            assert [r['rows'] for r in t if r.get('completion')=='revision-retry']==[6]
            assert not any(r.get('unexpected_completion') for r in t) and source.read_bytes()==b'unchanged synthetic'
            page.screenshot(path=str(output/'receipt072-retry.png'))
            # Preserve the original five-completion proof above, then exercise the
            # integrated owner/name guard across a real new writing turn.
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
                before=history(root);turn(query,10+2*i,answer);after=history(root)
                assert after[:-2]==before and after[-2][1]==query and answer in after[-1][1] and notes(root)==expected_notes
                if i in (3,6,7):assert json.loads(after[-1][3])=={'kind':'local_chat_history','personal_fact':True}
                if i==4:assert json.loads(after[-1][3])=={'kind':'writing'}
            t=trace(root);assert [r['completion'] for r in t if 'completion'in r]==['long','independent','short','revision-first','revision-retry','memory-independent']
            assert not any(r.get('unexpected_completion') for r in t) and source.read_bytes()==b'unchanged synthetic'
            page.screenshot(path=str(output/'receipt072-owner.png'));browser.close()
            print('PASS actual Windows UI combined context and current owner: stale name correction held, fresh provenance accepted, unrelated note intact',flush=True)
            (output/'receipt072-wire.json').write_text(json.dumps(t,indent=2))
            stop(root,p);p=None
        print('PASS actual Windows UI synthetic managed transport: held no completion, persisted restart, independent task and exact source-bound revision retry; no inference')
    finally:
        if p is not None and p.poll() is None:stop(root,p)
