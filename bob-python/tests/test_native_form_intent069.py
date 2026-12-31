import os,tempfile,unittest,json,io,zipfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,native_form069 as app,native_form_intent069 as intent
from native_form_intent_fixture069 import A,B,C,ASK,FIELDS,DIRECT,CASES
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class IntentTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"project.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def source(self,r,fields):
  row=r["history"][-1]["app_archive069"];self.assertEqual(row["app_type"],"form");self.assertEqual(row["state"],"source_ready")
  raw=self.state.chat.download_app069(row["id"],False);self.assertEqual(app.source_fields(raw),fields);self.assertTrue(app.valid_archive(raw,self.state.chat.last_anchor()));return raw
 def create(self):
  self.assertIn("Jakie pola",self.send(ASK)["answer"]);return self.source(self.send(FIELDS),A)
 def test_33_natural_typed_requests_and_ambiguity(self):
  for q,p,w in CASES:self.assertEqual(intent.request(q,p),w,q)
 def test_pending_field_clarification_real_sources_and_explicit_type_inference(self):
  with patch.object(app,"build_archive",side_effect=AssertionError("not a build")),patch("research.run",side_effect=AssertionError("no network")):
   ask=self.send(ASK);self.assertNotIn("app_archive069",ask["history"][-1])
   got=self.send(FIELDS);self.assertIn("Kwota (liczba)",got["answer"]);self.assertIn("Data zakupu (data)",got["answer"]);self.source(got,A)
   other=self.send("Zrób formularz z polami Imię i nazwisko, Liczba dni, Termin zwrotu, Uwagi na Androida");raw2=self.source(other,C)
   self.assertNotEqual(app.package_for(A),app.package_for(C));self.assertNotEqual(raw2,app.source_archive(A))
   self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_pure_capability_no_creation_then_explicit_build(self):
  with patch.object(app,"toolchain_status",return_value=False),patch.object(app,"build_archive",side_effect=FileNotFoundError("no SDK")) as build:
   ask=self.send("Czy możesz zrobić formularz wydatków na Androida: Nazwa, Kwota, Data zakupu?")
   self.assertIn("Nie uruchomiłem",ask["answer"]);self.assertNotIn("app_archive069",ask["history"][-1]);build.assert_not_called()
   self.assertIn("Nie uruchomiłem",self.send("ale możesz przygotować apk?")["answer"]);build.assert_not_called()
   out=self.send("Przygotuj APK");self.assertIn("APK",out["answer"]);build.assert_called_once();self.source(out,A)
 def test_source_ready_status_test_install_hold_exact_anchor(self):
  raw=self.create()
  with patch.object(app,"toolchain_status",return_value=True),patch.object(app,"build_archive",side_effect=AssertionError("status is not build")):
   r=self.send("ale możesz przygotować apk?");self.assertIn("mogę spróbować lokalnej kompilacji",r["answer"]);self.assertEqual(self.source(r,A),raw)
   for q,e in (("Przetestuj ten program","nie jest test uruchomienia"),("zainstaluj tę aplikację","Nie instaluję jej automatycznie"),("Przygotuj apk i wyślij","Niczego teraz nie zbudowałem")):
    r=self.send(q);self.assertIn(e,r["answer"]);self.assertEqual(self.source(r,A),raw)
 def test_new_form_hold_after_verified_old_form_never_reattaches_old_archive(self):
  raw=self.create();old_id=self.state.chat.history()[-1]["app_archive069"]["id"]
  q="Zrób formularz na Androida: Nazwa, PESEL"
  with patch.object(app,"source_archive",side_effect=AssertionError("no new source")),patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   result=self.send(q);self.assertEqual(result["answer"],intent.FIELDS_HOLD)
   self.assertNotIn("app_archive069",result["history"][-1])
   self.assertEqual(self.state.chat.last_anchor(),intent.plan("create"))
   self.assertNotIn(q,str(result["history"]));self.assertIn("[Pominięto prywatny zakres aplikacji]",str(result["history"]))
   self.assertIn("Jakie pola",self.send("Przygotuj APK")["answer"])
  self.assertEqual(self.state.chat.download_app069(old_id,False),raw)
 def test_new_form_question_after_verified_old_form_never_returns_old_schema(self):
  raw=self.create();old_id=self.state.chat.history()[-1]["app_archive069"]["id"]
  with patch.object(app,"source_archive",side_effect=AssertionError("not a create")),patch.object(app,"build_archive",side_effect=AssertionError("not a build")):
   q="Czy możesz zrobić formularz wydatków na Androida: Kategoria, Koszt, Termin?"
   result=self.send(q);self.assertIn("Nie uruchomiłem",result["answer"])
   self.assertNotIn("app_archive069",result["history"][-1]);self.assertEqual(self.state.chat.last_anchor(),intent.plan("create",B))
  self.assertEqual(self.state.chat.download_app069(old_id,False),raw)
 def test_wrong_schema_and_tampered_prior_no_build(self):
  with patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   ask=self.send("Zrób formularz na Androida: Nazwa, PESEL");self.assertIn(intent.FIELDS_HOLD,ask["answer"]);self.assertNotIn("app_archive069",ask["history"][-1])
   self.create();a=self.state.chat.last_anchor();i=self.state.chat.history()[-1]["app_archive069"]["id"]
   self.mem.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",i));self.mem.db.commit()
   r=self.send("Przygotuj APK");self.assertIn("Nie potwierdziłem",r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
   with self.assertRaises(ValueError):self.state.chat.download_app069(i,False)
 def test_docx_and_html_legacy_routes_are_distinct(self):
  old=self.send("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html");self.assertEqual(self.state.chat.last_anchor()["kind"],"local_app064");self.assertTrue((self.root/"test.html").is_file())
  self.create()
  r=self.send("a możesz mi zrobić program do odczytu plików docx na Androidzie?");self.assertEqual(self.state.chat.last_anchor()["kind"],"docx_program069");self.assertNotIn("app_type",r["history"][-1]["app_archive069"])
 def test_context_reset_does_not_authorize_saved_form(self):
  self.create();i=self.state.chat.history()[-1]["app_archive069"]["id"];self.mem.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=?",(i,));self.mem.db.commit()
  with patch.object(app,"build_archive",side_effect=AssertionError("must not build reset form")):
   result=self.send("Przygotuj APK");self.assertNotIn("app_archive069",result["history"][-1]);self.assertIn("Najpierw ustalmy",result["answer"])
 @unittest.skipUnless(app.toolchain_status(),"Actual local SDK/JDK required")
 def test_actual_two_user_form_schemas_signed_apks_and_no_rebuild(self):
  self.create();r=self.send("Przygotuj APK");self.assertIn("Zbudowałem testowo podpisany APK formularza",r["answer"])
  i=r["history"][-1]["app_archive069"]["id"];a=self.state.chat.last_anchor()
  raw=self.state.chat.download_app069(i,False);apk=self.state.chat.download_app069(i,True)
  self.assertEqual(apk,app.verified_apk(raw,a))
  with zipfile.ZipFile(io.BytesIO(apk)) as z:self.assertEqual(json.loads(z.read("assets/fields.json")),A)
  with patch.object(app,"build_archive",side_effect=AssertionError("no repeat")):
   again=self.send("Przygotuj APK");self.assertEqual(self.state.chat.last_anchor(),a);self.assertIn("Nie kompilowałem ponownie",again["answer"])
  b=self.send(DIRECT);j=b["history"][-1]["app_archive069"]["id"];apk2=self.state.chat.download_app069(j,True)
  with zipfile.ZipFile(io.BytesIO(apk2)) as z:self.assertEqual(json.loads(z.read("assets/fields.json")),B)
  self.assertNotEqual(apk2,apk);self.assertNotEqual(app.package_for(A),app.package_for(B));self.assertEqual(list(self.root.iterdir()),[self.sentinel])
if __name__=="__main__":unittest.main()
