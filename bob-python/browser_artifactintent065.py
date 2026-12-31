"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from artifact_intent_fixture065 import FILES,QUESTIONS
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
   for i,(query,answer) in enumerate(QUESTIONS):send(query,answer,"artifactintent065-question"+str(i)+".png")
   send("Jaki rozmiar ma bounds.glb?","Wybierz 1","artifactintent065-clarification.png")
   send("1","GLB: potwierdzone wymiary prymitywów 1","artifactintent065-bounds.png")
   send("Jaki rozmiar ma bounds.glb?","Wybierz 1","artifactintent065-clarification2.png")
   send("2","GLB 2.0:","artifactintent065-meta.png")
   send("Jakie wymiary ma ../obraz.png?","Nie potwierdziłem lokalnego pomiaru","artifactintent065-held.png")
   assert {n:(d/n).read_bytes() for n in files}==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural questions select actual local JSON/CSV/PNG/WAV/ZIP/SHA measurements, ambiguous GLB size clarification routes both measurements, traversal held and bytes unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
