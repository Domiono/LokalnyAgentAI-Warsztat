"""Actual Windows chat and downloaded report bytes, not direct HTTP."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from goal_report_fixture068 import FILES,PRE,PARTIAL,check_doc
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for n,b in FILES.items():(project/n).write_bytes(b)
 memory=d/'memory.sqlite'
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 def anchor():
  with sqlite3.connect(memory) as db:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    return last
   for i,(q,e) in enumerate(PRE):
    last=send(q,e)
    if i==1:expect(last.get_by_text("Zapisz raport lokalny (HTML)")).to_have_count(0)
   # The authorized local token is intentionally removed from the URL by GUI JS.
   # Load a fresh document using the exact session address, never bypass auth.
   page.goto('about:blank');page.goto(url);last=page.locator('#chat-history .bubble').last
   expect(last).to_contain_text(PRE[-1][1])
   def save(last,partial):
    link=last.get_by_text("Zapisz raport lokalny (HTML)");expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("goalreport068-partial.html" if partial else "goalreport068-full.html")
    downloaded.value.save_as(target);assert check_doc(target.read_bytes(),partial)==anchor()["goal_report068"]["html_sha"]
    page.screenshot(path=str(ROOT/("goalreport068-partial.png" if partial else "goalreport068-full.png")))
   save(last,False)
   for q,e in PARTIAL:last=send(q,e)
   save(last,True)
   assert {f.name:f.read_bytes() for f in project.iterdir()}==FILES
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual downloaded HTML report, exact saved digest, full/partial, originals preserved.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
