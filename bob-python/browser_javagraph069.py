"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from java_import_group_fixture069 import FILES,GOAL,READ,EXPECTED,TARGET
 files=FILES
 for name,content in files.items():
  q=d/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(READ,"W 2 plikach Java","javagraph069-readonly.png")
   assert page.get_by_role("button",name="Zapisz grupę",exact=True).count()==0
   send(GOAL,"W 2 plikach Java","javagraph069-proposal.png")
   expect(page.locator("#chat-history .bubble").last).to_contain_text("jedną grupę zmian do zatwierdzenia")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/TARGET).write_bytes(FILES[TARGET]+b"// changed\n")
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("zakres projektu zmieniły")
   for name in EXPECTED:assert (d/name).read_bytes()==FILES[name]
   page.screenshot(path=str(ROOT/"javagraph069-stale.png"))
   (d/TARGET).write_bytes(FILES[TARGET])
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Po zapisie")
   assert {name:(d/name).read_bytes() for name in files}=={**FILES,**EXPECTED}
   for name in EXPECTED:(ROOT/("javagraph069-verified-"+Path(name).name)).write_bytes((d/name).read_bytes())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural problem, local Java import graph, stale held, exact approved group bytes and post-write verification")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
