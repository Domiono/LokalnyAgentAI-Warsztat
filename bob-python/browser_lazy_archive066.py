"""Actual Windows browser; four real synthetic 7MiB ZIPs lazy until download."""
import os,sys,subprocess,tempfile,shutil,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
from lazy_archive_fixture066 import png,archive
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel(),False)
for i in range(4):s.chat.add("assistant","QA synthetic archive "+str(i),png(),archive=archive(i))
serve(s,no_browser=True);s.m.db.close()
'''
from lazy_archive_fixture066 import archive
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920});responses=[];archives=[]
   def onresponse(r):
    if r.url.endswith("/api/chat_media"):responses.append(r)
    if r.url.endswith("/api/chat_archive"):archives.append(r)
   page.on("response",onresponse);page.goto(url);expect.set_options(timeout=60000)
   links=page.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(links).to_have_count(4)
   assert len(responses)==4 and not archives
   payloads=[r.body() for r in responses]
   assert all(json.loads(x)["has_archive"] and "archive" not in json.loads(x) for x in payloads)
   assert sum(map(len,payloads))<8192
   assert all(link.get_attribute("href")=="#" for link in links.all())
   page.screenshot(path=str(ROOT/"lazymedia066-before.png"))
   with page.expect_download() as downloaded:links.last.click()
   path=downloaded.value.path();actual=path.read_bytes();expected=archive(3)
   assert actual==expected and len(archives)==1
   assert archives[0].headers["content-type"]=="application/zip"
   assert int(archives[0].headers["content-length"])==len(expected)
   print("Actual auto-preview transfer bytes",sum(map(len,payloads)),"; explicit binary ZIP bytes",len(actual),"SHA256",hashlib.sha256(actual).hexdigest())
   page.screenshot(path=str(ROOT/"lazymedia066-downloaded.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows browser: four previews avoided all auto-loaded archives, exact selected archive downloaded only after click")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
