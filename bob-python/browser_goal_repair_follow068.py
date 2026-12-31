"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from goal_repair_follow_fixture068 import FILES,EXPECTED,DRIFT,PRE,POST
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
   for i,(q,e) in enumerate(PRE):
    reply=send(q,e,"goalrepairfollow068-pre-"+str(i)+".png")
    assert (d/"Config.json").read_bytes()==FILES["Config.json"]
   expect(page.get_by_role("button",name="Zapisz poprawkę",exact=True)).to_be_visible()
   (d/"Config.json").write_bytes(DRIFT)
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Aktualny wynik różni się")
   assert (d/"Config.json").read_bytes()==DRIFT
   page.screenshot(path=str(ROOT/"goalrepairfollow068-stale.png"))
   (d/"Config.json").write_bytes(FILES["Config.json"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano Config.json")
   assert (d/"Config.json").read_bytes()==EXPECTED
   for i,(q,e) in enumerate(POST):
    reply=send(q,e,"goalrepairfollow068-post-"+str(i)+".png")
    if i==3:expect(reply).to_contain_text("1. Second.json");expect(reply).to_contain_text("2. Third.json")
    assert (d/"Config.json").read_bytes()==EXPECTED
    assert {n:(d/n).read_bytes() for n in FILES if n!="Config.json"}=={n:b for n,b in FILES.items() if n!="Config.json"}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: goal evidence→natural review-only repair, exact stale approval held, ambiguous and conflicting results handled")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
