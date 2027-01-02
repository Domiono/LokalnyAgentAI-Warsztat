"""Inert actual native Windows Chromium ordinary owner-name gate; no model."""
import os,sys,subprocess,tempfile,sqlite3,json
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from own_name_ui_fixture072 import STEPS,STALE,STALE_NOTES,EMPTY,fact
assert sys.platform=='win32' and os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
root=Path(__file__).resolve().parents[1]/'bob-python'
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
    d=Path(td).resolve(strict=True);project=d/'project';project.mkdir();a=d/'profile-a.sqlite';b=d/'profile-b.sqlite'
    env={**os.environ,'HOME':str(d),'USERPROFILE':str(d),'LOCALAPPDATA':str(d),'PYTHONDONTWRITEBYTECODE':'1'}
    browser=pw.chromium.launch(headless=True);expect.set_options(timeout=60000)
    def start(db):
        p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18172','--memory',str(db),'--no-browser','--photo-only'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
        line=p.stdout.readline().strip();assert line.startswith('Lokalny adres: ') or 'adres: ' in line
        url=line.split('adres: ',1)[1];assert url.startswith('http://127.0.0.1:')
        page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url)
        return p,page
    def close(p,page):
        page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;page.close()
    def state(db):
        with closing(sqlite3.connect(db)) as c:
            r=c.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()
            rows=c.execute("SELECT m.id,m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id").fetchall()
            return json.loads(r[0]) if r else [],rows
    def send(db,page,i,item):
        q,e,n=item;before=state(db)[1];bubble=page.locator('#chat-history .bubble')
        expect(bubble).to_have_count(len(before));page.locator('#chat-input').fill(q);expect(page.locator('#chat-input')).to_have_value(q);page.locator('#chat-send').click()
        expect(bubble).to_have_count(min(40,len(before)+2));expect(bubble.nth(-2)).to_have_text(q);expect(bubble.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
        values,rows=state(db);assert values==n and rows[-2][1:3]==('user',q) and rows[-1][1]=='assistant' and e in rows[-1][2]
        assert not before or rows[-1][0]>before[-1][0]
        if fact(q):assert json.loads(rows[-1][3])=={'kind':'local_chat_history','personal_fact':True}
        print('PASS actual Windows Chromium own-name UI',i,e,flush=True)
    p,page=start(a)
    try:
        for i,item in enumerate(STEPS):
            if i==4:close(p,page);p,page=start(a)
            send(a,page,i,item)
        close(p,page);values,rows=state(a);assert values==['mam na imie Ola.'] and rows[-1][2]=='Masz na imię Ola.'
        with closing(sqlite3.connect(a)) as c:c.execute("UPDATE chat_options SET value=? WHERE name='personal_memory'",(json.dumps(STALE_NOTES),));c.commit()
        assert state(a)==(STALE_NOTES,rows)
        p,page=start(a)
        for i,item in enumerate(STALE,len(STEPS)):send(a,page,i,item)
        close(p,page);a_state=state(a)
        # Actual second independent local profile DB, same OS user, no old notes.
        p,page=start(b)
        for i,item in enumerate(EMPTY,len(STEPS)+len(STALE)):send(b,page,i,item)
        close(p,page);assert state(a)==a_state
        print('PASS native Windows Chromium ordinary own-name source/correction, stale/reset and second independent local profile held, first profile unchanged',flush=True)
    finally:
        if p.poll() is None:p.terminate();p.wait(timeout=10)
        browser.close()
