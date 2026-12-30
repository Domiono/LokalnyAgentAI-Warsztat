"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'project.godot': 'config_version=5\n[application]\nconfig/name="private text"\n[input]\nmove={\n"deadzone": 0.5,\n"events": [Object(InputEventKey,"physical_keycode":87)\n]\n}\njump={\n"deadzone": 0.5,\n"events": []\n}\nunknown={\n"deadzone": 0.5\n}\n[rendering]\nrenderer/rendering_method="mobile"\n'}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź sterowanie w projekcie Godot","Akcje sterowania Godot: 3","input054-found.png")
   body=last.inner_text()
   for value in ("zapisanym zdarzeniem: 1","puste: 1","niepotwierdzone: 1","move: zapisane zdarzenie","jump: brak zdarzeń","unknown: niepotwierdzone"):assert value in body,body
   for value in ("private text","physical_keycode","renderer/rendering_method"):assert value not in body,body
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: read Godot input action map with explicit bound/empty/unknown, original project unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
