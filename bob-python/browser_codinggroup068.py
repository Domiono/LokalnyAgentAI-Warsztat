"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from coding_group_fixture068 import FILES,GOAL,READ,EXPECTED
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
   send(READ,"przed 2/12, po 12/12","codinggroup068-readonly.png")
   assert page.get_by_role("button",name="Zapisz grupę",exact=True).count()==0
   send(GOAL,"przed 2/12, po 12/12","codinggroup068-proposal.png")
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Każda pojedyncza zmiana")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"test_checkout.py").write_bytes(FILES["test_checkout.py"]+b"# changed\n")
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("dowody lub testy całej pary")
   for name in EXPECTED:assert (d/name).read_bytes()==FILES[name]
   page.screenshot(path=str(ROOT/"codinggroup068-stale.png"))
   (d/"test_checkout.py").write_bytes(FILES["test_checkout.py"])
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Po odczycie zapisanych plików wspólny wynik: 12/12")
   assert {name:(d/name).read_bytes() for name in files}=={**FILES,**EXPECTED}
   for name in EXPECTED:(ROOT/("codinggroup068-verified-"+name)).write_bytes((d/name).read_bytes())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural problem, independent combined caller test, stale held, exact approved group bytes and post-write 12/12")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
