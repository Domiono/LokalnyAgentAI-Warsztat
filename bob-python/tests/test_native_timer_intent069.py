import os,tempfile,unittest,json,io,zipfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,native_timer069 as app,native_timer_intent069 as intent
from native_timer_intent_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class TimerIntent(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"project.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def source(self,r,f):
  row=r["history"][-1]["app_archive069"];self.assertEqual(row["app_type"],"timer");self.assertEqual(row["state"],"source_ready")
  raw=self.state.chat.download_app069(row["id"],False);self.assertEqual(app.source_presets(raw),f);self.assertTrue(app.valid_archive(raw,self.state.chat.last_anchor()));return raw
 def create(self):
  r=self.send(ASK);self.assertIn(intent.ASK,r["answer"]);self.assertNotIn("app_archive069",r["history"][-1]);return self.source(self.send(PRESETS),A)
 def test_42_natural_requests(self):
  for q,p,w in CASES:self.assertEqual(intent.request(q,p),w,q)
 def test_actual_new_sources_and_no_network(self):
  with patch.object(app,"build_archive",side_effect=AssertionError("not a build")),patch("research.run",side_effect=AssertionError("no network")):
   first=self.create()
   second=self.source(self.send("Zrób stoper na Androida"),[])
   self.assertNotEqual(first,second);self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_pure_capability_then_explicit_build_unavailable(self):
  with patch.object(app,"toolchain_status",return_value=False),patch.object(app,"build_archive",side_effect=FileNotFoundError("no SDK")) as build:
   ask=self.send("Czy możesz zrobić minutnik na Androida: "+PRESETS+"?");self.assertIn(intent.INFO,ask["answer"]);self.assertNotIn("app_archive069",ask["history"][-1]);build.assert_not_called()
   self.assertIn(intent.INFO,self.send("ale możesz przygotować apk?")["answer"]);build.assert_not_called()
   result=self.send("Przygotuj APK");self.assertIn("nie powstał APK",result["answer"]);self.source(result,A)
 def test_next_fresh_sensitive_goal_never_reuses_previous(self):
  first=self.create();id=self.state.chat.history()[-1]["app_archive069"]["id"];q="Zrób minutnik na Androida: PESEL 3 min"
  with patch.object(app,"source_archive",side_effect=AssertionError("no new source")),patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   r=self.send(q);self.assertEqual(r["answer"],intent.HOLD);self.assertNotIn("app_archive069",r["history"][-1]);self.assertEqual(self.state.chat.last_anchor(),intent.plan("create"))
   self.assertNotIn(q,str(r["history"]));self.assertIn("[Pominięto prywatny zakres aplikacji]",str(r["history"]))
   self.assertIn(intent.ASK,self.send("Przygotuj APK")["answer"])
  self.assertEqual(self.state.chat.download_app069(id,False),first)
 def test_actual_status_install_test_mixed_and_tamper(self):
  first=self.create()
  with patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   for q,e in (("Przetestuj ten program","nie jest test uruchomienia"),("zainstaluj tę aplikację","Nie instaluję jej automatycznie"),("Przygotuj apk i wyślij","Niczego teraz nie zbudowałem")):
    r=self.send(q);self.assertIn(e,r["answer"]);self.assertEqual(self.source(r,A),first)
   i=self.state.chat.history()[-1]["app_archive069"]["id"]
   self.mem.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",i));self.mem.db.commit()
   r=self.send("Przygotuj APK");self.assertIn("Nie potwierdziłem",r["answer"]);self.assertNotIn("app_archive069",r["history"][-1])
 def test_other_app_and_html_routes_preserved(self):
  self.create()
  r=self.send("Zrób formularz na Androida: Nazwa, Kwota");self.assertEqual(r["history"][-1]["app_archive069"]["app_type"],"form")
  self.create()
  calc=self.send("Zrób kalkulator na Androida: cena razy dni");self.assertEqual(calc["history"][-1]["app_archive069"]["app_type"],"calc")
  self.create()
  self.send("Zrób kalkulator HTML: cena * dni; zapisz jako test.html");self.assertTrue((self.root/"test.html").is_file());self.assertEqual(self.state.chat.last_anchor()["kind"],"local_app064")
  self.create()
  self.send("a możesz mi zrobić program do odczytu plików docx na Androidzie?");self.assertEqual(self.state.chat.last_anchor()["kind"],"docx_program069")
 @unittest.skipUnless(app.toolchain_status(),"Actual local SDK/JDK required")
 def test_actual_two_presets_signed_apk(self):
  self.create();a=self.send("Przygotuj APK");i=a["history"][-1]["app_archive069"]["id"];anchor=self.state.chat.last_anchor();apk=self.state.chat.download_app069(i,True);raw=self.state.chat.download_app069(i,False)
  self.assertEqual(apk,app.verified_apk(raw,anchor))
  with zipfile.ZipFile(io.BytesIO(apk)) as z:self.assertEqual(json.loads(z.read("assets/spec.json")),A)
  b=self.send(DIRECT);j=b["history"][-1]["app_archive069"]["id"];apk2=self.state.chat.download_app069(j,True)
  with zipfile.ZipFile(io.BytesIO(apk2)) as z:self.assertEqual(json.loads(z.read("assets/spec.json")),B)
  self.assertNotEqual(apk2,apk);self.assertEqual(self.state.chat.download_app069(i,True),apk)
if __name__=="__main__":unittest.main()
