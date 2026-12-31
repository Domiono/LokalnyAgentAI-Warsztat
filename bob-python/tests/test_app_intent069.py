import os,tempfile,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,app_intent069 as intent,docx_program069 as doc
from app_intent_fixture069 import CASES,FIRST,ASK,BUILD
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class TestAppIntent069(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"source.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def archive(self,reply,state="source_ready"):
  row=reply["history"][-1]
  self.assertNotIn("media_id",row);self.assertEqual(row["app_archive069"]["state"],state)
  i=row["app_archive069"]["id"];raw=self.state.chat.download_app069(i,False)
  self.assertTrue(doc.valid_archive(raw,self.state.chat.last_anchor()));return raw,i
 def test_natural_paraphrases_and_holds(self):
  for q,p,expected in CASES:
   self.assertEqual(intent.classify(q,p),expected,q)
 def test_exact_user_screenshot_source_and_build_status_no_action(self):
  with patch.object(doc,"toolchain_status",return_value=True),patch.object(doc,"build_archive",side_effect=AssertionError("capability must not build")),patch("research.run",side_effect=AssertionError("no network")):
   src=self.send(FIRST);raw,last=self.archive(src);self.assertEqual(raw,doc.source_archive())
   ask=self.send(ASK);self.assertIn("mogę spróbować zbudować APK po poleceniu",ask["answer"])
   self.assertEqual(self.archive(ask)[0],raw)
   with self.assertRaises(ValueError):self.state.chat.download_app069(last,True)
   self.assertEqual(self.send("Przetestuj ten program")["answer"],intent.SOURCE_TEST)
   self.assertEqual(self.send("zainstaluj tę aplikację")["answer"],intent.SOURCE_INSTALL)
   self.assertEqual(self.send("przygotuj apk i wyślij")["answer"],intent.HOLD)
   self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_pure_capability_then_explicit_build_no_source_before_choice(self):
  with patch.object(doc,"toolchain_status",return_value=False),patch.object(doc,"toolchain",return_value=None):
   info=self.send("Czy możesz zrobić program do czytania plików DOCX na Androida?")
   self.assertEqual(self.state.chat.last_anchor(),intent.PLAN);self.assertNotIn("app_archive069",info["history"][-1])
   ask=self.send(ASK);self.assertEqual(self.state.chat.last_anchor(),intent.PLAN);self.assertNotIn("app_archive069",ask["history"][-1])
   reply=self.send(BUILD);self.assertIn("Źródła ZIP są gotowe",reply["answer"]);self.assertEqual(self.archive(reply)[0],doc.source_archive())
 def test_explicit_build_adapter_and_same_anchor_without_toolchain(self):
  with patch.object(doc,"toolchain_status",return_value=False),patch.object(doc,"toolchain",return_value=None):
   first=self.send(FIRST);raw,_=self.archive(first)
   got=self.send(BUILD);self.assertIn("nie potwierdziłem kompletnego",got["answer"]);self.assertEqual(self.archive(got)[0],raw)
   self.assertEqual(self.sentinel.read_text(),"unchanged")
 def test_tampered_prior_no_build_or_delivery(self):
  first=self.send(FIRST);raw,i=self.archive(first)
  self.mem.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",i));self.mem.db.commit()
  with patch.object(doc,"build_archive",side_effect=AssertionError("no build")):
   out=self.send(BUILD);self.assertIn("Nie potwierdziłem",out["answer"]);self.assertNotIn("app_archive069",out["history"][-1])
  with self.assertRaises(ValueError):self.state.chat.download_app069(i,False)
  self.assertEqual(out["history"][-2]["content"],BUILD)
 def test_reset_hides_binary_and_scope(self):
  first=self.send(FIRST);_,i=self.archive(first)
  self.mem.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=?",(i,));self.mem.db.commit()
  # A reset row itself must not authorize old context even if the anchor remains.
  self.assertFalse(any("app_archive069" in r for r in self.state.chat.history()))
  with self.assertRaises(ValueError):self.state.chat.download_app069(i,False)
  with patch.object(doc,"build_archive",side_effect=AssertionError("reset blocks previous build")):
   reply=self.send(BUILD);self.assertEqual(reply["answer"],intent.MISSING);self.assertNotIn("app_archive069",reply["history"][-1])
 def test_unrelated_archive_only_not_persisted(self):
  import base64
  r=self.state.chat.result("unrelated",anchor={"kind":"local_chat_history"},model_archive=base64.b64encode(doc.source_archive()).decode())
  self.assertFalse(r["history"][-1].get("has_archive",False))
 @unittest.skipUnless(doc.toolchain_status(),"Check with locally installed SDK/JDK for real build")
 def test_actual_sdk_build_and_direct_apk_download_no_rebuild(self):
  reply=self.send(FIRST);self.archive(reply)
  self.send(ASK)
  built=self.send(BUILD);self.assertIn("Zbudowałem testowo podpisany APK",built["answer"])
  raw,i=self.archive(built,"apk_ready");apk=self.state.chat.download_app069(i,True)
  self.assertEqual(apk,doc.verified_apk(raw,self.state.chat.last_anchor()))
  with patch.object(doc,"build_archive",side_effect=AssertionError("already built: no replay")):
   again=self.send(BUILD);self.assertEqual(self.archive(again,"apk_ready")[0],raw)
  self.assertEqual(self.sentinel.read_text(),"unchanged")
if __name__=="__main__":unittest.main()
