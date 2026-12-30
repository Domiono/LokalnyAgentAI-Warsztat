"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from orm_fixture057 import FILES
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Sprawdź ORM w materiale good.tres z teksturą packed.png","zgodne 3, niezgodne 0, niepotwierdzone 0","orm057-good.png")
   send("Sprawdź ORM w materiale swapped.tres z teksturą packed.png","zgodne 1, niezgodne 2, niepotwierdzone 0","orm057-swapped.png")
   send("Sprawdź ORM w materiale orm.tres z teksturą packed.png","wskazana tekstura jest w slocie orm_texture","orm057-orm.png")
   send("Sprawdź ORM w materiale indirect.tres z teksturą packed.png","zgodne 2, niezgodne 0, niepotwierdzone 1","orm057-indirect.png")
   send("Sprawdź ORM w materiale shader.tres z teksturą packed.png","Nie potwierdziłem deklaracji ORM","orm057-held.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: Godot ORM material declarations correct/swapped/indirect and shader held, files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
