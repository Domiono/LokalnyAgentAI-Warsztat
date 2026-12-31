"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,sqlite3,json,contextlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from crash_scan_fixture069 import cases
 sys.path.insert(0,str(ROOT/"tests"));from crash_compare_reference069 import run_evidence
 from agent import Workspace
 fs=cases();files={n:fs[n] for n in ("old.log","new.log","key.log","binary.log")}
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 expected,ids=run_evidence(Workspace(d),"old.log","new.log")
 def anchor():
  with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
   return json.loads(db.execute("SELECT a.detail FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id WHERE m.id=(SELECT MAX(id) FROM chat_messages)").fetchone()[0])
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    prior=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(prior+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Porównaj awarie w logach old.log i new.log",expected.split("\n")[0],"crashscan069-good.png")
   for line in expected.split("\n"):expect(last).to_contain_text(line)
   saved=anchor();assert saved["scope"]=="crashcompare062" and saved["crash_categories062"]==ids
   assert "trace " not in last.inner_text()
   send("Porównaj awarie w logach old.log i key.log","Wybierz dwa różne pliki","crashscan069-key.png");assert "crash_categories062" not in anchor()
   send("Porównaj awarie w logach old.log i binary.log","Wybierz dwa różne pliki","crashscan069-binary.png");assert "crash_categories062" not in anchor()
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: exact large log report and same evidence category IDs, private-marker/binary held, no raw data, source unchanged")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
  for stream in (p.stdout,p.stderr):
   if stream is not None and not stream.closed:stream.close()
