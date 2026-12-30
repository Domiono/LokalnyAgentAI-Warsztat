"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from wav_mono_fixture059 import FILES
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
   last=send("Zamień WAV stereo.wav na mono jako output.wav","stereo → mono, 5 ramek, 16000 Hz","wavmono059-copy.png");assert "Oszczędzono 10 B" in last.inner_text() and "przeciwfazowe" in last.inner_text()
   import wav_mono059
   data=(d/'output.wav').read_bytes();assert data==wav_mono059.convert(FILES['stereo.wav'])[0];(ROOT/'wavmono059-output.wav').write_bytes(data)
   send("Zamien stereo.wav na mono jako existing.wav","Nie nadpisałem istniejącego pliku","wavmono059-held.png")
   send("Zamien already.wav na mono jako held.wav","Nie potwierdziłem kopii mono","wavmono059-bad.png")
   assert not (d/'held.wav').exists();assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: WAV stereo to mono exact sample average and unchanged rate, already mono/existing held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
