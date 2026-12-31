"""Actual GUI + loopback HTTP; remote journal seeded as already approved.
No dispatch or mutation. Real 30s production cadence, real visibility state."""
import os,sys,subprocess,tempfile,shutil,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os,json
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import threading
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
import github_control
from github_control import RepoSession,Transport
root=Path(os.environ["BOB_QA_ROOT"])
trace=root/"trace.jsonl"; mode=root/"mode"; mode.write_text("queued")
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  with trace.open("a") as f:f.write(json.dumps(["GET",self.path])+"\n")
  if self.path=="/repos/Example/Workshop":
   body={"full_name":"Example/Workshop","default_branch":"main","private":True};status=200
  elif self.path=="/repos/Example/Workshop/actions/runs/733":
   m=mode.read_text()
   body={"id":733,"status":"completed" if m=="failed" else "queued","conclusion":"failure" if m=="failed" else None,"workflow_id":12,"head_branch":"local-agent/1111111111111111"};status=503 if m=="offline" else 200
  else:body={};status=404
  b=json.dumps(body).encode();self.send_response(status);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  with trace.open("a") as f:f.write(json.dumps(["POST",self.path])+"\n")
  self.send_error(403)
server=HTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
github_control.API="http://127.0.0.1:"+str(server.server_port)
s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel(),False)
s.repo=RepoSession("Example","Workshop",Transport("github_pat_synthetic"),s.journal)
with s.chat.db:s.chat.db.execute("INSERT INTO chat_runs(repo,run_id) VALUES(?,?)",(s.repo.key,"733"))
try:serve(s,no_browser=True)
finally:
 import sqlite3
 with sqlite3.connect(str(root/"memory.sqlite")) as db:
  summary={"runs":db.execute("SELECT COUNT(*) FROM chat_runs").fetchone()[0],"completed":db.execute("SELECT COUNT(*) FROM chat_completed WHERE run_id='733'").fetchone()[0]}
 (root/"summary.json").write_text(json.dumps(summary));server.shutdown();server.server_close()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def traces():
  try:return [json.loads(x) for x in (d/"trace.jsonl").read_text().splitlines()]
  except (FileNotFoundError,json.JSONDecodeError):return []
 def reads():return sum(x==["GET","/repos/Example/Workshop/actions/runs/733"] for x in traces())
 def wait_reads(n):
  end=time.monotonic()+15
  while reads()<n and time.monotonic()<end:time.sleep(.1)
  assert reads()==n,traces()
 def visibility(page,hidden,timeout=10):
  # Read the browser's real document state via a function, not a string
  # predicate evaluated inside the document's CSP-constrained JS.
  deadline=time.monotonic()+timeout
  while time.monotonic()<deadline:
   observed=page.evaluate("() => document.hidden")
   if observed is hidden:return
   time.sleep(.1)
  raise AssertionError(f"Native browser visibility did not become hidden={hidden}; actual={observed}")
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   # Headless Chromium can keep both tabs visible. Use a real native window,
   # and don't disable normal occlusion/renderer backgrounding. Retain the
   # default timer-throttling override so a broken 30s poll cannot pass just
   # because the OS/browser temporarily throttles timers.
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=False,args=["--no-sandbox"] if os.name!="nt" else [],
       ignore_default_args=["--disable-backgrounding-occluded-windows","--disable-renderer-backgrounding"])
   ctx=browser.new_context();page=ctx.new_page();page.goto(url)
   expect(page.locator("#workshop-status")).to_contain_text("GitHub połączony:",timeout=15000)
   other=ctx.new_page();other.goto("about:blank")
   session=ctx.new_cdp_session(page)
   other_session=ctx.new_cdp_session(other)
   # Playwright's ordinary Chromium context automatically enables
   # Emulation.setFocusEmulationEnabled(true) for every main frame.
   # Remove that harness override on BOTH tabs. No simulated visibility.
   # Native tab switch/window minimization must really change document.hidden.
   session.send("Emulation.setFocusEmulationEnabled",{"enabled":False})
   other_session.send("Emulation.setFocusEmulationEnabled",{"enabled":False})
   window_id=session.send("Browser.getWindowForTarget")["windowId"]
   def hide():
    other.bring_to_front()
    try:
     visibility(page,True,timeout=4)
     print("Actual hidden after native tab switch",flush=True)
    except AssertionError:
     # Minimize the real browser window, not emulated JS visibility.
     session.send("Browser.setWindowBounds",{"windowId":window_id,"bounds":{"windowState":"minimized"}})
     state=session.send("Browser.getWindowBounds",{"windowId":window_id})["bounds"]["windowState"]
     assert state=="minimized",state
     visibility(page,True)
     print("Actual hidden after native window minimization",flush=True)
   def show():
    state=session.send("Browser.getWindowBounds",{"windowId":window_id})["bounds"]["windowState"]
    if state=="minimized":
     session.send("Browser.setWindowBounds",{"windowId":window_id,"bounds":{"windowState":"normal"}})
    page.bring_to_front()
    visibility(page,False)
   show()
   hide()
   before=reads();until=time.monotonic()+32
   while time.monotonic()<until:
    assert page.evaluate("() => document.hidden") is True
    assert reads()==before,(before,traces())
    time.sleep(.5)
   assert reads()==before,(before,traces())
   (d/"mode").write_text("offline")
   show()
   wait_reads(before+1)
   hide()
   time.sleep(2);(d/"mode").write_text("failed")
   show()
   wait_reads(before+2)
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zadanie nie zakończyło się sukcesem")
   page.screenshot(path=str(ROOT/"pollvisibility066-result.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  assert json.loads((d/"summary.json").read_text())=={"runs":0,"completed":1}
  assert all(x[0]=="GET" for x in traces())
  print("PASS 32s hidden: 0 new status reads; foreground resume +1 read (503), next resume +1 same run and one completion; 0 POST",traces())
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
