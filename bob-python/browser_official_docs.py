"""Actual Chromium, live official indexes and source reads; no pasted URL."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script="import gui;gui.public_status=lambda:True;gui.main()"
q="Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury."
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=180000)
   page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
   expect(page.locator('#chat-history .bubble')).to_have_count(2)
   expect(page.locator('#chat-send')).to_be_enabled()
   answer=page.locator('#chat-history .bubble').last;t=answer.inner_text()
   page.screenshot(path=str(ROOT/'official-result.png'))
   print(t,flush=True)
   assert "Oficjalne indeksy dokumentacji: Blender, Godot" in t,t
   assert "Odczytane różne domeny: 2" in t,t
   buttons=answer.locator('button').all_text_contents()
   assert any("docs.blender.org" in x for x in buttons) and any("docs.godotengine.org" in x for x in buttons),buttons
   assert "wybrałbym GLB" in t,t
   assert not errors,errors
   print("PASS actual Chromium natural question -> official indices -> two live domains -> answer and source buttons",flush=True)
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
