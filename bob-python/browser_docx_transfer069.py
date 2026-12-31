"""Actual desktop chooser → exact transferred ZIP → optional real APK.
Set BOB_DOCX_TRANSFER069 to actual exported Android fixture artifact for
cross-device proof; otherwise only a synthetic identical bundled source file.
"""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import docx_program069 as doc
from docx_transfer_fixture069 import IMPORT
ROOT=Path(__file__).parent.resolve()
ready=doc.toolchain_status();transfer=os.getenv("BOB_DOCX_TRANSFER069")
if os.getenv("BOB_DOCX_REQUIRE_APK")=="1":assert ready,"Actual SDK/JDK required for this gate"
if os.getenv("BOB_DOCX_REQUIRE_TRANSFER")=="1":assert transfer,"Actual Android saved ZIP required"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();sentinel=project/'example.txt';sentinel.write_text("unchanged",encoding="utf-8");memory=d/'memory.sqlite'
 source=Path(transfer).resolve() if transfer else d/"synthetic-Bob-DOCX-source.zip"
 if not transfer:source.write_bytes(doc.source_archive())
 assert source.read_bytes()==doc.source_archive(),source.name
 wrong=d/"wrong.zip";wrong.write_bytes(doc.source_archive()+b"UNRELATED")
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 def anchor():
  with sqlite3.connect(memory) as db:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
 try:
  url=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   hist=page.locator('#chat-history .bubble')
   def send(q,e):
    before=hist.count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();return hist.last
   def choose(file,e,label):
    before=hist.count()
    button=hist.last.get_by_role("button",name="Wybierz ZIP źródeł czytnika",exact=True);expect(button).to_be_visible()
    with page.expect_file_chooser() as picker:button.click()
    picker.value.set_files(file)
    expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    page.screenshot(path=str(ROOT/("docxtransfer069-"+label+".png")));return hist.last
   def download(last,label,name):
    x=last.get_by_text(label,exact=True);expect(x).to_be_visible()
    with page.expect_download() as downloaded:x.click()
    target=ROOT/name;downloaded.value.save_as(target);return target.read_bytes()
   send(IMPORT,"Wybierz zapisany ZIP czytnika DOCX")
   # Actual authorized local URL after opening a fresh document; stale picker
   # doesn't silently select a file without the user's UI choice.
   page.goto("about:blank");page.goto(url);expect(hist.last).to_contain_text("Wybierz zapisany ZIP")
   wrong_row=choose(wrong,"Nie potwierdziłem identycznych źródeł","rejected")
   expect(wrong_row.get_by_text("Zapisz źródła programu (ZIP)")).to_have_count(0)
   last=choose(source,"Wczytałem i potwierdziłem identyczny ZIP","imported")
   assert anchor()==doc.anchor(doc.source_archive(),"source_ready")
   assert download(last,"Zapisz źródła programu (ZIP)","docxtransfer069-received.zip")==source.read_bytes()
   last=send("Przygotuj APK","Zbudowałem testowo podpisany APK" if ready else "Źródła ZIP są gotowe")
   if ready:
    a=anchor();assert a["build_state"]=="apk_ready"
    raw=download(last,"Zapisz APK, źródła i raport (ZIP)","docxtransfer069-build.zip")
    apk=download(last,"Pobierz APK czytnika","docxtransfer069-Bob-DOCX.apk");assert apk==doc.verified_apk(raw,a)
   else:expect(last.get_by_text("Pobierz APK czytnika")).to_have_count(0)
   page.screenshot(path=str(ROOT/"docxtransfer069-result.png"))
   assert list(project.iterdir())==[sentinel] and sentinel.read_text()=="unchanged"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  proc.communicate(timeout=20);assert proc.returncode==0
  print("PASS actual Windows local picker, "+("actual Android exported bytes" if transfer else "synthetic exact bytes")+", rejected changed ZIP, "+("real APK" if ready else "source-only SDK unavailable")+", no install or project write.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
