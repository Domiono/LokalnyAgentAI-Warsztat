"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from payload_key_fixture068 import CART as FILES,CASES
 TASK=CASES[0][1];EXPECTED=FILES[CASES[0][2]].replace(CASES[0][3],CASES[0][4])
 import sqlite3,contextlib
 files=FILES
 for name,content in files.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Koszyk nie działa, tylko sprawdź","przed 0/4, po 4/4","payloadkey068-readonly.png")
   assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
   send(TASK,"jedną nazwę total","payloadkey068-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"cart_api.py").write_bytes(FILES["cart_api.py"]+b"# changed\n")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Projekt, dowody lub testy zmieniły się")
   assert (d/"checkout.py").read_bytes()==FILES["checkout.py"]
   page.screenshot(path=str(ROOT/"payloadkey068-stale.png"))
   (d/"cart_api.py").write_bytes(FILES["cart_api.py"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano checkout.py")
   assert {name:(d/name).read_bytes() for name in files}=={**FILES,"checkout.py":EXPECTED}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural local API payload mismatch, independent 0/4→4/4, producer drift held, exact consumer bytes approved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
