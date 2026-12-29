"""Actual Chromium UI in offline, preview profile; no external model or GitHub writes."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import gui
gui.public_status=lambda:True
gui.main()
'''
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d,'LOCAL_AGENT_MODEL_MODE':'bielik_chat_preview'})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=30000)
   def send(q,i):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(i*2)
    expect(page.locator('#chat-send')).to_be_enabled()
    return page.locator('#chat-history .bubble').last
   ans=send("Zrób mi model 3D drewnianej ławki",1)
   expect(ans).to_contain_text("standardowych wymiarach")
   expect(ans).to_contain_text("Nadaj dostęp do GitHuba")
   page.screenshot(path=str(ROOT/'template-supported.png'))
   ans=send("Zrób model 3D ławki szerokiej na 2 m",2)
   expect(ans).to_contain_text("niestandardowy model wymaga dalszego dopracowania")
   page.screenshot(path=str(ROOT/'template-unsupported.png'))
   ans=send("co potrafisz?",3)
   expect(ans).to_contain_text("proste modele 3D")
   expect(ans).to_contain_text("profilu programistycznego")
   page.screenshot(path=str(ROOT/'template-capabilities.png'))
   assert not errors,errors
   print("PASS actual Chromium: deterministic model recipe in preview profile without model/GitHub, unsupported dimensions refused and accurate capability list",flush=True)
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
