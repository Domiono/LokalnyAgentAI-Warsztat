"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from read_resume_fixture067 import FILES,STEPS,RESTORED,EXACT
 files=FILES
 for name,content in files.items():
  target=d/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   for i,(q,expected) in enumerate(STEPS):
    reply=send(q,expected,"readresume067-"+str(i)+".png")
    if i==4:expect(reply).not_to_contain_text("Ostatni wynik lokalnego narzędzia")
   assert not (d/"output.txt").exists()
   assert {n:(d/n).read_bytes() for n in files}==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  import sqlite3
  db=sqlite3.connect(d/'memory.sqlite')
  try:
   rows=[a[0] for a in db.execute("SELECT content FROM chat_messages WHERE role='assistant' ORDER BY id")]
   assert len(rows)==len(STEPS),len(rows)
   for new,old in EXACT.items():assert rows[new]==RESTORED+rows[old],(new,rows[new],rows[old])
  finally:db.close()
  print("PASS Windows UI: exact prior local read resume across interruption, verified saved answer bytes and natural followup")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
