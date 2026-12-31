"""Actual Windows chat search large synthetic project, exact locations/secret hold."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from project_search_fixture069 import fixture
SERVER=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel());serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 files=fixture()
 for name,data in files.items():
  p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   def send(q,i,result,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(i*2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("projectsearch069-"+label+".png")));return last
   send("Znajdz w projekcie never_present",1,"Nie znalazłem pasujących fragmentów w sprawdzonych 64 plikach.","negative")
   last=send("Znajdz w projekcie bob_needle",2,"Znalezione fragmenty","positive")
   for text in ("src/hit.txt:2","BOB_NEEDLE found","src/unicode.txt:2","pasująca nazwa pliku","ukryto wiersz"):expect(last).to_contain_text(text)
   assert "token=BOB_NEEDLE" not in last.inner_text()
   last=send("Znajdz komunikat bledu bob_needle w projekcie",3,"Znalezione miejsca komunikatu w kodzie: 2","location")
   expect(last).to_contain_text("1. src/hit.txt:2");expect(last).to_contain_text("2. src/unicode.txt:2")
   last=send("Pokaz miejsce 1",4,"Wybrane miejsce 1, wiersz komunikatu 2","open");expect(last).to_contain_text("2: BOB_NEEDLE found")
   assert all((d/k).read_bytes()==v for k,v in files.items())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual project search negative/positive exact counts, original revision location, secret redaction, source bytes unchanged")
 finally:
  if p.poll() is None:
   p.terminate()
   try:p.communicate(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
  assert p.poll() is not None
  if p.stdout is not None and not p.stdout.closed:p.stdout.close()
  if p.stderr is not None and not p.stderr.closed:p.stderr.close()
