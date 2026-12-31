"""Actual Windows UI with controlled synthetic public network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,python_dependency_research063 as m,python_dependency_research_fixture063 as fix
gui.public_status=lambda:True
reads=[]
def read(name):reads.append(name);return fix.read(name)
m.pypi.run=read;gui.main()
assert reads==["Pillow","PyYAML"],reads
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from python_dependency_research_fixture063 import FILES,Q,EXPECTED
 for name,body in FILES.items():(d/name).write_bytes(body)
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,EXPECTED,"pydepresearch063-results.png")
   for x in ("https://pypi.org/project/pillow/","https://pypi.org/project/pyyaml/","9.1.2","6.2.1"):assert x in last.inner_text(),last.inner_text()
   assert "internal_widget" not in last.inner_text()
   for name,body in FILES.items():assert (d/name).read_bytes()==body
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: actual local startup audit and two fixed alias metadata requests; unknown excluded; sources preserved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
