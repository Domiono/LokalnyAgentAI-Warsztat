"""Actual desktop exact Polish material follow-ups, no source workspace/repo/model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from part_edit_fixture067 import BASE,HEIGHT,MOVE,BAD,SECOND,SECOND_EDIT,STALE,BRIDGE,BRIDGE_BAD,verify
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
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f"partedit067-{label}.png"));return last
   def save(last,label):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/f"partedit067-{label}.zip";downloaded.value.save_as(target);return target.read_bytes()
   base=save(send(BASE,"Zbudowałem model z opisu","original"),"original")
   h=save(send(HEIGHT,"2 części zależnych","height"),"height");verify(base,h,"height")
   m=save(send(MOVE,"2 części zależnych","move"),"move");verify(h,m,"move")
   held=send(BAD,"Nie zmieniłem części modelu","held-move");expect(held.locator("img")).to_have_count(0)
   base2=save(send(SECOND,"Utworzyłem własny model 3D","second"),"second")
   e=save(send(SECOND_EDIT,"1 części zależnych","second-edit"),"second-edit");verify(base2,e,"second")
   send("Ile to 2+2?","4","unrelated")
   held=send(STALE,"Nie zmieniłem części modelu","held-stale");expect(held.locator("img")).to_have_count(0)
   send(BRIDGE,"pełne pokrycie obu prostokątnych podpór","bridge")
   held=send(BRIDGE_BAD,"Nie zmieniłem części modelu","held-bridge");expect(held.locator("img")).to_have_count(0)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows real named arbitrary assembly edit, dependents/contact/texture preserved, stale and bridge conflict held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
