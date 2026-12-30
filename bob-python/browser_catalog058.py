"""Actual local Chromium command catalog with editable, non-executing examples."""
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
   field=page.locator('#chat-input');send=page.locator('#chat-send');hist=page.locator('#chat-history .bubble')
   field.fill('Pokaż polecenia');send.click();expect(hist.last).to_contain_text('Wybierz temat przykładów');expect(send).to_be_enabled();count=hist.count();hist.last.get_by_role('button',name='Grafika i modele 3D').click();expect(field).to_have_value('Pokaż polecenia do grafiki');expect(hist).to_have_count(count);page.screenshot(path=str(ROOT/'catalog058-menu.png'))
   send.click();expect(hist.last).to_contain_text('Przykładowe polecenia: Grafika i modele 3D');expect(send).to_be_enabled();count=hist.count();hist.last.get_by_role('button',name='Atlas czterech tekstur').click();expect(field).to_have_value('Zrób atlas tekstur a.png b.png c.png d.png jako atlas.png');expect(hist).to_have_count(count);assert not (Path(td)/'atlas.png').exists();page.screenshot(path=str(ROOT/'catalog058-filled.png'))
   hist.last.get_by_role('button',name='Mapa normalna z wysokości').click();expect(field).to_have_value('Zrób atlas tekstur a.png b.png c.png d.png jako atlas.png');expect(hist).to_have_count(count);page.screenshot(path=str(ROOT/'catalog058-draft.png'))
   field.fill('Przelicz 200 bar na MPa');send.click();expect(hist.last).to_contain_text('200 bar = 20 MPa.');expect(page.get_by_role('button',name='Atlas czterech tekstur')).to_have_count(0);page.screenshot(path=str(ROOT/'catalog058-stale.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print('PASS actual Windows UI: category and editable example insertion, no automatic send or file, existing draft kept, stale controls gone')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
