"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script='import gui,public_web\ngui.public_status=lambda:True\ncalls=[]\ndef read(u):\n assert u=="https://example.org/catalog",u\n calls.append(u);assert len(calls)==1,calls\n return public_web.extract(b\'<title>Catalog</title><main>\\n<table><tr><th>Tool</th><th>Price</th></tr><tr><td>Drill<span hidden>private</span></td><td>49 zl</td></tr><tr><td>Saw</td><td>85 zl</td></tr></table>\\n<table hidden><tr><td>Ignore hidden</td><td>999</td></tr><tr><td>x</td><td>y</td></tr></table>\\n<table><tr><td colspan="2">Merged</td></tr><tr><td>wrong</td><td>row</td></tr></table>\\n</main>\',u)\npublic_web.read_url=read;gui.main()\nassert len(calls)==1,calls\n'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,absent=None):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    if absent:assert absent not in last.inner_text(),last.inner_text()
    page.screenshot(path=str(ROOT/name))
    return last
   send("Otwórz https://example.org/catalog","Odczytałem publiczną stronę","tables055-read.png")
   page.goto(url)
   last=send("Pokaż tabele z tej strony","Zapisane tabele (bez ponownego pobierania)","tables055-found.png")
   body=last.inner_text()
   for value in ("Tool | Price","Drill | 49 zl","Saw | 85 zl","Część tabel","https://example.org/catalog"):assert value in body,body
   for value in ("private","Merged","Ignore hidden","999"):assert value not in body,body
   last=send("Pokaż tabele z tej strony","Zapisane tabele (bez ponownego pobierania)","tables055-repeat.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: real bounded rectangular table capture from synthetic public page, hidden/merged cells excluded, exact rows after reload/repeat and one read",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
