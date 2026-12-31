"""Actual Windows GUI and real localhost transport; metadata race."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os,json,sqlite3
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
import github_control
from github_control import RepoSession,Transport
from artifact_snapshot_fixture067 import LocalArtifacts
root=Path(os.environ["BOB_QA_ROOT"]);fixture=LocalArtifacts()
github_control.API=fixture.url
s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel(),False)
s.repo=RepoSession("Example","Workshop",Transport("github_pat_synthetic"),s.journal)
with s.chat.db:s.chat.db.execute("INSERT INTO chat_runs(repo,run_id) VALUES(?,?)",(s.repo.key,"733"))
try:serve(s,no_browser=True)
finally:
 with sqlite3.connect(str(root/"memory.sqlite")) as db:
  row=db.execute("SELECT png FROM chat_media").fetchone()
  assert row and row[0]==fixture.a and row[0]!=fixture.b
  assert db.execute("SELECT COUNT(*) FROM chat_runs").fetchone()[0]==0
  assert db.execute("SELECT COUNT(*) FROM chat_completed WHERE run_id='733'").fetchone()[0]==1
 assert fixture.list_reads==1,fixture.calls
 (root/"trace.json").write_text(json.dumps(fixture.calls));fixture.close()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.goto(url)
   expect(page.locator("#workshop-status")).to_contain_text("GitHub połączony:")
   page.locator("#chat-input").fill("Sprawdz wynik");page.locator("#chat-send").click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zweryfikowałem obraz",timeout=60000)
   page.screenshot(path=str(ROOT/"artifact-snapshot067-result.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0,(stdout,stderr)
  trace=json.loads((d/"trace.json").read_text())
  assert all(m=="GET" for m,_ in trace)
  assert len([p for _,p in trace if p.endswith("artifacts?per_page=25")])==1
  assert len([p for _,p in trace if p.endswith("/52/zip")])==1 and not any(p.endswith("/53/zip") for _,p in trace)
  print("PASS actual Windows UI one metadata GET, original observed ID52 exact PNG and single saved completion, no alternate ID53 / POST",trace)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
