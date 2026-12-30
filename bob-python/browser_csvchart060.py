"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from csv_chart_fixture060 import FILES
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content.encode())
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Zrób wykres kolumny kwota według kolumny kategoria w pliku finanse.csv","Wykres słupkowy rzeczywistych sum","csvchart060-bars.png")
   for x in ("5 grup, 6 poprawnych rekordów; razem 1650","Przychody: 1500","Naprawy: -450","nieliczbowe 1","Wynik częściowy"):assert x in last.inner_text()
   img=last.locator("img").first;expect(img).to_be_visible();img.scroll_into_view_if_needed()
   data=img.evaluate("""(e)=>{const c=document.createElement('canvas');c.width=e.naturalWidth;c.height=e.naturalHeight;c.getContext('2d').drawImage(e,0,0);return c.toDataURL('image/png').split(',')[1]}""")
   raw=base64.b64decode(data);assert struct.unpack_from(">II",raw,16)==(640,222);assert len(raw)>500
   from png_alpha056 import decode
   w,h,ch,pix,_,_=decode(raw);pixel=lambda x,y:tuple(pix[(y*w+x)*ch:(y*w+x)*ch+3])
   for y,c,x0,x1 in ((56,(53,191,169),234,488),(90,(53,191,169),234,370),(158,(232,116,117),200,234),(192,(232,116,117),158,234)):
    assert [x for x in range(w) if pixel(x,y)==c]==list(range(x0,x1))
   (ROOT/"csvchart060-bars-actual.png").write_bytes(raw)
   page.screenshot(path=str(ROOT/"csvchart060-bars.png"))
   last=send("Zrób wykres kolumny kwota według kolumny kategoria w pliku many.csv","Nie przygotowałem wykresu","csvchart060-many.png");expect(last.locator("img")).to_have_count(0)
   last=send("Zrób wykres kolumny token według kolumny kategoria w pliku protected.csv","Nie przygotowałem wykresu","csvchart060-protected.png");expect(last.locator("img")).to_have_count(0)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: actual grouped CSV bars and pixel lengths incl negative, invalid row disclosed, 13 groups and protected header held, original files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
