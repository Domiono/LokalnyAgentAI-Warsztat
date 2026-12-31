"""Actual Windows browser UI, inspect retained provider preview and final persisted evidence."""
import os,sys,subprocess,tempfile,sqlite3,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,identity_native069_fixture as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.READS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from identity_native069_fixture import *
 memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(memory),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  def anchor():
   db=sqlite3.connect(memory)
   try:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   finally:db.close()
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,want):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(want);expect(page.locator("#chat-send")).to_be_enabled();return last
   for j,(q,provider,selected,expected,site) in enumerate(CASES):
    last=send(q,"Sprawdziłem publiczne strony")
    expect(last).to_contain_text("Wspólne deklaracje pochodzenia: 1; zachowane rezerwowo: 1.")
    saved=anchor();check_anchor(saved,selected)
    for u in selected:
     for quote in quotes(u):expect(last).to_contain_text(quote)
    expect(last).not_to_contain_text("UNVERIFIED_SNIPPET")
    # Actual retained preview navigation uses provider arrival order, not citation order.
    page.locator("#work-preview summary").click()
    for i in reversed(range(len(provider))):
     expect(page.locator("#work-preview-count")).to_contain_text(f"Odczyt {i+1} z {len(provider)}")
     expect(page.locator("#work-preview-address")).to_have_text(provider[i])
     body=page.locator("#work-preview-body")
     expect(body).to_contain_text(DEFERRED if i==1 else f"źródło [S{1 if i==0 else 2}]")
     if i==1:expect(body).not_to_contain_text("[S")
     page.screenshot(path=str(ROOT/f"identitynative069-{j}-preview-{i}.png"))
     if i:page.locator("#work-preview-prev").click()
    last=send(FOLLOW,expected);expect(last).to_contain_text(site)
    for n,u in enumerate(selected,1):expect(last).to_contain_text(f"[S{n}] {u}")
    check_anchor(anchor(),selected);assert anchor()["read_sources"]==saved["read_sources"]
    page.screenshot(path=str(ROOT/f"identitynative069-{j}-audit.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: exact preview arrival, reserved S3, preserved two-source S1/S2, no canonical fetch")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
