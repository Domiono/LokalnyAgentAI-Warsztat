"""Actual desktop UI, repeat exact saved sphere and download both original previews."""
import os,sys,subprocess,tempfile,shutil,sqlite3,contextlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel());s.materials.root=root/"mat"
serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920},accept_downloads=True);page.goto(url);expect.set_options(timeout=120000)
   def send(q,i,text):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-history .bubble").last).to_contain_text(text);expect(page.locator("#chat-send")).to_be_enabled()
   send("Zrob material PBR drewna 1024",1,"1024×1024")
   q="Pokaz ostatni material PBR na kuli z lewej"
   send(q,2,"Światło z lewej")
   first=page.locator("#chat-history .bubble").last
   with page.expect_download() as downloaded:first.get_by_text("Zapisz obraz (PNG)").click()
   dest=d/"first.png";downloaded.value.save_as(str(dest))
   send(q,3,"Odtworzyłem podgląd")
   again=page.locator("#chat-history .bubble").last
   with page.expect_download() as downloaded:again.get_by_text("Zapisz obraz (PNG)").click()
   dest=d/"again.png";downloaded.value.save_as(str(dest))
   assert (d/"first.png").read_bytes()==(d/"again.png").read_bytes()
   page.screenshot(path=str(ROOT/"spherecache068-repeat.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
   assert db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0]==2
   assert db.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0]==1
   assert db.execute("SELECT png FROM chat_media WHERE archive IS NULL").fetchone()[0]==(d/"first.png").read_bytes()
  print("PASS actual desktop browser repeated exact PBR sphere download, one saved sphere BLOB and history alias.")
 finally:
  if p.poll() is None:
   p.terminate()
   try:p.communicate(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
  assert p.poll() is not None
  if p.stdout is not None and not p.stdout.closed:p.stdout.close()
  if p.stderr is not None and not p.stderr.closed:p.stderr.close()
