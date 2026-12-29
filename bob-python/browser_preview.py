"""Actual Chromium, synthetic slow public reader, no external traffic."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import time,gui,web_search,public_web
gui.public_status=lambda:True
calls=[]
def search(q):
 assert q=="fotosynteza",q
 time.sleep(1.0)
 return {"provider":"Synthetic public fixture","links":[{"url":"https://example.org/a"},{"url":"https://example.net/b"},{"url":"https://example.net/c"}]}
def reader(u):
 calls.append(u)
 assert len(calls)<=3,calls
 time.sleep(2.7)
 if u.endswith('/c'):raise public_web.RateLimit("synthetic 429")
 if 'example.org' in u:return public_web.extract(b"<title>First real-read fixture</title><script>NEVER_RENDER_SCRIPT</script><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)
 return public_web.extract(b"<title>Second real-read fixture</title><p>Fotosynteza wykorzystuje swiatlo sloneczne w procesie biologicznym.</p>",u)
web_search.search=search;public_web.read_url=reader;gui.main()
'''
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=30000)
   page.locator('#chat-input').fill("Co to jest fotosynteza?");page.locator('#chat-send').click()
   expect(page.locator('#work-preview')).to_be_visible()
   assert not page.locator('#work-preview').evaluate("(el)=>el.open")
   page.locator('#work-preview summary').click()
   expect(page.locator('#work-preview-title')).to_have_text("First real-read fixture")
   expect(page.locator('#work-preview-body')).to_contain_text("przeksztalca")
   page.screenshot(path=str(ROOT/'preview-first.png'))
   page.locator('#work-preview-pause').click()
   expect(page.locator('#chat-send')).to_be_enabled()
   expect(page.locator('#work-preview-title')).to_have_text("First real-read fixture")
   page.locator('#work-preview-pause').click()
   expect(page.locator('#work-preview-title')).to_have_text("Second real-read fixture")
   page.screenshot(path=str(ROOT/'preview-second.png'))
   expect(page.locator('#chat-history .bubble')).to_have_count(2)
   expect(page.locator('#chat-send')).to_be_enabled()
   assert 'NEVER_RENDER_SCRIPT' not in page.locator('#work-preview').inner_text()
   ans=page.locator('#chat-history .bubble').last
   assert ans.locator('button').count()==2
   expect(page.locator('#work-preview-status')).to_have_text("Limit odczytów: example.net")
   page.locator('#work-preview-prev').click()
   expect(page.locator('#work-preview-title')).to_have_text("First real-read fixture")
   expect(page.locator('#work-preview-count')).to_have_text("Odczyt 1 z 2 · podgląd wstrzymany")
   expect(page.locator('#work-preview-prev')).to_be_disabled()
   page.screenshot(path=str(ROOT/'preview-history.png'))
   page.locator('#work-preview-next').click()
   expect(page.locator('#work-preview-title')).to_have_text("Second real-read fixture")
   expect(page.locator('#work-preview-count')).to_have_text("Odczyt 2 z 2 · podgląd wstrzymany")
   page.locator('#work-preview-pause').click()
   expect(page.locator('#work-preview-count')).to_have_text("Odczyt 2 z 2")
   page.screenshot(path=str(ROOT/'preview-finish.png'))
   page.locator('#chat-input').fill("Jak masz na imię?");page.locator('#chat-send').click()
   expect(page.locator('#chat-history .bubble')).to_have_count(4)
   expect(page.locator('#work-preview')).to_be_hidden()
   assert not errors,errors
   print("PASS actual Chromium: opted-in preview from same two slow synthetic reads, pause/resume, rate-limit status, no script, no extra read, ordinary identity no preview",flush=True)
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
