"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from wavtrim_fixture057 import FILES,EXPECTED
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
   send("Przytnij ciszę WAV input.wav do copy.wav","Usunięto 2 zerowych ramek z początku i 3 z końca; pozostało 3 ramek","wavtrim057-copy.png")
   assert (d/"copy.wav").read_bytes()==EXPECTED
   (ROOT/"wavtrim057-copy.wav").write_bytes((d/"copy.wav").read_bytes())
   send("Przytnij ciszę WAV input.wav do existing.wav","Nie nadpisałem istniejącego pliku","wavtrim057-hold.png")
   send("Przytnij ciszę WAV silence.wav do bad.wav","Nie potwierdziłem zapisu kopii WAV","wavtrim057-silence.png")
   assert not (d/"bad.wav").exists()
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: WAV digital zero edge frames trimmed into explicit separate file, exact stereo PCM, existing file and all-zero input held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
