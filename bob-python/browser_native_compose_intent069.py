"""Actual desktop conversation builds two user-defined composed forms."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,zipfile,io
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
import native_composed_form069 as app
from native_compose_intent_fixture069 import ASK,FIELDS,FORMULA,DIRECT,A,B
ROOT=Path(__file__).parent.resolve()
ready=app.toolchain_status()
if os.getenv("BOB_COMPOSE_REQUIRE_APK")=="1":assert ready,"Actual SDK/JDK required"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();sentinel=project/'example.txt';sentinel.write_text("unchanged",encoding="utf-8");memory=d/'memory.sqlite'
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 def anchor():
  with closing(sqlite3.connect(memory)) as db:
   with closing(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1")) as cursor:return json.loads(cursor.fetchone()[0])
 try:
  url=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=120000)
   hist=page.locator('#chat-history .bubble')
   def send(q,e,label):
    before=hist.count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    page.screenshot(path=str(ROOT/("nativecomposeintent069-"+label+".png")));return hist.last
   def save(last,label,name):
    x=last.get_by_text(label,exact=True);expect(x).to_be_visible()
    with page.expect_download() as downloaded:x.click()
    target=ROOT/name;downloaded.value.save_as(target);return target.read_bytes()
   last=send(ASK,"Jakie pola ma mieć","ask");expect(last.get_by_text("Zapisz źródła formularza z obliczeniami (ZIP)")).to_have_count(0)
   last=send(FIELDS,"Jak ma się nazywać wynik","fields");expect(last.get_by_text("Zapisz źródła formularza z obliczeniami (ZIP)")).to_have_count(0)
   last=send(FORMULA,"Obliczany wynik: Kwota = stawka razy dni","schema")
   raw=save(last,"Zapisz źródła formularza z obliczeniami (ZIP)","nativecomposeintent069-composeA-source.zip")
   assert app.source_spec(raw)==A and anchor()["build_state"]=="source_ready"
   last=send("ale możesz przygotować apk?","mogę spróbować lokalnej kompilacji" if ready else "nie powstał APK","info")
   assert anchor()["build_state"]=="source_ready";expect(last.get_by_text("Pobierz APK formularza z obliczeniami")).to_have_count(0)
   page.goto("about:blank");page.goto(url);expect(hist.last.get_by_text("Zapisz źródła formularza z obliczeniami (ZIP)")).to_be_visible()
   assert save(hist.last,"Zapisz źródła formularza z obliczeniami (ZIP)","nativecomposeintent069-reopened.zip")==raw
   last=send("Przygotuj APK","Zbudowałem testowo podpisany APK formularza z obliczeniami" if ready else "Źródła ZIP są gotowe","buildA")
   def check(last,fields,label):
    if ready:
     a=anchor();assert a["build_state"]=="apk_ready"
     archive=save(last,"Zapisz APK, źródła i raport (ZIP)","nativecomposeintent069-"+label+"-build.zip")
     apk=save(last,"Pobierz APK formularza z obliczeniami","nativecomposeintent069-"+label+".apk");assert apk==app.verified_apk(archive,a)
     with zipfile.ZipFile(io.BytesIO(apk)) as z:assert json.loads(z.read("assets/spec.json"))==fields
     return apk
    raw=save(last,"Zapisz źródła formularza z obliczeniami (ZIP)","nativecomposeintent069-"+label+"-source.zip");assert app.source_spec(raw)==fields;return raw
   first=check(last,A,"A")
   last=send(DIRECT,"Zbudowałem testowo podpisany APK formularza z obliczeniami" if ready else "Źródła ZIP są gotowe","buildB");second=check(last,B,"B");assert first!=second and app.package_for(A)!=app.package_for(B)
   send("Przetestuj ten program","nie test działania" if ready else "nie jest test uruchomienia","test")
   send("zainstaluj tę aplikację","Nie instaluję jej automatycznie","install")
   last=send("Zrób formularz z obliczeniami na Androida: Nazwa, PESEL; Kwota = stawka razy dni","Nie potwierdziłem bezpiecznego formularza z obliczeniami","hold");expect(last.get_by_text("Zapisz źródła formularza z obliczeniami (ZIP)")).to_have_count(0)
   expect(last.get_by_text("Pobierz APK formularza z obliczeniami")).to_have_count(0)
   expect(last.get_by_text("Zapisz APK, źródła i raport (ZIP)")).to_have_count(0)
   expect(hist.nth(hist.count()-2)).to_contain_text("[Pominięto prywatny zakres aplikacji]")
   assert anchor()=={"kind":"native_compose_plan069","mode":"create","fields":None,"implicit":[],"result":None,"formula":None,"info":False}
   last=send("Przygotuj APK","Jakie pola ma mieć","hold-build")
   expect(last.get_by_text("Pobierz APK formularza z obliczeniami")).to_have_count(0)
   expect(last.get_by_text("Zapisz źródła formularza z obliczeniami (ZIP)")).to_have_count(0)
   assert list(project.iterdir())==[sentinel] and sentinel.read_text()=="unchanged"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  proc.communicate(timeout=20);assert proc.returncode==0
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
print("PASS Windows actual natural user-defined composed form and clarification, "+("two real signed APKs exact calculated-form data" if ready else "two source-only archives")+"; no install or project write.")
