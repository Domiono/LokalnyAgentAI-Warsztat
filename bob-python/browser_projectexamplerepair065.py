"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_example_repair_fixture065 import FILES,Q,EXPECTED,SAVE1,SAVE2,REPAIRED
 import sqlite3,contextlib
 from negative_lesson_fixture065 import FAIL_CSV,PASS_CSV,REJECT
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,"Brak zapisanych testów","projectexamplerepair065-empty.png")
   for q in (SAVE1,SAVE2):send(q,"Zapamiętałem testy dla","projectexamplerepair065-memory-"+str(q==SAVE2)+".png")
   def saved():
    with contextlib.closing(sqlite3.connect(d/'memory.sqlite')) as db:return db.execute("SELECT value FROM chat_options WHERE name='saved_math_cases059'").fetchone()[0]
   memory=saved()
   (d/"Tests.csv").write_bytes(FAIL_CSV)
   send("Dopasuj wzor w Cost.py do zapisanych testow","po zmianie 3/3","projectexamplerepair065-single.png")
   send(REJECT,"regresje 2","projectexamplerepair065-rejected.png")
   send(Q,"Nie powtarzam propozycji","projectexamplerepair065-negative-held.png")
   assert page.get_by_role("button",name="Zapisz grupę",exact=True).count()==0
   (d/"Tests.csv").unlink()
   send(Q,"nie mogę odczytać tego samego pliku dowodowego","projectexamplerepair065-negative-unavailable.png")
   (d/"Tests.csv").write_bytes(PASS_CSV)
   send(Q,EXPECTED,"projectexamplerepair065-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files} and saved()==memory
   (d/"Tests.csv").write_bytes(FAIL_CSV)
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Nie przygotowałem częściowej poprawki")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"Tests.csv").write_bytes(PASS_CSV)
   (d/"Cost.py").write_bytes(FILES["Cost.py"]+b"# changed\n")
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("body")).to_contain_text("Projekt, pliki lub zapisane testy zmieniły się")
   assert (d/"Average.py").read_bytes()==FILES["Average.py"]
   page.screenshot(path=str(ROOT/"projectexamplerepair065-stale.png"))
   (d/"Cost.py").write_bytes(FILES["Cost.py"])
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano zatwierdzoną grupę")
   assert {name:(d/name).read_bytes() for name in files}==REPAIRED and saved()==memory
   for name in REPAIRED:(ROOT/("projectexamplerepair065-verified-"+name)).write_bytes((d/name).read_bytes())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual autonomous search over saved tests, coordinated 2-file repair, stale held and approved exact bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
