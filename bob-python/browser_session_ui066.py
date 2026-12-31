"""Actual Windows Chromium WWW navigation using deterministic public boundary."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r'''
import gui,web_search,public_web,browser_session_fixture066 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==f.URLS,(queries,reads)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td}
 from browser_session_fixture066 import A,B,C,QUERY,BODY_C
 p=subprocess.Popen([sys.executable,'-c',SERVER,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split('adres: ',1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else []);page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator('#browser066-toggle').click();panel=page.locator('#browser066-panel');expect(panel).to_be_visible();expect(page.locator('#chat-page')).to_be_hidden()
   page.locator('#browser066-address').fill(QUERY);page.locator('#browser066-search').click();expect(page.locator('#browser066-text')).to_contain_text('Wyniki publicznego wyszukiwania')
   page.locator('#browser066-links button').first.click();expect(page.locator('#browser066-current')).to_have_text(A);expect(page.locator('#browser066-text')).to_contain_text('Synthetic page Alpha')
   expect(page.locator('#browser066-visual')).to_have_attribute('href',A)
   page.context.route(A,lambda route:route.fulfill(status=200,content_type='text/html',body='<h1>Actual visual synthetic Alpha</h1>'))
   with page.context.expect_page() as popup:page.locator('#browser066-visual').click()
   visual=popup.value;visual.wait_for_load_state();expect(visual.locator('h1')).to_have_text('Actual visual synthetic Alpha');assert visual.evaluate("window.opener===null && document.referrer==='' ");visual.close()
   page.locator('#browser066-links').get_by_role('button',name='Czytaj Beta · '+B).click();expect(page.locator('#browser066-current')).to_have_text(B)
   page.locator('#browser066-back').click();expect(page.locator('#browser066-current')).to_have_text(A);expect(page.locator('#browser066-forward')).to_be_enabled()
   page.locator('#browser066-forward').click();expect(page.locator('#browser066-current')).to_have_text(B);expect(page.locator('#browser066-status')).to_contain_text('bez ponownego połączenia')
   page.locator('#browser066-links').get_by_role('button',name='Nieudany odczyt',exact=False).click();expect(page.locator('#browser066-status')).to_contain_text('HTTP 404');expect(page.locator('#browser066-current')).to_have_text(B)
   page.locator('#browser066-back').click();expect(page.locator('#browser066-current')).to_have_text(A)
   page.locator('#browser066-links').get_by_role('button',name='Czytaj Gamma · '+C).click();expect(page.locator('#browser066-current')).to_have_text(C);expect(page.locator('#browser066-forward')).to_be_disabled()
   page.screenshot(path=str(ROOT/'browser066-current.png'));page.locator('#browser066-share').click();expect(page.locator('#chat-page')).to_be_visible();expect(page.locator('#chat-history .bubble').last).to_contain_text(BODY_C);page.screenshot(path=str(ROOT/'browser066-shared.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print('PASS Windows actual WWW panel: local cached navigation, visual source, failed read retained, exact share with no refetch')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
