"""Actual Windows browser GLB result: no internal large base64 copies, exact artifact downloads."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from glb_alias_validation_fixture069 import Q,make,verify_bundle
SERVER=r'''
import os,base64
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel())
orig_e=base64.b64encode;orig_d=base64.b64decode
def observed(op,fn,x,*a,**kw):
 if len(x)>1024*1024:
  with (root/"base64-observed.txt").open("a") as out:out.write(op+" "+str(len(x))+"\n")
 return fn(x,*a,**kw)
base64.b64encode=lambda x,*a,**kw:observed("encode",orig_e,x,*a,**kw)
base64.b64decode=lambda x,*a,**kw:observed("decode",orig_d,x,*a,**kw)
serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 raw=make()["prop.glb"];(d/"prop.glb").write_bytes(raw)
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   page.locator("#chat-input").fill(Q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text("wyłącznie geometrię");expect(last.locator("img").first).to_be_visible()
   def download(last,label):
    with page.expect_download() as downloaded:last.get_by_text("Zapisz pliki (ZIP)",exact=True).click()
    dest=d/(label+".zip");downloaded.value.save_as(str(dest));return dest.read_bytes()
   first=download(last,"first");verify_bundle(first,raw);page.screenshot(path=str(ROOT/"binaryresult069-first.png"))
   # Bob deliberately removes the fragment token from the visible URL. A
   # plain reload must not have session access. Reopen using the original
   # authorized startup URL in a fresh document, without exposing the token.
   page.reload();expect(page.locator("#session-help")).to_be_visible();expect(page.locator("#chat-history .bubble")).to_have_count(0)
   page.close()
   page=browser.new_page(viewport={"width":800,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url)
   last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text("wyłącznie geometrię")
   assert download(last,"reopen")==first;page.screenshot(path=str(ROOT/"binaryresult069-reopened.png"))
   assert not (d/"base64-observed.txt").exists()
   assert (d/"prop.glb").read_bytes()==raw
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual browser scene result no >1 MiB base64 conversions; plain reload denied, identical ZIP after authorized reopen; original unchanged")
 finally:
  if p.poll() is None:
   p.terminate()
   try:p.communicate(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
  assert p.poll() is not None
  if p.stdout is not None and not p.stdout.closed:p.stdout.close()
  if p.stderr is not None and not p.stderr.closed:p.stderr.close()
