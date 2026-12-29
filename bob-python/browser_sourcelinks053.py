"""Actual chat browser with a synthetic inconsistent saved research anchor."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,sys
from agent import Workspace,Memory
gui.public_status=lambda:True
s=gui.State(Workspace(sys.argv[1]),Memory(sys.argv[2]),gui.PhotoOnlyModel())
anchor={"kind":"research","sources":["https://example.org/a","https://example.net/b","https://example.com/c"],"read_sources":[{"kind":"web","url":"https://example.org/different","excerpts":["x"]},{"kind":"web","url":"https://example.net/b","excerpts":["valid"]},{"kind":"web","url":"https://example.com/c","excerpts":[]}]}
s.chat.result("Synthetic saved research fixture",anchor=anchor)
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
   row=page.locator("#chat-history .bubble").last;expect(row).to_contain_text("Synthetic saved research fixture")
   expect(row.get_by_role("button",name="Otwórz źródło 2 · example.net")).to_be_visible()
   expect(row.get_by_role("link",name="Zobacz stronę S2 (nowa karta)")).to_have_attribute("href","https://example.net/b")
   assert row.get_by_role("link").count()==1 and row.get_by_role("button").count()==1
   assert "Otwórz źródło 1" not in row.inner_text() and "Otwórz źródło 3" not in row.inner_text()
   page.screenshot(path=str(ROOT/"sourcelinks053.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: inconsistent S1 and empty S3 held, correct S2 label and URL retained")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
