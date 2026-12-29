"""Actual chat browser with a synthetic inconsistent saved research anchor."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,sys
from agent import Workspace,Memory
from github_control import RepoSession,Journal
gui.public_status=lambda:True
s=gui.State(Workspace(sys.argv[1]),Memory(sys.argv[2]),gui.PhotoOnlyModel())
class Fake:
 def __init__(self):self.calls=[]
 def request(self,m,p,d=None):
  assert m=="GET" and d is None;self.calls.append(p)
  if p=="/repos/Example/Project":return 200,{"full_name":"Example/Project","default_branch":"main","private":True}
  if p.endswith("/actions/workflows?per_page=30"):return 200,{"workflows":[{"state":"active"},{"state":"disabled_manually"}]}
  raise AssertionError(p)
fake=Fake();s.repo=RepoSession("Example","Project",fake,Journal(s.m.db))
gui.serve(s,True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,td,str(d/'memory.sqlite')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator("#chat-input").fill("Sprawdź połączenie z GitHubem");page.locator("#chat-send").click();row=page.locator("#chat-history .bubble").last
   expect(row).to_contain_text("Odczyt wybranego repozytorium potwierdzony: Example/Project")
   expect(row).to_contain_text("wynikach: 1");expect(row).to_contain_text("Nie sprawdzałem uprawnień zapisu")
   expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/"ghreadiness053.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: explicit selected-repo metadata and workflow read, no write test or dispatch, synthetic transport GET-only.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
