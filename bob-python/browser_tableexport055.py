"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script='import gui,public_web\ngui.public_status=lambda:True\ncalls=[]\ndef read(u):\n assert u=="https://example.org/catalog",u\n calls.append(u);assert len(calls)==1,calls\n return public_web.extract(b\'<title>Price list</title><table><tr><th>Tool</th><th>Price</th></tr><tr><td>Drill</td><td>=1+2</td></tr><tr><td>Saw</td><td>49 zl</td></tr></table>\',u)\npublic_web.read_url=read;gui.main()\nassert len(calls)==1,calls\n'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,absent=None):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    if absent:assert absent not in last.inner_text(),last.inner_text()
    page.screenshot(path=str(ROOT/name))
    return last
   send("Otwórz https://example.org/catalog","Odczytałem publiczną stronę","tableexport055-read.png")
   last=send("Zapisz tabelę 1 jako CSV","Przygotowałem lokalny CSV","tableexport055-link.png")
   with page.expect_download() as downloading:last.get_by_text("Zapisz tabelę (CSV)").click()
   pth=d/"result.csv";downloading.value.save_as(pth)
   data=pth.read_bytes();assert data.startswith(b"\xef\xbb\xbf")
   import csv,io
   rows=list(csv.reader(io.StringIO(data.decode("utf-8-sig")),delimiter=";"))
   assert rows==[["Tool","Price"],["Drill","'=1+2"],["Saw","49 zl"]],rows
   page.goto(url);expect(page.get_by_text("Zapisz tabelę (CSV)").last).to_be_visible();page.screenshot(path=str(ROOT/"tableexport055-reload.png"))
   (ROOT/"tableexport055-result.csv").write_bytes(data)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: downloaded local UTF-8 BOM quoted CSV from saved table, exact rows, formula neutralized, link survives reload, no new read",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
