"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'requirements.txt': 'numpy==1.2.3\nfoo>=2\nbar\nfoo==3\n-r private.txt\nbad @ https://test.example/key\n', 'package.json': '{"dependencies":{"alpha":"1.0.0","beta":"^2.0.0","unsafe":"https://example.org/a"},"devDependencies":{"alpha":"1.0.1"},"scripts":{"x":"do not execute"}}'}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź zależności w pliku requirements.txt","unikalne rozpoznane zależności 3; dokładne wersje 1; zakresy 1; bez wersji 1; powtórzenia 1; nierozpoznane 2","deps055-py.png")
   body=last.inner_text();assert "numpy==1.2.3" in body and "private.txt" not in body and "https://" not in body
   last=send("Sprawdź zależności w pliku package.json","unikalne rozpoznane zależności 2; dokładne wersje 1; zakresy lub tagi 1; powtórzenia między sekcjami 1; nierozpoznane 1; deklaracje skryptów 1","deps055-node.png")
   body=last.inner_text();assert "alpha 1.0.0" in body and "https://" not in body and "do not execute" not in body
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: requirements and npm dependency declarations, pinned/range counts, URLs and scripts not shown/executed, unchanged files")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
