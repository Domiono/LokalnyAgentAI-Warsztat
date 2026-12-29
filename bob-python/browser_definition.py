"""Actual Chromium UI; synthetic visible public-format pages, no network search."""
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
 return {"provider":"Synthetic public fixture","links":[{"url":"https://example.org/fotosynteza","snippet":"FAKE_SNIPPET"},{"url":"https://example.net/fotosynteza-cam"}]}
def reader(u):
 calls.append(u)
 assert len(calls)<=4,calls
 if 'example.org' in u:
  good=len(calls)<3
  title="Fotosynteza – Example" if good else "Fotosynteza CAM – Example"
  text="Fotosynteza – proces, w którym rośliny przekształcają energię światła na energię chemiczną." if good else "Fotosynteza CAM – szczególny wariant metabolizmu roślin, spotykany w suchym środowisku."
 else:
  title="Fotosynteza CAM – Example"
  text="Fotosynteza CAM – szczególny wariant metabolizmu roślin, spotykany w suchym środowisku."
 return public_web.extract(("<title>"+title+"</title><p>"+text+" Dodatkowe zdanie niepotrzebne w krótkiej odpowiedzi.</p><script>NEVER_RENDER_SCRIPT</script>").encode(),u)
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
   def send():
    page.locator('#chat-input').fill("Co to jest fotosynteza?");page.locator('#chat-send').click()
    expect(page.locator('#chat-send')).to_be_enabled()
    return page.locator('#chat-history .bubble').last
   send()
   expect(page.locator('#chat-history .bubble')).to_have_count(2)
   ans=page.locator('#chat-history .bubble').last
   expect(ans).to_contain_text('Krótka definicja z odczytanej strony [S1]')
   expect(ans).not_to_contain_text('Dodatkowe zdanie niepotrzebne')
   expect(ans).not_to_contain_text('FAKE_SNIPPET')
   assert ans.locator('button').count()==2
   page.screenshot(path=str(ROOT/'definition-positive.png'))
   send();expect(page.locator('#chat-history .bubble')).to_have_count(4)
   ans=page.locator('#chat-history .bubble').last
   expect(ans).to_contain_text('Znalezione fragmenty, nie pełne potwierdzenie')
   expect(ans).not_to_contain_text('Krótka definicja')
   page.screenshot(path=str(ROOT/'definition-negative.png'))
   assert not errors,errors
   print("PASS actual Chromium: exact title/body definition shown, irrelevant related-topic rejected, no invented snippet, two source buttons",flush=True)
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
