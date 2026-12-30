"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from glb_preview_fixture060 import FILES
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
   images=[]
   for cmd,label in (("Pokaż podgląd GLB z pliku model.glb","iso"),("Pokaż podgląd GLB z pliku model.glb z boku","side")):
    last=send(cmd,"24 trójkątów","glbpreview060-"+label+".png")
    assert "bez tekstur, materiałów i animacji" in last.inner_text()
    img=last.locator("img").first;expect(img).to_be_visible();img.scroll_into_view_if_needed()
    data=img.evaluate("""(e)=>{const c=document.createElement('canvas');c.width=e.naturalWidth;c.height=e.naturalHeight;c.getContext('2d').drawImage(e,0,0);return c.toDataURL('image/png').split(',')[1]}""")
    raw=base64.b64decode(data);assert struct.unpack_from(">II",raw,16)==(256,256);assert len(raw)>500
    (ROOT/("glbpreview060-"+label+"-actual.png")).write_bytes(raw);images.append(raw)
    page.screenshot(path=str(ROOT/("glbpreview060-"+label+".png")))
   assert images[0]!=images[1]
   last=send("Pokaż model GLB z pliku skinned.glb","Nie przygotowałem podglądu","glbpreview060-held.png")
   expect(last.locator("img")).to_have_count(0)
   last=send("Pokaż model GLB z pliku lines.glb","Nie przygotowałem podglądu","glbpreview060-lines.png")
   expect(last.locator("img")).to_have_count(0)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: actual local geometry preview two views, skin and lines held, original GLBs unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
