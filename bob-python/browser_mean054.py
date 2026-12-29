"""Actual Windows UI named numerical repairs, no model or arbitrary project run."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
alpha=b'extends RefCounted\nfunc average(a: float,b: float) -> float:\n    return a + b / 2.0\n'
stock=b'def average(a,b):\n    return a + b / 2\n'
wrong=alpha.replace(b"a + b / 2.0",b"(a + b) / 2.0")
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for name,raw in [('alpha.gd',alpha),('inventory.py',stock),('decoy.gd',alpha),('wrong.gd',wrong)]:(project/name).write_bytes(raw)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18085','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name))
    assert (project/'decoy.gd').read_bytes()==alpha and (project/'wrong.gd').read_bytes()==wrong
   send("Popraw średnią z dwóch liczb w pliku wrong.gd","Nie potwierdziłem bezpiecznego","mean054-held.png")
   send("Popraw średnią z dwóch liczb w pliku alpha.gd","Przygotowałem ograniczoną poprawkę alpha.gd","mean054-alpha.png")
   assert (project/'alpha.gd').read_bytes()==alpha
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert (project/'alpha.gd').read_bytes()==alpha.replace(b"a + b / 2.0",b"(a + b) / 2.0")
   send("Popraw średnią z dwóch liczb w pliku inventory.py","Przygotowałem ograniczoną poprawkę inventory.py","mean054-stock.png")
   assert (project/'inventory.py').read_bytes()==stock
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert (project/'inventory.py').read_bytes()==stock.replace(b"a + b / 2",b"(a + b) / 2.0")
   assert (project/'decoy.gd').read_bytes()==alpha and (project/'wrong.gd').read_bytes()==wrong;page.screenshot(path=str(ROOT/'mean054-saved.png'))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: named arithmetic mean precedence correction Python/GDScript, approved exact files, wrong/decoy held, no inference",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
