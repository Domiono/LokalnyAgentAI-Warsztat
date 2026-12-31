"""Actual desktop builds prior APK, edits verified form, retains old result."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,zipfile,io
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import native_form069 as app
from native_form_intent_fixture069 import A,ASK,FIELDS
from native_form_revision_fixture069 import ADD,ADDED,RENAME,RENAMED,REMOVE,REMOVED,TYPE,TYPED
ROOT=Path(__file__).parent.resolve()
ready=app.toolchain_status()
if os.getenv("BOB_FORM_REQUIRE_APK")=="1":assert ready,"Actual SDK/JDK required"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();sentinel=project/'example.txt';sentinel.write_text("unchanged",encoding="utf-8");memory=d/'memory.sqlite'
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 def anchor():
  with sqlite3.connect(memory) as db:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
 try:
  url=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   hist=page.locator('#chat-history .bubble')
   def send(q,e,label):
    before=hist.count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    page.screenshot(path=str(ROOT/("nativeformrevision069-"+label+".png")));return hist.last
   def save(last,label,name):
    x=last.get_by_text(label,exact=True);expect(x).to_be_visible()
    with page.expect_download() as downloaded:x.click()
    target=ROOT/name;downloaded.value.save_as(target);return target.read_bytes()
   def source(last,fields,label):
    expect(last.get_by_text("Pobierz APK formularza")).to_have_count(0);assert anchor()["build_state"]=="source_ready"
    raw=save(last,"Zapisz źródła formularza (ZIP)","nativeformrevision069-"+label+".zip");assert app.source_fields(raw)==fields;return raw
   send(ASK,"Jakie pola ma mieć","ask");last=send(FIELDS,"Kwota (liczba)","initial")
   old_source=source(last,A,"old-source");old_source_idx=hist.count()-1
   last=send("Przygotuj APK","Zbudowałem testowo podpisany APK formularza" if ready else "Źródła ZIP są gotowe","old-build")
   old_idx=hist.count()-1;old_apk=None
   if ready:
    old_a=anchor();archive=save(last,"Zapisz APK, źródła i raport (ZIP)","nativeformrevision069-old-build.zip")
    old_apk=save(last,"Pobierz APK formularza","nativeformrevision069-old.apk");assert app.verified_apk(archive,old_a)==old_apk
   for q,fields,n in ((ADD,ADDED,"added"),(RENAME,RENAMED,"renamed"),(REMOVE,REMOVED,"removed"),(TYPE,TYPED,"typed")):
    last=send(q,"Przygotowałem nową wersję źródeł","edit-"+n)
    expect(last).to_contain_text("Nie przenosi automatycznie zapisanych wpisów")
    source(last,fields,n)
   last=send("Dodaj pole Koszt i zbuduj APK","Nie potwierdziłem jednej dokładnej zmiany","mixed");source(last,TYPED,"held")
   assert save(hist.nth(old_source_idx),"Zapisz źródła formularza (ZIP)","nativeformrevision069-old-source-again.zip")==old_source
   if ready:assert save(hist.nth(old_idx),"Pobierz APK formularza","nativeformrevision069-old-again.apk")==old_apk
   final=send("Przygotuj APK","Zbudowałem testowo podpisany APK formularza" if ready else "Źródła ZIP są gotowe","new-build")
   if ready:
    a=anchor();archive=save(final,"Zapisz APK, źródła i raport (ZIP)","nativeformrevision069-new-build.zip")
    apk=save(final,"Pobierz APK formularza","nativeformrevision069-new.apk");assert apk==app.verified_apk(archive,a) and apk!=old_apk
    with zipfile.ZipFile(io.BytesIO(apk)) as z:assert json.loads(z.read("assets/fields.json"))==TYPED
   else:source(final,TYPED,"final-source")
   assert app.package_for(A)!=app.package_for(TYPED);assert list(project.iterdir())==[sentinel] and sentinel.read_text()=="unchanged"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  proc.communicate(timeout=20);assert proc.returncode==0
  print("PASS Windows actual four separate form source revisions, old artifact download unchanged, "+("actual old/new signed APK only on explicit request" if ready else "source-only")+ "; no install.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
