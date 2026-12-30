"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 import struct,zlib,random
 def image(w,h,noisy=False):
  def chunk(kind,data):
   return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data))
  c=zlib.compressobj(6);z=b"";r=random.Random(5)
  for _ in range(h):
   row=r.randbytes(w*3) if noisy else b"\x80"*(w*3)
   z+=c.compress(b"\x00"+row)
  z+=c.flush()
  return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",z)+chunk(b"IEND",b"")
 files={"huge.png":image(4096,4096),"small.png":image(256,256,True),"bad.png":b"broken","secret.png":image(128,128),"other.txt":b"ignore"}
 assert len(files["small.png"])>len(files["huge.png"])
 for name,data in files.items():(d/name).write_bytes(data)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź pamięć tekstur w projekcie","2 nagłówków, razem 67371008 B","texturebudget054-found.png")
   body=last.inner_text()
   for value in ("64.25 MiB","niepotwierdzone: 1","huge.png — 4096 × 4096, 64.00 MiB","small.png — 256 × 256, 0.25 MiB"):assert value in body,body
   for value in ("secret.png","other.txt","bad.png"):assert value not in body,body
   assert body.index("huge.png")<body.index("small.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: valid different sized PNG header estimate, decoded ranking differs from disk, bad/protected excluded, files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
