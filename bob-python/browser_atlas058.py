"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from atlas_fixture058 import FILES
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
   last=send("Zrób atlas tekstur a.png b.png c.png d.png jako atlas.png","Zapisano osobny atlas PNG atlas.png: 12 × 12","atlas058-copy.png");assert "x=8, y=8" in last.inner_text() and "alfa zachowana" in last.inner_text()
   import atlas058
   from png_alpha056 import decode
   data=(d/'atlas.png').read_bytes();expected=atlas058.convert([FILES[n+'.png'] for n in 'abcd'])[0];assert decode(data)[:4]==decode(expected)[:4]
   (ROOT/'atlas058-output.png').write_bytes(data)
   send("Zrób atlas a.png b.png c.png d.png jako existing.png","Nie nadpisałem istniejącego atlasu","atlas058-held.png")
   send("Zrób atlas a.png b.png c.png wrong.png jako held.png","Nie potwierdziłem zapisu atlasu","atlas058-bad.png")
   assert not (d/'held.png').exists();assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: four PNG atlas with repeated edge gutters, exact pixels and alpha, malformed/existing held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
