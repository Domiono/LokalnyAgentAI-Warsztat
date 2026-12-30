"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'project.godot': '[input]\nmove={\n"events":[]\n}\n', 'player.gd': 'extends Node\nfunc step():\n    if Input.is_action_pressed(&"move"):\n        pass\n    if Input.is_action_just_pressed("jump"):\n        pass\n    if Input.get_action_strength(\'ui_accept\') > 0:\n        pass\n    var a = "Input.is_action_pressed(\'fake\')"\n    # Input.is_action_pressed("fake2")\n    var b = """\n    Input.is_action_just_released("fake3")\n    """\n    var c = my.Input.is_action_pressed("fake4")\n', 'secret.gd': "Input.is_action_pressed('private_act')"}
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
   last=send("Sprawdź brakujące akcje sterowania Godot","Jawne wywołania Input w GDScript: 3","inputusage054-found.png")
   body=last.inner_text()
   for value in ("project.godot: 1","akcje ui_ pominięte: 1","player.gd:5 — jump"):assert value in body,body
   for value in ("fake","private_act","secret.gd","player.gd:3","ui_accept"):assert value not in body,body
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: cross-check literal Input calls against Godot mapping, exact missing candidate, comment/string and built-in exclusion, files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
