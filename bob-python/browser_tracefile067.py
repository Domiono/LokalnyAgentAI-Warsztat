"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from trace_file_fixture067 import FILES,TASK,EXPECTED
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
   send(TASK,"zgodny ostatni wiersz","tracefile067-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
    stored=" ".join(x[0] for x in db.execute("SELECT content FROM chat_messages"))
   assert "/private_example" not in stored and "raport nie jest zapisywany" in stored
   (d/"data/price.json").write_bytes(FILES["data/price.json"]+b"\n# zmiana\n")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Plik źródłowy, plik danych lub zakres projektu zmienił się")
   assert (d/"main.py").read_bytes()==FILES["main.py"] and (d/"data/price.json").read_bytes()==FILES["data/price.json"]+b"\n# zmiana\n"
   page.screenshot(path=str(ROOT/"tracefile067-stale.png"))
   (d/"data/price.json").write_bytes(FILES["data/price.json"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano main.py")
   assert (d/"main.py").read_bytes()==EXPECTED and (d/"data/price.json").read_bytes()==FILES["data/price.json"]
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: private FileNotFoundError paste; stale target data held; exact approved one read path; raw trace not retained")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
