"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from diagnosis_compact_fixture069 import files as make_files,TASK
 sys.path.insert(0,str(ROOT/"tests"));from diagnosis_reference069 import rank_sources
 from agent import Workspace
 files=make_files()
 for name,content in files.items():(d/name).write_bytes(content.encode())
 original={name:(d/name).read_bytes() for name in files}
 expected=rank_sources(list(files),Workspace(d).read,TASK)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    prior=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(prior+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Gdzie szukać przyczyny: "+TASK,"1. core.py","diagnosiscompact069-large.png")
   for i,row in enumerate([r for r in expected["candidates"] if r["score"]>0][:5],1):
    expect(last).to_contain_text(f"{i}. {row['path']}")
    for e in row.get("dependencies",[])[:2]:expect(last).to_contain_text(f"Jawne wywołanie z {e['caller']}:{e['line']} (import/odwołanie w wierszu {e['import_line']}).")
   assert "Jawne wywołanie z shadow.py:" not in last.inner_text()
   assert "Jawne wywołanie z dup.py:" not in last.inner_text()
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI exact verified ranked candidates and dependency evidence, 93 files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
  for stream in (p.stdout,p.stderr):
   if stream is not None and not stream.closed:stream.close()
