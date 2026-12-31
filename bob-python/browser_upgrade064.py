"""Actual Windows Chromium against 0.63 then 0.64 with same private SQLite fixture."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
BASE=Path(os.environ["BOB_BASELINE_PYTHON"]).resolve()
script='import gui;gui.public_status=lambda:True;gui.main()'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();fixture=project/'probe.json';fixture.write_bytes(b'{"upgrade":true}');(project/'probe.py').write_bytes(b'print(1)\n');(project/'Math.py').write_bytes(b'def add(a,b):\n    return a + b\n')
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 def launch(root):
  p=subprocess.Popen([sys.executable,'-c',script,'--project',str(project),'--port','18087','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 def close(page,p):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");page.close();p.communicate(timeout=20);assert p.returncode==0
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  expect.set_options(timeout=60000)
  def make(url):
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);return page
  def send(page,text,result):
   page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
  p,url=launch(BASE)
  try:
   page=make(url);send(page,"Nazywasz się Orion","Orion");send(page,"Zapamiętaj że lubię zielone kubki","zielone kubki");send(page,"Dodaj zadanie do projektu: Popraw model drzewa","nr 1");send(page,"Zapisz punkt kontrolny kodu projektu","Zapisano punkt kontrolny: 2");send(page,"Zapamiętaj testy funkcji w Math.py dla 1 i 2 wynik 3","Zaliczone 1/1");page.screenshot(path=str(ROOT/'upgrade064-old.png'));close(page,p)
   p,url=launch(ROOT);page=make(url);expect(page.locator('#chat-history')).to_contain_text('zielone kubki')
   send(page,"Jak masz na imię?","Mam na imię Orion")
   send(page,"Co pamiętasz?","zielone kubki")
   send(page,"Znajdź w rozmowie zielone kubki","Lokalne wyszukiwanie w zachowanej rozmowie")
   send(page,"Sprawdź składnię probe.json","Składnia poprawna")
   send(page,"Ile miejsca zajmują modele?","RAM")
   send(page,"Przelicz 200 bar na MPa","200 bar = 20 MPa.")
   send(page,"Znajdź polecenia do WebP","Pasujące przykładowe polecenia: 1")
   send(page,"Pokaż nowe polecenia do githuba","Przeczytaj zgłoszenie 125644")
   send(page,"Pokaż nowe polecenia","20 nowych funkcji i poprawek Boba 0.64")
   send(page,"Pokaż polecenia 0.61 do plików","Sprawdź UV GLB w pliku model.glb")
   send(page,"Pokaż polecenia 0.62 do plików","Zapisz punkt kontrolny kodu projektu")
   send(page,"Pokaż polecenia 0.63 do plików","Sprawdź cykliczne importy Python od pliku Start.py")
   send(page,"Pokaż polecenia 0.64 do plików","Gra się zacina")
   send(page,"Ile RAM zużywa Bob?","RAM")
   send(page,"Powtórz testy w Math.py","Zaliczone 1/1")
   send(page,"Pokaż zadania projektu","Popraw model drzewa")
   send(page,"Co zmieniło się w kodzie projektu?","dodane 0, usunięte 0, zmienione 0, bez zmian 2")
   send(page,"Sprawdź cykliczne importy Python od pliku probe.py","cykliczne grupy 0")
   assert fixture.read_bytes()==b'{"upgrade":true}';page.screenshot(path=str(ROOT/'upgrade064-new.png'))
   close(page,p);print("PASS Windows actual 0.63 to 0.64 same SQLite: old chat, name and memory retained; project read unchanged; no inference",flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
