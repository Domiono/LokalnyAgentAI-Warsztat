"""Actual Windows UI with controlled synthetic public network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,github_candidates062 as c,github_candidates_fixture062 as fix
gui.public_status=lambda:True
queries=[];reads=[]
def search(scope,q):
 queries.append((scope,q));return fix.search(scope,q)
def fetch(path):
 reads.append(path);return fix.fetch(path)
c.web_search.specialized=search;c.ov.fetch=fetch;gui.main()
assert queries==[("github",fix.Q)],queries
assert reads==["/repos/demo/alpha","/repos/demo/alpha/readme","/repos/demo/beta","/repos/demo/beta/readme"],reads
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send("Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie","Potwierdzone metadane: 2/2","githubcandidates062-results.png")
   for x in ("demo/alpha","demo/beta","MIT","zarchiwizowane","A public Godot pathfinding example","Nie potwierdziłem README","dalsi kandydaci bez oceny: 1"):assert x in last.inner_text(),last.inner_text()
   assert "demo/unread" not in last.inner_text()
   send("Znajdź gotowe rozwiązanie moje konto na GitHubie","Nie wysyłam prywatnego kontekstu","githubcandidates062-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: one public search, two metadata and README attempts, archive and missing README visible, third not fetched, private held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
