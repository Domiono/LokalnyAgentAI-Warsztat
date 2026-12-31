"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui,web_search,public_web,source_memory_fixture067 as f;gui.public_status=lambda:True;web_search.search=f.search;public_web.read_url=f.read;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from source_memory_fixture067 import Q,EXPECTED,URLS

 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,EXPECTED,"sourcememory067-research.png")
   send("Zapamietaj zrodlo S1 jako Omega na 1 dni","Zapamiętałem publiczne źródło","sourcememory067-save.png")
   page.goto("about:blank");page.goto(url)
   result=send("Pokaz zapamietane zrodlo Omega","To zapis historyczny","sourcememory067-recall.png").inner_text()
   assert URLS[0] in result and "UNVERIFIED_SNIPPET" not in result
   send("Odswiez zapamietane zrodlo Omega","Ponownie odnalazłem 1/1","sourcememory067-refresh.png")
   send("Odswiez zapamietane zrodlo Omega","odnaleziono 0/1","sourcememory067-changed.png")
   send("Odswiez zapamietane zrodlo Omega","Nie potwierdziłem ponownego odczytu","sourcememory067-unavailable.png")
   send("Usun zapamietane zrodlo Omega","Usunąłem zapamiętane źródło","sourcememory067-drop.png")
   send("Pokaz zapamietane zrodlo Omega","Nie mam zapamiętanego publicznego źródła","sourcememory067-missing.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: saved real public evidence bookmark, historical recall, exact refresh, changed/unavailable hold, removal")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
