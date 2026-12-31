"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from zip_compare_fixture069 import cases
 sys.path.insert(0,str(ROOT/"tests"));from zip_compare_reference069 import report,index
 fixtures=cases();files={n:fixtures[n] for n in ("old.zip","new.zip","traversal.zip","duplicate.zip")}
 expected=report(*[index(lambda off,n,raw=files[name]:raw[off:off+n],len(files[name])) for name in ("old.zip","new.zip")])
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    prior=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(prior+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Porównaj archiwa old.zip i new.zip",expected.split("\n")[0],"zipcompare069-good.png")
   for line in expected.split("\n"):expect(last).to_contain_text(line)
   send("Porownaj archiwa old.zip i traversal.zip","Nie potwierdziłem porównania archiwów","zipcompare069-traversal.png")
   send("Porownaj archiwa old.zip i duplicate.zip","Nie potwierdziłem porównania archiwów","zipcompare069-duplicate.png")
   assert not (d/"assets").exists() and not (d/"new").exists()
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI large central metadata comparison exact old counts and first8 samples, hostile paths/duplicates held, no extraction and source unchanged")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
  for stream in (p.stdout,p.stderr):
   if stream is not None and not stream.closed:stream.close()
