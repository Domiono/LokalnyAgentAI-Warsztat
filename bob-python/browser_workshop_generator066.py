"""Actual browser and real loopback transport fixture with 382 workflows."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import os,json
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
import github_control
from github_control import RepoSession,Transport
from workshop_fixture066 import LocalWorkshop
root=Path(os.environ["BOB_QA_ROOT"]);mode=root/"mode";mode.write_text("disabled")
fixture=LocalWorkshop(mode_reader=lambda:mode.read_text())
github_control.API=fixture.url
s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel(),False)
s.repo=RepoSession("Example","Workshop",Transport("github_pat_synthetic"),s.journal)
try:serve(s,no_browser=True)
finally:
 (root/"trace.json").write_text(json.dumps(fixture.calls));fixture.close();s.m.db.close()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.goto(url);expect.set_options(timeout=60000)
   def send(q,i):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-send")).to_be_enabled()
    return page.locator("#chat-history .bubble").last
   ans=send("Sprawdz generator 3D",1);expect(ans).to_contain_text("Workflow nie jest aktywny")
   ans=send("Zrob studyjny render krzesla w Blenderze",2);expect(ans).to_contain_text("Nie uruchomiłem generatora")
   expect(ans).to_contain_text("Przygotowałem receptę lokalnie")
   page.screenshot(path=str(ROOT/"workshop066-disabled.png"))
   (d/"mode").write_text("active")
   ans=send("Sprawdz generator 3D",3);expect(ans).to_contain_text("jest aktywny")
   ans=send("Zrob studyjny render krzesla w Blenderze",4);expect(ans).to_contain_text("Kliknij zatwierdzenie")
   page.screenshot(path=str(ROOT/"workshop066-active.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  trace=json.loads((d/"trace.json").read_text())
  assert all(m=="GET" for m,_ in trace) and not any("per_page=30" in path for _,path in trace)
  assert len([p for _,p in trace if p.endswith("/actions/workflows/creative.yml")])==4
  print("PASS actual browser: disabled remote gives local recipe, exact named lookup finds active generator despite 382 workflows, next task plans only, no write/dispatch")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
