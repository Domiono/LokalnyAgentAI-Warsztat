"""Actual Windows UI, deterministic public web boundary, no live external traffic."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,re
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from source_rejection_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td};memory=d/'memory.sqlite';log=d/'reads.log'
 script="""import gui,web_search,public_web,source_rejection_fixture069 as f,os
gui.public_status=lambda:True
def search(q):
 with open(os.environ['BOB_QA_READ_LOG'],'a',encoding='utf-8') as out:out.write('search '+q+'\\n')
 return f.search(q)
def read(u):
 with open(os.environ['BOB_QA_READ_LOG'],'a',encoding='utf-8') as out:out.write('read '+u+'\\n')
 return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
"""
 env['BOB_QA_READ_LOG']=str(log)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18143','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);expect(page.locator('#chat-input')).to_have_value(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();return last.inner_text()
   def sources(expected):
    # The desktop strips raw URL prose and renders actual clickable links.
    last=page.locator('#chat-history .bubble').last
    links=last.get_by_role('link',name=re.compile(r'Zobacz stronę S[1-9]'))
    expect(links).to_have_count(len(expected))
    assert [links.nth(i).get_attribute('href') for i in range(len(expected))]==expected
    with closing(sqlite3.connect(memory)) as db:
     row=db.execute("SELECT a.detail FROM chat_messages m JOIN chat_anchors a ON m.id=a.message_id WHERE m.id=(SELECT MAX(id) FROM chat_messages) AND m.role='assistant'").fetchone()
    assert row is not None
    anchor=json.loads(row[0]);assert anchor['sources']==expected and [x['url'] for x in anchor['read_sources']]==expected
   send(SEARCH,"Sprawdziłem publiczne strony");sources(URLS)
   seen=log.read_text().splitlines();assert seen==["search "+Q,"read "+URLS[0],"read "+URLS[1]];send(REJECT,'Zapamiętałem odrzucenie');assert log.read_text().splitlines()==seen
   with closing(sqlite3.connect(memory)) as db:raw=db.execute("SELECT value FROM chat_options WHERE name='source_rejection069'").fetchone()[0]
   assert URLS[0] in raw and Q not in raw and 'obsluguje format' not in raw
   send(REPEAT,'Powtórne publiczne wyszukiwanie z Twoim wyłączeniem');sources([URLS[1]]);assert log.read_text().splitlines()[len(seen):]==['search '+Q,'read '+URLS[1]]
   page.goto("about:blank");page.goto(url)
   seen=log.read_text().splitlines();send(OTHER_REPEAT,'Nie mam aktywnych odrzuconych');assert log.read_text().splitlines()==seen
   send(EXPLICIT,'Powtórne publiczne wyszukiwanie z Twoim wyłączeniem');sources([URLS[1]]);assert log.read_text().splitlines()[len(seen):]==['search '+Q,'read '+URLS[1]]
   send(CLEAR,'Usunąłem odrzucenia');seen=log.read_text().splitlines();send(EXPLICIT,'Nie mam aktywnych odrzuconych');assert log.read_text().splitlines()==seen
   send(SEARCH,'Sprawdziłem publiczne strony');sources(URLS);assert log.read_text().splitlines()[len(seen):]==['search '+Q,'read '+URLS[0],'read '+URLS[1]];page.screenshot(path=str(ROOT/'source-rejection069.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
