"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from wav_fade_fixture059 import FILES,EXPECTED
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
   last=send("Dodaj wyciszenie początku i końca 1 ms w edge.wav jako output.wav","1 ms (8 ramek na brzeg), 20 ramek, 8000 Hz","wavfade059-copy.png");assert "Pierwsza i ostatnia próbka" in last.inner_text()
   data=(d/'output.wav').read_bytes();assert data==EXPECTED;(ROOT/'wavfade059-output.wav').write_bytes(data)
   send("Dodaj wyciszenie poczatku i konca 1 ms w edge.wav jako existing.wav","Nie nadpisałem istniejącego pliku","wavfade059-held.png")
   send("Dodaj wyciszenie poczatku i konca 1 ms w short.wav jako held.wav","Nie potwierdziłem kopii z wyciszeniem","wavfade059-bad.png")
   assert not (d/'held.wav').exists();assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: WAV linear edge fade exact stereo samples and unchanged length, overlapping/existing held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
