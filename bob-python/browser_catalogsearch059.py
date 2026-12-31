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
   field.fill('Znajdź polecenia do kolizji Godot');send.click();expect(hist.last).to_contain_text('Pasujące przykładowe polecenia: 3');expect(hist.last.get_by_role('button',name='Utwórz statyczną kolizję Godot z GLB')).to_have_count(1);expect(send).to_be_enabled();count=hist.count()
   hist.last.get_by_role('button',name='Maski kolizji Godot').click();expected='Sprawdź maski kolizji Player i Prop w scenie masks.tscn';expect(field).to_have_value(expected);expect(hist).to_have_count(count);page.screenshot(path=str(ROOT/'catalogsearch059-filled.png'))
   hist.last.get_by_role('button',name='Kształty kolizji Godot').click();expect(field).to_have_value(expected);expect(hist).to_have_count(count);page.screenshot(path=str(ROOT/'catalogsearch059-draft.png'))
   field.fill('Znajdź polecenia do WebP');send.click();expect(hist.last).to_contain_text('Pasujące przykładowe polecenia: 1');expect(hist.last.get_by_role('button',name='Metadane obrazów WebP')).to_have_count(1);expect(page.get_by_role('button',name='Maski kolizji Godot')).to_have_count(0);page.screenshot(path=str(ROOT/'catalogsearch059-webp.png'))
   field.fill('Znajdź polecenia do qqqxyz');send.click();expect(hist.last).to_contain_text('Nie znalazłem pasującego przykładu');expect(page.get_by_role('button',name='Metadane obrazów WebP')).to_have_count(0);page.screenshot(path=str(ROOT/'catalogsearch059-empty.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print('PASS actual Windows UI: searchable local catalog, new feature examples, no automatic execution, existing draft kept, stale/no-match controls gone')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
