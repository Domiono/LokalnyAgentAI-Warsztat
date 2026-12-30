"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'readme.md':b'[doc](good.txt)\n![image](missing.png)\n[external](https://example.com/secret-info)\n[anchor](#a)\n[bad](../out.txt)\n```md\n[x](ignored.md)\n```\n<!-- [comment](ignored.txt) -->\n`[inline](ignored.txt)`\n','good.txt':b'fixture'}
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
   last=send("Sprawdź odnośniki w pliku readme.md","lokalne dostępne 1, brak pliku 1, zewnętrzne 1, kotwice 1, niepotwierdzone 1","markdown056-core.png")
   assert "Brak pliku w wierszach: 2." in last.inner_text() and all(x not in last.inner_text() for x in ('secret-info','ignored','missing.png','good.txt'))
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: Markdown relative link audit, missing line only, skip code comments and remote/traversal, unchanged files")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
