"""Actual Chromium UI; synthetic search and page fixtures, no network/credentials."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import time,gui,web_search,public_web
gui.public_status=lambda:True
def search(q):
 assert q=="Blender Godot 4.8 GLB glTF texture",q
 time.sleep(1.0)
 return {"provider":"Synthetic public search fixture","links":[{"url":"https://docs.example.org/a"},{"url":"https://docs.example.org/b"},{"url":"https://example.net/c"}]}
def reader(u):
 time.sleep(1.6)
 if u.endswith("/b"):raise ValueError("fixture unavailable")
 return public_web.extract(b"<title>GLB</title><p>GLB and glTF package textures and models for transport.</p>",u)
web_search.search=search;public_web.read_url=reader;gui.main()
'''
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=20000)
   page.locator('#chat-input').fill("Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury.")
   page.locator('#chat-send').click()
   expect(page.locator('#chat-progress')).to_have_text("Szukam publicznych informacji…")
   expect(page.locator('#chat-progress')).to_have_text("Otwieram: docs.example.org")
   page.screenshot(path=str(ROOT/'working-first.png'))
   expect(page.locator('#chat-progress')).to_have_text("Otwieram: example.net")
   page.screenshot(path=str(ROOT/'working-second.png'))
   expect(page.locator('#chat-history .bubble')).to_have_count(2)
   expect(page.locator('#chat-send')).to_be_enabled()
   ans=page.locator('#chat-history .bubble').last
   assert "Odczytane różne domeny: 2" in ans.inner_text(),ans.inner_text()
   assert ans.locator('button').count()==2
   page.screenshot(path=str(ROOT/'result.png'))
   # Normal conversation does not initiate a network request.
   page.locator('#chat-input').fill("Jak masz na imię?")
   page.locator('#chat-send').click()
   expect(page.locator('#chat-history .bubble')).to_have_count(4)
   assert 'Bob' in page.locator('#chat-history .bubble').last.inner_text()
   assert not errors,errors
   print("PASS actual Chromium: two distinct host statuses DURING request, result and 2 verified source buttons, conversational followup. Synthetic public search/pages.",flush=True)
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)

