"""Actual desktop conversation with two distinct natural prose layouts."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from solid_boolean_fixture067 import Q,Q2,BAD,BAD2,BAD3,verify
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,result,label):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   for i,q in enumerate((Q,Q2),1):
    last=send(q,"Utworzyłem jedną pełną bryłę",f"solidboolean067-model{i}.png")
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/f"solidboolean067-model{i}.zip";downloaded.value.save_as(target);verify(target.read_bytes(),i)
   for i,q in enumerate((BAD,BAD2,BAD3),1):
    last=send(q,"Nie utworzyłem pełnej bryły",f"solidboolean067-held{i}.png")
    expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual 3-axis boolean union, blind pockets and through tunnels, volume/manifold proof, invalid geometry held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
