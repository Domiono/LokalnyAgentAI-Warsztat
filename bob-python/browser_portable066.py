"""Actual Windows browser UI project move and local verified import."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from portable_lessons_fixture066 import *
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 base=Path(td);src=base/"source";dst=base/"moved";src.mkdir();dst.mkdir();seed(src);seed(dst,True)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());expect.set_options(timeout=60000)
  def launch(folder,port):
   p=subprocess.Popen([sys.executable,"-c",script,"--project",str(folder),"--port",str(port),"--memory",str(base/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   url=p.stdout.readline().strip().split("adres: ",1)[1];page.goto(url);return p
  def send(q,expected,label):
   page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(expected);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last.inner_text()
  def close(p):
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");p.communicate(timeout=20);assert p.returncode==0
  p=launch(src,18081)
  try:
   send(SAVE,"Zapamiętałem","portable066-source-csv.png");send(SECOND_SAVE,"Zapamiętałem","portable066-source-json.png")
   send(EXPORT,"Wyeksportowałem sprawdzone","portable066-export.png")
   data=(src/"BobOdczyty.json").read_bytes();assert set(map(tuple,json.loads(data)["lessons"]))=={(PHRASE,TARGET),(SECOND,SECOND_TARGET)}
   send(EXPORT,"Nie nadpisałem istniejącego","portable066-no-overwrite.png");assert (src/"BobOdczyty.json").read_bytes()==data
   close(p);(dst/"BobOdczyty.json").write_bytes(data)
   p=launch(dst,18082)
   send(LIST,"Nie mam zapisanych","portable066-new-project.png")
   send(IMPORT,"2 nowych, 0","portable066-import.png")
   result=send(PHRASE,"Zalecany odczyt","portable066-recommend.png");assert TARGET in result and "Suma:" not in result
   send(TARGET,"Suma: 20","portable066-explicit.png")
   send(IMPORT,"0 nowych, 2","portable066-identical.png")
   (dst/"Dane.csv").write_bytes(b"Nazwa;Cena\nA;brak\n")
   send(IMPORT,"Nie przeniosłem odczytów","portable066-schema-held.png")
   close(p);browser.close()
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows UI: local export, no overwrite, project move/revalidate, no automatic read, schema held",flush=True)
