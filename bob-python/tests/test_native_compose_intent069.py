import os,tempfile,unittest,json,io,zipfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,native_composed_form069 as app,native_compose_intent069 as intent
from native_compose_intent_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class ComposeIntent(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"project.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def source(self,r,spec):
  row=r["history"][-1]["app_archive069"];self.assertEqual(row["app_type"],"compose");self.assertEqual(row["state"],"source_ready")
  raw=self.state.chat.download_app069(row["id"],False);self.assertEqual(app.source_spec(raw),spec);self.assertTrue(app.valid_archive(raw,self.state.chat.last_anchor()));return raw
 def create(self):
  r=self.send(ASK);self.assertIn(intent.ASK_FIELDS,r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
  r=self.send(FIELDS);self.assertIn(intent.ASK_FORMULA,r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
  return self.source(self.send(FORMULA),A)
 def test_36_natural_requests_and_exact_spec(self):
  for q,p,k,s in CASES:
   with self.subTest(q=q):
    g=intent.request(q,p);self.assertEqual(g.kind if g else None,k);self.assertEqual(g.spec if g else None,s)
 def test_actual_split_and_one_turn_sources_without_network(self):
  with patch.object(app,"build_archive",side_effect=AssertionError("not a build")),patch("research.run",side_effect=AssertionError("no network")):
   first=self.create()
   second=self.source(self.send("Zrób formularz na Androida z polami Nazwa, Liczba sztuk, Suma i oblicz Cena = suma przez liczba sztuk"),B)
   self.assertNotEqual(first,second);self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_pure_capability_persists_through_clarification_until_explicit_build(self):
  with patch.object(app,"toolchain_status",return_value=False),patch.object(app,"build_archive",side_effect=FileNotFoundError("no SDK")) as build:
   ask=self.send("Czy możesz zrobić formularz z obliczeniami na Androida?");self.assertIn(intent.ASK_FIELDS,ask["answer"])
   self.assertIn(intent.ASK_FORMULA,self.send(FIELDS)["answer"])
   r=self.send(FORMULA);self.assertIn(intent.INFO,r["answer"]);self.assertNotIn("app_archive069",r["history"][-1]);build.assert_not_called()
   self.assertIn(intent.INFO,self.send("Czy możesz przygotować źródła?")["answer"]);build.assert_not_called()
   result=self.send("Przygotuj APK");self.assertIn("nie powstał APK",result["answer"]);self.source(result,A);build.assert_called_once()
 def test_unknown_binding_corrected_without_repeating_fields(self):
  with patch.object(app,"build_archive",side_effect=FileNotFoundError("no SDK")) as build:
   self.send(ASK);self.send("Nazwa, Stawka tekst, Dni")
   r=self.send(FORMULA);self.assertIn(intent.BIND,r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
   self.assertIn(intent.BIND,self.send("Przygotuj APK")["answer"]);build.assert_not_called()
   # Explicitly typed text is never silently changed; correction is user text.
   r=self.send("Pola: Nazwa, Stawka liczba, Dni liczba");self.source(r,A);build.assert_called_once()
   r=self.send("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = cena razy dni")
   self.assertIn(intent.BIND,r["answer"]);self.source(self.send(FORMULA),A)
 def test_sensitive_fresh_goal_never_reattaches_prior_and_no_build(self):
  first=self.create();id=self.state.chat.history()[-1]["app_archive069"]["id"];q="Zrób formularz z obliczeniami na Androida: Nazwa, PESEL; Kwota = stawka razy dni"
  with patch.object(app,"source_archive",side_effect=AssertionError("no source")),patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   r=self.send(q);self.assertEqual(r["answer"],intent.HOLD);self.assertNotIn("app_archive069",r["history"][-1]);self.assertEqual(self.state.chat.last_anchor(),intent.plan("create"))
   self.assertNotIn(q,str(r["history"]));self.assertIn("[Pominięto prywatny zakres aplikacji]",str(r["history"]))
   self.assertIn(intent.ASK_FIELDS,self.send("Przygotuj APK")["answer"])
  self.assertEqual(self.state.chat.download_app069(id,False),first)
 def test_status_test_install_mixed_and_tamper(self):
  first=self.create()
  with patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   for q,e in (("Przetestuj ten program","nie jest test uruchomienia"),("zainstaluj tę aplikację","Nie instaluję jej automatycznie"),("Przygotuj apk i wyślij","Niczego teraz nie zbudowałem")):
    r=self.send(q);self.assertIn(e,r["answer"]);self.assertEqual(self.source(r,A),first)
   i=self.state.chat.history()[-1]["app_archive069"]["id"];self.mem.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",i));self.mem.db.commit()
   r=self.send("Przygotuj APK");self.assertIn("Nie potwierdziłem",r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
 def test_existing_ordinary_app_and_html_routes_preserved(self):
  for q,kind in (("Zrób formularz na Androida: Nazwa, Wynik (tekst), Cena: liczba","form"),("Zrób kalkulator na Androida: cena razy dni","calc"),("Zrób minutnik na Androida: Praca 5 min","timer"),("a możesz mi zrobić program do odczytu plików docx na Androidzie?","docx")):
   self.create();r=self.send(q);row=r["history"][-1]["app_archive069"];self.assertEqual(row.get("app_type","docx"),kind)
  self.create();self.send("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html");self.assertTrue((self.root/"test.html").is_file());self.assertEqual(self.state.chat.last_anchor()["kind"],"local_app064")
 def test_context_reset_does_not_authorize_saved_composition(self):
  self.create();i=self.state.chat.history()[-1]["app_archive069"]["id"];self.mem.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=?",(i,));self.mem.db.commit()
  with patch.object(app,"build_archive",side_effect=AssertionError("must not build reset")):
   r=self.send("Przygotuj APK");self.assertNotIn("app_archive069",r["history"][-1]);self.assertIn("Najpierw ustalmy",r["answer"])
 @unittest.skipUnless(app.toolchain_status(),"Actual local SDK/JDK required")
 def test_two_actual_signed_app_specs_exact_binary(self):
  self.create();a=self.send("Przygotuj APK");i=a["history"][-1]["app_archive069"]["id"];anchor=self.state.chat.last_anchor();apk=self.state.chat.download_app069(i,True);raw=self.state.chat.download_app069(i,False)
  self.assertEqual(app.verified_apk(raw,anchor),apk)
  with zipfile.ZipFile(io.BytesIO(apk)) as z:self.assertEqual(json.loads(z.read("assets/spec.json")),A)
  b=self.send(DIRECT);j=b["history"][-1]["app_archive069"]["id"];apk2=self.state.chat.download_app069(j,True)
  with zipfile.ZipFile(io.BytesIO(apk2)) as z:self.assertEqual(json.loads(z.read("assets/spec.json")),B)
  self.assertNotEqual(apk2,apk);self.assertEqual(self.state.chat.download_app069(i,True),apk)
if __name__=="__main__":unittest.main()
