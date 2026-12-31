"""Actual desktop browser catalog: 0.66 non-executing controls, legacy and search."""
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
   def ask(q,expected):
    before=hist.count();field.fill(q);send.click();expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(expected);expect(send).to_be_enabled()
   ask('Pokaż nowe polecenia','Wybierz temat nowych poleceń Boba 0.66.')
   expect(hist.last.get_by_role('button')).to_have_count(8)
   count=hist.count();hist.last.get_by_role('button',name='Rozmowa, tekst i zadania',exact=True).click();expect(field).to_have_value('Pokaż polecenia 0.66 rozmowa');expect(hist).to_have_count(count)
   page.screenshot(path=str(ROOT/'catalog066-menu.png'))
   send.click();expect(hist).to_have_count(count+2);expect(hist.last).to_contain_text('Przykłady 0.66: Rozmowa, tekst i zadania.');expect(hist.last.get_by_role('button')).to_have_count(7);expect(send).to_be_enabled()
   count=hist.count();hist.last.get_by_role('button',name='Zapytaj o rzeczywiste funkcje internetu',exact=True).click();expect(field).to_have_value('Możesz przeszukiwać internet');expect(hist).to_have_count(count)
   hist.last.get_by_role('button',name='Wstaw nową treść zakończenia',exact=True).click();expect(field).to_have_value('Możesz przeszukiwać internet')
   page.screenshot(path=str(ROOT/'catalog066-editable.png'))
   ask('Znajdź polecenia do doboru narzędzi','Pasujące przykładowe polecenia: 2')
   hist.last.get_by_role('button',name='Przetestuj dobór narzędzi modelu',exact=True).click();expect(field).to_have_value('Przetestuj dobór narzędzi modelu')
   page.screenshot(path=str(ROOT/'catalog066-search.png'))
   ask('Pokaż polecenia 0.65','Wybierz temat nowych poleceń Boba 0.65.')
   expect(hist.last.get_by_role('button',name='Rozmowa i tekst',exact=True)).to_have_count(1)
   ask('Pokaż polecenia 0.64','Wybierz temat 20 nowych funkcji i poprawek Boba 0.64.')
   expect(hist.last.get_by_role('button',name='Grafika i modele 3D',exact=True)).to_have_count(1)
   page.screenshot(path=str(ROOT/'catalog066-legacy.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print('PASS Windows 0.66 catalog, inert editable controls and latest search, explicit 0.65/0.64')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
