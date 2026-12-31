"""Actual Windows chat: named part, exact world UV scale, approved Blender PBR render."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from world_pbr_fixture068 import CASES,fixtures,verify,verify_render
engine=os.environ["BOB_QA_BLENDER"]
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td};source=fixtures()
 for name,data in source.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("worldpbr068-"+label+".png")));return last
   def save(last,label):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    path=ROOT/("worldpbr068-"+label+".zip");downloaded.value.save_as(path);return path.read_bytes()
   for name,q,want in CASES:
    last=send(q,"Nałożyłem trzy lokalne mapy PBR tylko na część" if want else "Nie przygotowałem kopii z materiałem",name)
    if want:
     bundle=save(last,name);verify(bundle,name,source)
     if name=="panel":
      last.get_by_label("Zaufany Blender do renderu sceny",exact=True).fill(engine);last.get_by_text("Wyrenderuj obraz sceny lokalnie",exact=True).click()
      row=page.locator("#chat-history .bubble").last;expect(row).to_contain_text("Blender wyrenderował rzeczywisty obraz",timeout=300000);expect(page.locator("#chat-send")).to_be_enabled(timeout=300000);render=save(row,"render");print(verify_render(render,bundle));page.screenshot(path=str(ROOT/"worldpbr068-render.png"))
    else:expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   for name,data in source.items():assert (d/name).read_bytes()==data
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows named part actual UV size, two independent instances, local PBR maps, approved actual Blender 512px render, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
