"""Actual Windows UI named numerical repairs, no model or arbitrary project run."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
raw=b'extends Node\r\nconst UI_SPEED: float = 2.5 # menu animation\r\nconst OTHER = 2.5\r\nfunc _ready():\r\n\tpass\r\n'
expected=b'extends Node\r\nconst UI_SPEED: float = 3.5 # menu animation\r\nconst OTHER = 2.5\r\nfunc _ready():\r\n\tpass\r\n'
bad=b'extends Node\r\nconst UI_SPEED: float = 2.5 # menu animation\r\nconst OTHER = 2.5\r\nfunc _ready():\r\n\tpass\r\nconst UI_SPEED = 2.5\r\n'
good=b'extends Node\r\nconst UI_SPEED: float = 4.5 # menu animation\r\nconst OTHER = 2.5\r\nfunc _ready():\r\n\tpass\r\n'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for name,content in [('menu.gd',raw),('bad.gd',bad),('good.gd',good),('decoy.gd',raw)]:(project/name).write_bytes(content)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18085','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name))
    assert (project/'decoy.gd').read_bytes()==raw and (project/'bad.gd').read_bytes()==bad and (project/'good.gd').read_bytes()==good
   send("Zmien stala UI_SPEED z 2.5 na 3.5 w pliku bad.gd","Nie potwierdziłem jednej prostej stałej numerycznej","const057-held.png")
   send("Zmien stala UI_SPEED z 2.5 na 3.5 w pliku good.gd","Nie potwierdziłem jednej prostej stałej numerycznej","const057-old.png")
   send("Zmien stala UI_SPEED z 2.5 na 3.5 w pliku menu.gd","Przygotowałem zmianę stałej UI_SPEED","const057-proposal.png")
   assert (project/'menu.gd').read_bytes()==raw
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert (project/'menu.gd').read_bytes()==expected
   assert (project/'decoy.gd').read_bytes()==raw and (project/'bad.gd').read_bytes()==bad and (project/'good.gd').read_bytes()==good
   page.screenshot(path=str(ROOT/'const057-saved.png'))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: exact named numeric GDScript constant changed after approval; other bytes, CRLF and files unchanged, duplicate and wrong prior held",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
