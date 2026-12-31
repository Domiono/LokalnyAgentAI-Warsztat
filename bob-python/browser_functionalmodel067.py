"""Actual browser chat with deterministic synthetic local transport (not LLM inference)."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from functional_model_fixture067 import fixture,KEY,PORT,RUN,SHOW
with tempfile.TemporaryDirectory() as td,fixture() as (seen,errors):
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"LOCAL_AGENT_API_KEY":KEY}
 env.pop("LOCAL_AGENT_MODEL_MODE",None)
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",
  '--project',td,'--port',str(PORT),'--memory',str(d/'memory.sqlite'),'--no-browser'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  assert "http://127.0.0.1:" in url
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SHOW,"Nie ma ukończonego","functionalmodel067-empty.png")
   out=send(RUN,"poprawne 5/12, błędne 4, format 3","functionalmodel067-first.png").inner_text()
   assert "6/20 sprawdzeń" in out
   send(RUN,"poprawne 12/12","functionalmodel067-second.png")
   send(RUN,"Nie zapisałem niepełnego wyniku","functionalmodel067-interrupted.png")
   page.goto("about:blank");page.goto(url)
   result=send(SHOW,"poprawne 12/12","functionalmodel067-compare.png").inner_text()
   assert "poprawne 5/12" in result and len(seen)==26 and not errors
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI synthetic loopback protocol: functional grading for actual expressions/context/evidence, previous scores persist, incomplete run held (not real inference).")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
