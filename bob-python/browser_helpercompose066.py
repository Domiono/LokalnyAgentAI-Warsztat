"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from helper_composition_fixture066 import FILES,TASK,EXPECTED,SAVE,SAVE_HELPER,SAVE_OTHER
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
   send(SAVE,"Zaliczone 0/4","helpercompose066-caller-memory.png")
   send(SAVE_HELPER,"Zaliczone 0/3","helpercompose066-helper-memory.png")
   send(SAVE_OTHER,"Zaliczone 3/3","helpercompose066-other-memory.png")
   send(TASK,"Nie potwierdziłem jednej poprawki całego wywołania","helpercompose066-regression-held.png")
   assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
   assert original=={name:(d/name).read_bytes() for name in files}
   send("Usun testy wywolan w Audit.py","Usunąłem zapisane testy","helpercompose066-other-drop.png")
   def saved():
    import sqlite3,contextlib
    with contextlib.closing(sqlite3.connect(d/'memory.sqlite')) as db:return dict(db.execute("SELECT name,value FROM chat_options WHERE name IN ('composed_math_cases066','saved_math_cases059')"))
   memory=saved()
   last=send(TASK,"Wywołanie Invoice.py: przed 0/4, po propozycji 4/4","helpercompose066-proposal.png")
   assert "Próby samego pliku pomocniczego po zmianie 3/3" in last.inner_text()
   assert original=={name:(d/name).read_bytes() for name in files} and saved()==memory
   (d/"Invoice.py").write_bytes(FILES["Invoice.py"]+b"# changed\n")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Projekt, wywołania, pliki pomocnicze lub zapisane próby zmieniły się")
   assert (d/"billing/price.py").read_bytes()==FILES["billing/price.py"] and saved()==memory
   page.screenshot(path=str(ROOT/"helpercompose066-stale.png"))
   (d/"Invoice.py").write_bytes(FILES["Invoice.py"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano billing/price.py")
   assert (d/"billing/price.py").read_bytes()==EXPECTED and saved()==memory
   assert all((d/k).read_bytes()==v for k,v in FILES.items() if k!="billing/price.py")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual caller 0/4 to 4/4, helper 0/3 to 3/3; other caller regression and stale proof held, exact approved helper bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
