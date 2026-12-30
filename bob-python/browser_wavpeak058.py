"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from wav_peak_fixture058 import FILES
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
   last=send("Normalizuj WAV voice.wav do output.wav na -3 dBFS","szczyt 10000 → 23197","wavpeak058-copy.png");assert "4 ramek, 16000 Hz, kanały 2" in last.inner_text() and "Normalizacja szczytowa, nie LUFS" in last.inner_text()
   import wav_peak058
   data=(d/'output.wav').read_bytes();assert data==wav_peak058.convert(FILES['voice.wav'],3)[0];(ROOT/'wavpeak058-output.wav').write_bytes(data)
   send("Normalizuj voice.wav do existing.wav na -3 dBFS","Nie nadpisałem istniejącego pliku","wavpeak058-held.png")
   send("Normalizuj silence.wav do held.wav na -3 dBFS","Nie potwierdziłem normalizacji","wavpeak058-bad.png")
   assert not (d/'held.wav').exists();assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: WAV stereo exact peak gain and frame preservation, silence/existing held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
