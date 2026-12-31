"""Actual desktop UI prototype: goal, clarification, verified checkpoint, resume."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from wav_trim_follow_fixture068 import FILES,PRE,CONTROL,POST,EXPECTED,STEREO,OUT,TAMPER
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,content in FILES.items():
  target=d/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
 memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def checkpoint():
  db=sqlite3.connect(memory)
  try:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_wav_receipt068'").fetchone()[0])
  finally:db.close()
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e,label):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    page.screenshot(path=str(ROOT/("wavtrimfollow068-"+label+".png")));return last
   for i,(q,e) in enumerate(PRE):
    last=send(q,e,"pre-"+str(i))
    if i<3:assert not (d/OUT).exists()
   assert (d/OUT).read_bytes()==EXPECTED and (d/"Nagranie.wav").read_bytes()==FILES["Nagranie.wav"]
   row=checkpoint();assert row["phase"]=="verified" and row["spec"]["format"]=="wav" and row["spec"]["frames"]==4 and row["spec"]["lead"]==2 and row["spec"]["tail"]==3 and row["spec"]["rate"]==8000 and row["spec"]["channels"]==1
   stamp=(d/OUT).stat().st_mtime_ns
   for i,(q,e) in enumerate(CONTROL):
    send(q,e,"control-"+str(i));assert checkpoint()==row and (d/OUT).stat().st_mtime_ns==stamp
   (d/OUT).write_bytes(TAMPER)
   send("Sprawdź zapis kopii WAV","Nie potwierdziłem trwałego zapisu","tamper")
   assert checkpoint()["phase"]=="blocked" and (d/OUT).read_bytes()==TAMPER
   send("Odrzuć zapis kopii WAV","Odrzuciłem tylko lokalny zapis","discard")
   assert (d/OUT).read_bytes()==TAMPER
   for i,(q,e) in enumerate(POST):
    reply=send(q,e,"post-"+str(i))
    if i<3:assert not (d/"Wynik.wav").exists()
    if i==1:expect(reply).to_contain_text("1. Nagranie.wav");expect(reply).to_contain_text("2. Stereo.wav")
   assert (d/"Wynik.wav").read_bytes()==STEREO and checkpoint()["spec"]["channels"]==2
   assert {n:(d/n).read_bytes() for n in FILES}==FILES and (d/OUT).read_bytes()==TAMPER
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural WAV goal, copy consent, retained PCM bytes, stable receipt recovery and no overwrite")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
