"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_conflicts_fixture066 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_conflicts_fixture066 import Q0,Q,EXPECTED,COUNTS,URLS,BODY
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q0,"Sprawdziłem publiczne strony", "conflicts066-initial.png")
   last=send(Q,EXPECTED,"conflicts066-results.png")
   for i,url in enumerate(URLS,1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",url)
   expect(last).not_to_contain_text("UNVERIFIED")
   expect(last).to_contain_text(COUNTS)
   link=last.get_by_text("Zapisz raport źródeł (TXT)")
   with page.expect_download() as downloading:link.click()
   path=d/"conflict-report.txt";downloading.value.save_as(path);data=path.read_text(encoding="utf-8")
   assert EXPECTED in data and COUNTS in data and BODY[1] in data and "UNVERIFIED" not in data
   for i,u in enumerate(URLS,1):assert f"[S{i}] {u}" in data and f"2026-03-0{i} (deklaracja strony)" in data
   (ROOT/"conflicts066-report.txt").write_text(data,encoding="utf-8")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: offline conflict audit and actual TXT download")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
