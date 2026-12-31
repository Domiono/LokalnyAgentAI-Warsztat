"""Actual Windows browser UI project move and local verified import."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from portable_routine_fixture067 import *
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
   send(SAVE,"Zapisałem rutynę","portableroutines067-source.png");send(SECOND_SAVE,"Zapisałem rutynę","portableroutines067-source2.png")
   send(EXPORT,"Wyeksportowałem sprawdzone rutyny","portableroutines067-export.png")
   data=(src/"BobRutyny.json").read_bytes();check_package(data)
   send(EXPORT,"Nie nadpisałem istniejącego","portableroutines067-no-overwrite.png");assert (src/"BobRutyny.json").read_bytes()==data
   close(p);(dst/"BobRutyny.json").write_bytes(data)
   p=launch(dst,18082)
   send(LIST,"Rutyny wybranego projektu: 0","portableroutines067-new-project.png")
   send(IMPORT,"2 nowych, 0","portableroutines067-import.png")
   result=send(RUN,"Suma: 20","portableroutines067-run.png");assert "JSON: 0." in result
   send(IMPORT,"0 nowych, 2","portableroutines067-identical.png")
   (dst/"Dane.csv").write_bytes(b"Nazwa;Cena\nA;brak\n")
   send(IMPORT,"Nie przeniosłem rutyn","portableroutines067-schema-held.png")
   close(p);browser.close()
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows UI: portable multi-read routines, no overwrite, project move/revalidate, fresh output, schema held",flush=True)
