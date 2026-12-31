"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r"""
import gui,web_search,public_web
gui.public_status=lambda:True
queries=[]
def search(q):
 queries.append(q);path={"native crash debugging SIGSEGV SIGABRT":"/a","graphics device lost VK_ERROR_DEVICE_LOST":"/b"}[q]
 return {"provider":"Synthetic QA","links":[{"url":"https://example.org"+path,"label":"Synthetic QA","snippet":"STALE"}],"query":q}
def read(u):
 body={"a":"The SIGSEGV marker signals a native crash in this synthetic diagnostic example.","b":"VK_ERROR_DEVICE_LOST is an example of a graphics device loss marker."}[u[-1]]
 return public_web.extract(("<title>Synthetic QA</title><p>"+body+"</p>").encode(),u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==["native crash debugging SIGSEGV SIGABRT","graphics device lost VK_ERROR_DEVICE_LOST"],queries
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from crash_compare_fixture062 import FILES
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
   send("Poszukaj w internecie rozwiązania błędów z ostatnich logów","Najpierw porównaj dwa logi","crashresearch062-held.png")
   send("Porównaj awarie w logach old.log i new.log","Błąd natywny: 2 → 1","crashresearch062-context.png")
   last=send("Poszukaj w internecie rozwiązania błędów z ostatnich logów","Pozostałe rodzaje markerów: 1","crashresearch062-sources.png")
   for x in ("The SIGSEGV marker signals","VK_ERROR_DEVICE_LOST is an example","nie potwierdzona przyczyna"):assert x in last.inner_text(),last.inner_text()
   assert "example@example.invalid" not in last.inner_text()
   expect(last.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/a")
   expect(last.get_by_role("link",name="Zobacz stronę S2 (nowa karta)")).to_have_attribute("href","https://example.org/b")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: local markers to fixed safe public query, exact source evidence, no log data")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
