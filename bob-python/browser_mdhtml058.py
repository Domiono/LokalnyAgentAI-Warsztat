"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from markdown_html_fixture058 import FILES
 files={n:t.encode() for n,t in FILES.items()}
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
   send("Zamień Markdown notes.md na output.html","Zapisano osobny dokument HTML output.html","mdhtml058-copy.png")
   data=(d/'output.html').read_text(encoding='utf-8');assert '<h1>Zorza QA</h1>' in data and '&lt;script&gt;' in data and '<script>' not in data and "default-src 'none'" in data
   view=browser.new_page();requests=[];view.on('request',lambda r:requests.append(r.url));view.goto((d/'output.html').as_uri());expect(view.locator('h1')).to_have_text('Zorza QA');expect(view.locator('li')).to_have_count(2);expect(view.locator('script')).to_have_count(0);assert '<script>alert(1)</script>' in view.locator('p').inner_text();assert not any(x.startswith(('http://','https://')) for x in requests);view.screenshot(path=str(ROOT/'mdhtml058-render.png'));view.close()
   send("Zamień notes.md na existing.html","Nie nadpisałem istniejącego pliku","mdhtml058-held.png")
   send("Zamień bad.md na held.html","Nie potwierdziłem zapisu HTML","mdhtml058-bad.png")
   assert not (d/'held.html').exists();assert original=={name:(d/name).read_bytes() for name in files};(ROOT/'mdhtml058-output.html').write_bytes((d/'output.html').read_bytes())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: Markdown separate printable HTML, actual Chromium render, escaped script, no web request, malformed/existing held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
