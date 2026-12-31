"""Actual Windows UI with controlled synthetic public network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,pypi_compat063 as m,pypi_compat_fixture063 as fix
gui.public_status=lambda:True
reads=[]
def read(name,version):reads.append((name,version));return fix.read(name,version)
m.read=read;gui.main()
assert reads==[("DemoLib","1.0.0"),("DemoLib","2.0.0")],reads
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from pypi_compat_fixture063 import Q,BAD,EXPECTED
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,EXPECTED,"pypicompat063-results.png")
   assert all(x in last.inner_text() for x in ("1.0.0: zgodna deklaracja","2.0.0: niezgodna deklaracja","https://pypi.org/project/demolib/1.0.0/","https://pypi.org/project/demolib/2.0.0/"))
   send(BAD,"Nie potwierdziłem porównania","pypicompat063-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: actual explicit release comparison, exact two synthetic metadata reads, source links, private name held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
