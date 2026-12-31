"""Actual browser chat with deterministic synthetic local transport (not LLM inference)."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from intent_benchmark_fixture066 import fixture,KEY,PORT,RUN,SHOW,AUDIT,HOLD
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
   send(AUDIT,"lokalny odczyt projektu","intentbenchmark066-audit.png")
   send(HOLD,"Nie potwierdziłem jednego typu","intentbenchmark066-hold.png")
   send(SHOW,"Nie mam ukończonego","intentbenchmark066-empty.png")
   send(RUN,"sam model 3/18; po sprawdzeniu regułami 18/18","intentbenchmark066-first.png")
   send(RUN,"sam model 18/18","intentbenchmark066-second.png")
   send(RUN,"Nie zapisałem niepełnego wyniku","intentbenchmark066-incomplete.png")
   page.goto("about:blank");page.goto(url)
   result=send(SHOW,"sam model 18/18","intentbenchmark066-compare.png").inner_text()
   assert "sam model 3/18" in result and len(seen)==38 and not errors
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: synthetic local model protocol, 18 Polish task choices and host audited result, previous score persisted; incomplete result held; no real inference claimed.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
