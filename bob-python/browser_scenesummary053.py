"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 import runpy
 fixture=runpy.run_path(str(ROOT/'tests/test_scene_summary053.py'))['fixture']
 files=fixture()
 for name,data in files.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź zasoby sceny w pliku scene.tscn","jawne odwołania: 4","scenesummary053.png")
   body=last.inner_text();assert all(x in body for x in ("węzłów: 2","Istniejące: 1","brakujące: 1","UID wymagające silnika: 1","niepotwierdzone: 1","res://missing.png","nie uruchomiłem sceny")) and "token.txt" not in body
   assert all((d/k).read_bytes()==v for k,v in files.items())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: model-free Godot scene direct resource summary, exact counts, private path withheld, unchanged bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
