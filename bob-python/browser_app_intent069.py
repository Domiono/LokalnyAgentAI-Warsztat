"""Actual chat, real source ZIP download and optional actual local SDK APK."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import docx_program069 as doc
from app_intent_fixture069 import FIRST,ASK,BUILD
ROOT=Path(__file__).parent.resolve()
ready=doc.toolchain_status()
if os.getenv("BOB_DOCX_REQUIRE_APK")=="1":assert ready,"Actual local SDK is required for this gate"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();sentinel=project/'example.txt';sentinel.write_text("unchanged",encoding="utf-8");memory=d/'memory.sqlite'
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 def anchor():
  with sqlite3.connect(memory) as db:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
 try:
  url=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   hist=page.locator('#chat-history .bubble')
   def send(q,expected,label):
    before=hist.count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(hist).to_have_count(before+2);last=hist.last;expect(last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
    page.screenshot(path=str(ROOT/("appintent069-"+label+".png")));return last
   def save(last,label,name):
    link=last.get_by_text(label,exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/name;downloaded.value.save_as(target);return target.read_bytes()
   # Exact original two user questions. First is concrete polite creation;
   # second is capability/status, not consent to start a compiler.
   last=send(FIRST,"Przygotowałem działające źródła","source")
   assert anchor()["build_state"]=="source_ready"
   raw=save(last,"Zapisz źródła programu (ZIP)","appintent069-source.zip");assert raw==doc.source_archive()
   expect(last.get_by_text("Pobierz APK czytnika")).to_have_count(0)
   last=send(ASK,"mogę spróbować zbudować APK po poleceniu" if ready else "nie potwierdziłem kompletnego","capability")
   assert anchor()["build_state"]=="source_ready";expect(last.get_by_text("Pobierz APK czytnika")).to_have_count(0)
   page.goto("about:blank");page.goto(url)
   expect(hist.last).to_contain_text("nie zainstalowałem" if not ready else "Nie zainstaluję go sam")
   assert save(hist.last,"Zapisz źródła programu (ZIP)","appintent069-reopened.zip")==raw
   last=send(BUILD,"Zbudowałem testowo podpisany APK" if ready else "Źródła ZIP są gotowe","build")
   if ready:
    a=anchor();assert a["build_state"]=="apk_ready"
    built=save(last,"Zapisz APK, źródła i raport (ZIP)","appintent069-build.zip")
    apk=save(last,"Pobierz APK czytnika","appintent069-Bob-DOCX.apk");assert apk==doc.verified_apk(built,a)
    last=send(BUILD,"APK jest już","already-built")
    assert anchor()==a
    assert save(last,"Pobierz APK czytnika","appintent069-Bob-DOCX-again.apk")==apk
   else:
    assert anchor()["build_state"]=="source_ready";expect(last.get_by_text("Pobierz APK czytnika")).to_have_count(0)
   last=send("Przetestuj ten program","nie test działania" if ready else "nie jest test uruchomienia","test")
   last=send("zainstaluj tę aplikację","Nie instaluję jej automatycznie","install")
   last=send("Przygotuj apk i wyślij","Niczego teraz nie zbudowałem","hold")
   assert list(project.iterdir())==[sentinel] and sentinel.read_text()=="unchanged"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  proc.communicate(timeout=20);assert proc.returncode==0
  print("PASS Windows exact original natural requests, source archive download/reopen; "+("actual signed APK built/downloaded and no rebuild" if ready else "honest source-only no SDK")+"; no install, no project write.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
