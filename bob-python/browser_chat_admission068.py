"""Actual two browser tabs: no hidden duplicate heavy chat, preserve other draft."""
import os,sys,subprocess,tempfile,shutil,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"tests"))
from test_chat_admission068 import SERVER
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   ctx=browser.new_context(viewport={"width":480,"height":920});a=ctx.new_page();a.goto(url);expect.set_options(timeout=120000)
   def send(page,q):page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
   def get_entries():
    path=d/"trace.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
   send(a,"Napisz opis: Początek rozmowy.");expect(a.locator("#chat-history .bubble").last).to_contain_text("QA rozmowa");expect(a.locator("#chat-send")).to_be_enabled()
   b=ctx.new_page();b.goto(url);expect(b.locator("#chat-history .bubble")).to_have_count(2)
   assert a.evaluate("() => typeof navigator.locks.request")==b.evaluate("() => typeof navigator.locks.request")=="function"
   task="Zrób materiał PBR drewna 1024";send(a,task)
   deadline=time.monotonic()+15
   while not any("compute" in e for e in get_entries()):
    assert time.monotonic()<deadline
    time.sleep(.02)
   begin=time.monotonic();send(b,task)
   expect(b.locator("#chat-progress")).to_contain_text("Bob już pracuje w innym oknie",timeout=3000);expect(b.locator("#chat-input")).to_have_value(task)
   latency=time.monotonic()-begin
   assert not any("computed" in e for e in get_entries()),"second was not rejected while first still computing"
   b.screenshot(path=str(ROOT/"chatadmission068-blocked.png"))
   expect(a.locator("#chat-history .bubble").last).to_contain_text("1024×1024");expect(a.locator("#chat-send")).to_be_enabled()
   # The second old view still refers to prior epoch. Backend must reject;
   # the draft is restored and actual latest history appeared. No automatic resend.
   b.locator("#chat-send").click()
   expect(b.locator("#chat-progress")).to_contain_text("Rozmowa zmieniła się w innym oknie")
   expect(b.locator("#chat-input")).to_have_value(task);expect(b.locator("#chat-history .bubble")).to_have_count(4);expect(b.locator("#chat-send")).to_be_enabled()
   assert sum("compute" in e for e in get_entries())==1
   b.screenshot(path=str(ROOT/"chatadmission068-stale.png"))
   send(b,"Napisz opis: Następna rozmowa.");expect(b.locator("#chat-history .bubble").last).to_contain_text("QA rozmowa");expect(b.locator("#chat-history .bubble")).to_have_count(6);expect(b.locator("#chat-send")).to_be_enabled()
   b.screenshot(path=str(ROOT/"chatadmission068-recovered.png"))
   b.on("dialog",lambda x:x.accept());b.locator("#tools-toggle").click();b.locator("#close").click();expect(b.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0 and "PROCESSES_STOPPED" in out,(out,err)
  entries=get_entries();assert sum("compute" in e for e in entries)==1 and sum("start" in e for e in entries)==2,entries
  print(f"PASS actual two tab browser: native Web Lock rejected second while first computed, latency {latency:.3f}s, draft and stale-context recovery preserved; one actual 1024 PBR; real synthetic owned model child released/restarted.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
