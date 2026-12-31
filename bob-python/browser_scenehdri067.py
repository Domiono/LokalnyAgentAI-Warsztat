"""Actual Windows UI: prepare bundle, import same bundle, actual trusted Blender image."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from scene_hdri_fixture067 import Q,Q2,LOAD,BAD,INVALID,FILES,verify_bundle,verify_image,tamper
engine=os.environ["BOB_QA_BLENDER"]
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,data in FILES.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/("scenehdri067-"+label+".png")));return last
   def save(last,label):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    path=ROOT/("scenehdri067-"+label+".zip");downloaded.value.save_as(path);return path.read_bytes()
   raw=save(send(Q,"wyłącznie geometrię","bundle"),"bundle")
   r,preview=verify_bundle(raw)
   (d/"render.zip").write_bytes(raw);(d/"tampered.zip").write_bytes(tamper(raw))
   held=send(BAD,"Nie przygotowałem oświetlenia HDRI","held-model");expect(held.locator("img")).to_have_count(0)
   held=send(INVALID,"Nie wczytałem","held-bundle");expect(held.locator("img")).to_have_count(0)
   last=send(LOAD,"wyłącznie geometrię","import");second=save(last,"import");assert verify_bundle(second)[0]==r
   # Only now supply explicitly chosen trusted engine and approve.
   last.get_by_label("Zaufany Blender do renderu sceny",exact=True).fill(engine)
   last.get_by_text("Wyrenderuj obraz sceny lokalnie",exact=True).click()
   final=page.locator('#chat-history .bubble').last;expect(final).to_contain_text("Blender wyrenderował rzeczywisty obraz",timeout=300000);expect(page.locator('#chat-send')).to_be_enabled(timeout=300000)
   page.screenshot(path=str(ROOT/"scenehdri067-result.png"));result=save(final,"result");warm=verify_image(result,r,preview)
   last=send(Q2,"Dołączyłem sprawdzoną mapę HDRI","cool-bundle");cool_bundle=save(last,"cool-bundle");cool_recipe,cool_preview=verify_bundle(cool_bundle,"cool.hdr")
   last.get_by_label("Zaufany Blender do renderu sceny",exact=True).fill(engine);last.get_by_text("Wyrenderuj obraz sceny lokalnie",exact=True).click()
   final=page.locator('#chat-history .bubble').last;expect(final).to_contain_text("Oświetlenie HDRI obliczone",timeout=300000);expect(page.locator('#chat-send')).to_be_enabled(timeout=300000)
   cool=verify_image(save(final,"cool-result"),cool_recipe,cool_preview);assert warm[1]!=cool[1] and warm[0]["subject_frame_bounds"]==cool[0]["subject_frame_bounds"]
   for name,data in FILES.items():assert (d/name).read_bytes()==data
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: portable HDRI and GLB jobs, malformed/hash held, two actual approved Cycles renders with different environment and same geometry")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
