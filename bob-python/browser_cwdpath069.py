"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from cwd_path_fixture069 import FILES,GOAL as TASK,READ,EXPECTED,TARGET,ASSET
 import sqlite3,contextlib
 files=FILES
 for name,content in files.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(READ,"odczyt zależy od katalogu uruchomienia","cwdpath069-readonly.png")
   assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
   last=send(TASK,"Zatwierdź zapis","cwdpath069-proposal.png")
   expect(last).to_contain_text("odczyt zależy od katalogu uruchomienia")
   expect(last).to_contain_text("Potwierdziłem jedyny lokalny plik settings.json")
   expect(last).to_contain_text("Zatwierdź zapis")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"settings.json").write_bytes(FILES["settings.json"]+b"\n")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Kod, plik danych lub zakres projektu zmienił")
   assert (d/"loader.py").read_bytes()==FILES["loader.py"]
   page.screenshot(path=str(ROOT/"cwdpath069-stale.png"))
   (d/"settings.json").write_bytes(FILES["settings.json"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano loader.py")
   assert {name:(d/name).read_bytes() for name in files}=={**FILES,TARGET:EXPECTED}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural Python cwd-dependent read, exact local asset, changed test held, exact reviewed repair")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
