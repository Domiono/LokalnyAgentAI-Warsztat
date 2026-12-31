"""Actual Windows chat prepares shared texture GLB locally; no Blender or network."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from glb_alias_validation_fixture069 import Q,BAD,LIMIT,CORRUPT,make,verify_bundle
SERVER=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel())
serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 files=make()
 for name,data in files.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   def send(q,i,result,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(i*2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("glbalias069-"+label+".png")));return last
   last=send(Q,1,"wyłącznie geometrię","bundle")
   expect(last.locator("img").first).to_be_visible()
   with page.expect_download() as downloaded:last.get_by_text("Zapisz pliki (ZIP)",exact=True).click()
   dest=d/"bundle.zip";downloaded.value.save_as(str(dest));verify_bundle(dest.read_bytes(),files["prop.glb"])
   for i,q in enumerate((BAD,LIMIT,CORRUPT),2):
    held=send(q,i,"Nie przygotowałem renderu sceny","held-"+str(i));expect(held.locator("img")).to_have_count(0)
   assert all((d/k).read_bytes()==v for k,v in files.items())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI portable shared texture GLB original archive, invalid MIME/texel/corrupt held")
 finally:
  if p.poll() is None:
   p.terminate()
   try:p.communicate(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
  assert p.poll() is not None
  if p.stdout is not None and not p.stdout.closed:p.stdout.close()
  if p.stderr is not None and not p.stderr.closed:p.stderr.close()
