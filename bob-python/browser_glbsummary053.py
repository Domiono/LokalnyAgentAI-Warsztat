"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 import runpy
 fixture=runpy.run_path(str(ROOT/'tests/test_glb_summary053.py'))['fixture']
 files={"mesh.glb":fixture(),"bad.glb":b"wrong"}
 for name,data in files.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź model 3D GLB w pliku mesh.glb","szacowane trójkąty: 12","glbsummary053.png")
   body=last.inner_text();assert all(x in body for x in ("siatki: 1","prymitywy: 1","wierzchołków: 24","Materiały: 1","tekstury: 1","skiny: 1","animacje: 2","ograniczony spis): 1","Nie pobrałem URI")) and "private-token" not in body
   send("Sprawdź model GLB w pliku bad.glb","Nie potwierdziłem metadanych","glbheld053.png")
   assert all((d/k).read_bytes()==v for k,v in files.items())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: model-free GLB metadata summary, exact counts, malformed input held, URI withheld, unchanged bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
