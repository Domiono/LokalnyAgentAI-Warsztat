"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from asset_group_repair_fixture063 import FILES,EXPECTED,Q,RESULT
 for name,content in FILES.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 duplicate=d/"duplicate/icon.png";duplicate.parent.mkdir();duplicate.write_bytes(FILES["textures/icon.png"])
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,"Nie przygotowałem grupy","assetgroup063-ambiguous.png")
   for k,v in FILES.items():assert (d/k).read_bytes()==v
   duplicate.unlink()
   send(Q,RESULT,"assetgroup063-proposal.png")
   for k,v in FILES.items():assert (d/k).read_bytes()==v
   duplicate.write_bytes(FILES["textures/icon.png"])
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("body")).to_contain_text("Ścieżki zasobu zmieniły się")
   for k,v in FILES.items():assert (d/k).read_bytes()==v
   page.screenshot(path=str(ROOT/"assetgroup063-stale.png"))
   duplicate.unlink()
   page.get_by_role("button",name="Zapisz grupę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano zatwierdzoną grupę")
   for k,v in FILES.items():assert (d/k).read_bytes()==EXPECTED.get(k,v)
   for k,v in EXPECTED.items():(ROOT/("assetgroup063-verified-"+k)).write_bytes(v)
   page.screenshot(path=str(ROOT/"assetgroup063-saved.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: actual coordinated two-script three-reference repair; ambiguity and stale held; exact approval and CRLF preservation")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
