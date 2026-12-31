"""Actual desktop text, downloaded inert printable document, edit preserved."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from draft_print_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir();(project/"untouched.txt").write_bytes(b"untouched")
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',str(project),'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"HOME":td,"USERPROFILE":td})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();return last
   def save(row,body,title,label):
    link=row.get_by_text("Zapisz dokument do druku (HTML)");expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("draftprint069-"+label+".html");downloaded.value.save_as(target);check(target.read_bytes(),body,title)
    # Inspect actual downloaded HTML in a separate page; literal markup remains text.
    doc=browser.new_page();doc.goto(target.as_uri());assert doc.locator("article.draft").text_content()==body;assert doc.locator("script").count()==0
    assert doc.locator("h1").count()==bool(title)
    if title:assert doc.locator("h1").text_content()==title
    doc.close();page.screenshot(path=str(ROOT/("draftprint069-"+label+".png")))
   for q,e in PRE:send(q,e)
   last=send(MIXED,"Nie potwierdziłem aktualnej wersji");expect(last.get_by_text("Zapisz dokument do druku (HTML)")).to_have_count(0)
   send(PRINT,"Przygotowałem dokument HTML do druku")
   page.goto("about:blank");page.goto(url);last=page.locator("#chat-history .bubble").last;save(last,FULL,TITLE,"first")
   send(CHANGE,REVISED);last=send(PRINT2,"Przygotowałem dokument HTML do druku");save(last,REVISED,"","second")
   old=page.get_by_text("Zapisz dokument do druku (HTML)").first.locator("..");save(old,FULL,TITLE,"historical")
   send("Cofnij zmianę tekstu",FULL)
   assert {f.name:f.read_bytes() for f in project.iterdir()}=={"untouched.txt":b"untouched"}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows actual printable text document, exact downloaded HTML and lineage")
