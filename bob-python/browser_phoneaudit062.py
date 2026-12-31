"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from glb_phone_audit_fixture062 import FILES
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
   last=send("Przeanalizuj model model.glb pod kątem wydajności na telefonie","Nie podano docelowego budżetu","phoneaudit062-default.png")
   for x in ("2 trójkątów w instancjach","RGBA8 4194304 B, z mipmapami 5592404 B","nie test telefonu"):assert x in last.inner_text(),last.inner_text()
   last=send("Sprawdź model model.glb na telefon z budżetem 1 MiB i 1 trójkątów","tekstury 1 MiB z mipmapami — przekroczony; trójkąty w instancjach 1 — przekroczony","phoneaudit062-budget.png")
   for x in ("Zmniejsz rozdzielczość","Przygotuj LOD"):assert x in last.inner_text(),last.inner_text()
   last=send("Sprawdź model uv.glb na telefon","Najpierw popraw błędne indeksy","phoneaudit062-partial.png")
   for x in ("Geometria sceny: niepotwierdzona","Popraw nieliczbowe współrzędne UV0","Niepełny zakres"):assert x in last.inner_text(),last.inner_text()
   send("Sprawdź model broken.glb na telefon","Nie potwierdziłem modelu GLB","phoneaudit062-held.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: aggregate phone model audit, actual 2 triangles and 5592404 mip bytes, two budget overruns, partial bad geometry and UV, malformed held, source unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
