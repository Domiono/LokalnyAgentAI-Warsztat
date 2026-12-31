"""Actual Windows chat and owned local HTTP child; RAM telemetry is simulated."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r'''
import os,json
from pathlib import Path
from warm_pressure_fixture069 import Fixture
import gui
root=Path(os.environ["BOB_QA_ROOT"]);f=Fixture(root)
stop=f.manager.stop
def traced_stop():
 owner=f.manager.proc
 stop()
 if owner is not None:
  assert owner.poll() is not None and f.manager.proc is None
  with (root/"stops.jsonl").open("a",encoding="utf-8") as out:out.write(json.dumps({"pid":owner.pid,"exit":owner.poll()})+"\n")
f.manager.stop=traced_stop
try:gui.serve(f.state,no_browser=True)
finally:
 f.close();assert f.manager.preferred.samefile(f.model) and f.model.read_bytes()==b"synthetic model"
 print("OWNED_CHILDREN_REAPED_AND_PROFILE_PRESERVED",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  def rows(name):return [json.loads(x) for x in (d/name).read_text(encoding="utf-8").splitlines()]
  def completion():return [r for r in rows("wire.jsonl") if "completion" in r]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,i,text,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-history .bubble").last).to_contain_text(text);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("warmpressure069-"+label+".png")))
   first="Napisz opis: pierwsza scena testowa."
   second="Napisz opis: druga scena testowa."
   blocked="Napisz opis: nieprzekazany tekst testowy."
   third="Napisz opis: trzecia scena testowa."
   send(first,1,"QA gotowa","first")
   pid=json.loads((d/"ready-0.json").read_text())["pid"]
   (d/"mode.txt").write_text("transient",encoding="utf-8")
   send(second,2,"QA gotowa","transient");assert not (d/"stops.jsonl").exists()
   assert [r["completion"] for r in completion()]==[0,0]
   (d/"mode.txt").write_text("sustained",encoding="utf-8");wire_before=rows("wire.jsonl")
   send(blocked,3,"Nie wysłałem pytania do modelu","held")
   assert rows("wire.jsonl")==wire_before and rows("stops.jsonl")[-1]["pid"]==pid
   assert not (d/"ready-1.json").exists()
   (d/"mode.txt").write_text("normal",encoding="utf-8")
   send(third,4,"QA gotowa","recovered")
   assert [r["completion"] for r in completion()]==[0,0,1]
   payload=json.dumps(completion()[-1]["messages"],ensure_ascii=False)
   assert blocked not in payload and first in payload and second in payload and third in payload
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "OWNED_CHILDREN_REAPED_AND_PROFILE_PRESERVED" in stdout,(stdout,stderr)
  print("PASS Windows UI: warm transient kept child, confirmed pressure reaped real allocated child without any model request, next user send same profile/previous results, held text excluded")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
  for stream in (p.stdout,p.stderr):
   if stream is not None and not stream.closed:stream.close()
