"""Actual public feed + deliberate article handoff in Chromium; never prefetch."""
import os,subprocess,tempfile,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18081','--memory',str(Path(td)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 try:
  url=p.stdout.readline().strip().split('adres: ',1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();return last
   last=send('Przeczytaj RSS https://www.w3.org/news/feed/','RSS — publiczny kanał W3C');assert 'nie odczytałem artykułu' in last.inner_text();assert 'Źródła odczytane przez Boba:' not in last.inner_text()
   visual=last.get_by_role('link',name='Zobacz artykuł 1 (nieodczytany, nowa karta)');expect(visual).to_be_visible();target=visual.get_attribute('href');assert target.startswith('https://www.w3.org/news/') and target!='https://www.w3.org/news/feed/'
   expect(visual).to_have_attribute('rel','noopener noreferrer');assert len(page.context.pages)==1;before=page.locator('#chat-history .bubble').count();page.screenshot(path=str(ROOT/'feedlinks058-chat.png'))
   with page.context.expect_page() as popup:visual.click()
   opened=popup.value;opened.wait_for_load_state('domcontentloaded',timeout=60000);expect(opened.locator('h1').first).to_be_visible();assert opened.url==target and 'Just a moment' not in opened.title();assert opened.evaluate('window.opener===null && document.referrer===\"\"');opened.screenshot(path=str(ROOT/'feedlinks058-page.png'));opened.close();expect(page.locator('#chat-history .bubble')).to_have_count(before)
   send('Jaki dzień tygodnia 2026-12-30?','środa');expect(page.get_by_role('link',name='Zobacz artykuł 1 (nieodczytany, nowa karta)')).to_have_count(0);page.screenshot(path=str(ROOT/'feedlinks058-stale.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print('PASS actual Windows UI: live W3C RSS un-read article opens actual public HTML in separate tab, no opener/referrer, no stale links or chat read claim',flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
