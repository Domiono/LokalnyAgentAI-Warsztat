"""Actual Chromium read trace navigation with six synthetic remote reads."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,preview_visual_fixture065 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.READS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from preview_visual_fixture065 import Q,EXPECTED,READS
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator("#chat-input").fill(Q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble").last).to_contain_text(EXPECTED);expect(page.locator("#chat-send")).to_be_enabled()
   page.locator("#work-preview summary").click()
   expect(page.locator("#work-preview-count")).to_have_text("Odczyt 6 z 6")
   for _ in range(5):page.locator("#work-preview-prev").click()
   expect(page.locator("#work-preview-count")).to_have_text("Odczyt 1 z 6 · podgląd wstrzymany")
   expect(page.locator("#work-preview-address")).to_have_text(READS[0])
   visual=page.locator("#work-preview-open");expect(visual).to_be_visible();expect(visual).to_have_attribute("href",READS[0]);expect(visual).to_have_attribute("rel","noopener noreferrer")
   page.screenshot(path=str(ROOT/"previewvisual065-history.png"))
   page.context.route(READS[0],lambda route:route.fulfill(status=200,content_type="text/html",body="<h1>Synthetic actual source</h1>"))
   with page.context.expect_page() as popup:visual.click()
   opened=popup.value;opened.wait_for_load_state();expect(opened.locator("h1")).to_have_text("Synthetic actual source")
   assert opened.url==READS[0] and opened.evaluate("window.opener===null && document.referrer===''" )
   opened.screenshot(path=str(ROOT/"previewvisual065-page.png"));opened.close()
   expect(page.locator("#work-preview-address")).to_have_text(READS[0])
   page.locator("#chat-input").fill("Jak masz na imię?");page.locator("#chat-send").click()
   expect(page.locator("#work-preview")).to_be_hidden();expect(visual).not_to_have_attribute("href",READS[0])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: six retained read events, stable paused first page, exact source link opens isolated visual tab, reset clears")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
