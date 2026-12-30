"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from errorloc_fixture060 import FILES
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content.encode())
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Czy możesz mi znaleźć komunikat błędu „Brak pliku” w projekcie?","Znalezione miejsca komunikatu w kodzie: 2","errorloc060-found.png")
   for x in ("1. a.py:3","2. b.py:5"):assert x in last.inner_text()
   assert "c.py" not in last.inner_text() and "password" not in last.inner_text()
   last=send("Pokaż drugi wynik z projektu","Wybrane miejsce 2, wiersz komunikatu 5","errorloc060-preview.png")
   assert "5: status = 'Brak pliku'" in last.inner_text()
   send("Pokaż kolejne wiersze","10: retry = 2","errorloc060-next.png")
   send("Znajdź komunikat błędu Brak pliku w projekcie","Znalezione miejsca komunikatu w kodzie: 2","errorloc060-repeat.png")
   (d/"b.py").write_bytes(original["b.py"]+b"new = 1\n")
   send("Pokaż miejsce 2","Plik zmienił się od wyszukiwania","errorloc060-changed.png")
   (d/"b.py").write_bytes(original["b.py"])
   send("Znajdź komunikat błędu token w projekcie","Podaj zwykły fragment komunikatu","errorloc060-held.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: natural Polish error location search, exact second location and next lines; stale file and protected query held, original files restored after deliberate QA mutation")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
