"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from glb_color_fixture060 import FILES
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
   last=send("Pokaż kolorowy podgląd GLB z pliku colors.glb z przodu","4 trójkątów","glbcolor060-front.png")
   assert "Kolor z baseColorFactor" in last.inner_text() and "bez pełnego PBR" in last.inner_text()
   img=last.locator("img").first;expect(img).to_be_visible();img.scroll_into_view_if_needed()
   data=img.evaluate("""(e)=>{const c=document.createElement('canvas');c.width=e.naturalWidth;c.height=e.naturalHeight;c.getContext('2d').drawImage(e,0,0);return c.toDataURL('image/png').split(',')[1]}""")
   raw=base64.b64decode(data);assert struct.unpack_from(">II",raw,16)==(256,256);assert len(raw)>500
   from png_alpha056 import decode
   w,h,ch,pix,_,_=decode(raw);pixel=lambda x,y:tuple(pix[(y*w+x)*ch:(y*w+x)*ch+3])
   r,g,b,y,c=[pixel(x,y) for x,y in ((45,90),(115,90),(45,160),(115,160),(200,95))]
   assert r[0]>180 and r[1:]==(0,0) and g[1]>180 and g[0]==g[2]==0 and b[2]>180 and b[:2]==(0,0) and y[0]>180 and y[1]>180 and y[2]==0 and c[2]>c[1]>c[0]>0
   (ROOT/"glbcolor060-front-actual.png").write_bytes(raw)
   page.screenshot(path=str(ROOT/"glbcolor060-front.png"))
   for name in ("alpha.glb","external.glb"):
    last=send("Pokaż kolorowy podgląd GLB z pliku "+name,"Nie przygotowałem kolorowego podglądu","glbcolor060-"+name+".png")
    expect(last.locator("img")).to_have_count(0)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: real UV0 PNG base colors and material factor, unsupported alpha and external URI held; original GLBs unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
