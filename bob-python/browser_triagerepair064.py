"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from triage_repair_fixture064 import FILES,EXPECTED,MOVED,Q,REPAIR,FIRST,PROPOSAL
 files=FILES
 for name,content in files.items():(d/name).parent.mkdir(parents=True,exist_ok=True);(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,FIRST,"triagerepair064-initial.png")
   (d/"project.godot").write_bytes(MOVED)
   send(REPAIR,"Nie przygotowałem poprawki","triagerepair064-stale.png")
   (d/"project.godot").write_bytes(FILES["project.godot"])
   send(Q,FIRST,"triagerepair064-refresh.png")
   send(REPAIR,PROPOSAL,"triagerepair064-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   result=(d/"controller.gd").read_bytes();assert result==EXPECTED
   (ROOT/"triagerepair064-result.txt").write_bytes(result)
   assert all((d/name).read_bytes()==body for name,body in FILES.items() if name!="controller.gd")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: contextual startup repair, stale diagnosis held, approved exact Godot source edit, other files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
