import os,tempfile,unittest,base64,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,docx_transfer069 as t,docx_program069 as doc
from docx_transfer_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class TransferTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"project.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def pick(self,r,raw,epoch=None):
  id=r["history"][-1]["docx_import069"]["id"];return self.state.action("chat_docx_import069",{"id":id,"data":base64.b64encode(raw).decode(),"turn_epoch068":self.state.chat.browser_epoch068 if epoch is None else epoch})
 def source(self,r):
  row=r["history"][-1]["app_archive069"];self.assertEqual(row["state"],"source_ready")
  raw=self.state.chat.download_app069(row["id"],False);self.assertEqual(raw,doc.source_archive());return raw
 def create(self):
  out=self.send("a możesz mi zrobić program do odczytu plików docx na Androidzie?");self.source(out)
 def test_20_natural_requests_and_mixed_guard(self):
  for q,p,w in CASES:self.assertEqual(t.request(q,p),w,q)
 def test_transfer_guidance_and_preserved_exact_source(self):
  self.create()
  with patch.object(doc,"build_archive",side_effect=AssertionError("no build")):
   out=self.send(TRANSFER)
  self.assertIn("Wczytaj ZIP czytnika DOCX z telefonu",out["answer"]);self.source(out)
  self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_windows_import_local_file_no_build_and_wrong_bytes_held(self):
  r=self.send(IMPORT);self.assertIn("Wybierz zapisany ZIP",r["answer"])
  wrong=doc.source_archive()+b"UNRELATED_SENTINEL"
  with patch.object(doc,"build_archive",side_effect=AssertionError("no build")):
   bad=self.pick(r,wrong);self.assertIn("Nie potwierdziłem identycznych",bad["answer"]);self.assertNotIn("app_archive069",bad["history"][-1])
   out=self.pick(bad,doc.source_archive());self.assertIn("Wczytałem i potwierdziłem",out["answer"]);self.source(out)
  self.assertNotIn("UNRELATED_SENTINEL"," ".join(x["content"] for x in self.state.chat.history()))
  self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_stale_picker_epoch_and_wrong_id_do_not_compile(self):
  r=self.send(IMPORT_BUILD);epoch=self.state.chat.browser_epoch068
  self.send("Jak masz na imię?")
  with patch.object(doc,"build_archive",side_effect=AssertionError("stale must not build")):
   with self.assertRaises(ValueError):self.pick(r,doc.source_archive(),epoch)
   with self.assertRaises(ValueError):self.pick(r,doc.source_archive())
  self.assertNotIn("app_archive069",self.state.chat.history()[-1])
 def test_explicit_import_build_checks_exact_source_before_adapter(self):
  r=self.send(IMPORT_BUILD)
  with patch.object(doc,"toolchain",return_value=None),patch.object(doc,"build_archive",side_effect=FileNotFoundError("no SDK")) as build:
   bad=self.pick(r,b"not the source");build.assert_not_called();self.assertIn("Nie potwierdziłem",bad["answer"])
   out=self.pick(bad,doc.source_archive());build.assert_called_once();self.assertIn("Źródła ZIP są gotowe",out["answer"]);self.source(out)
 @unittest.skipUnless(doc.toolchain_status(),"Local SDK/JDK required for actual cross-device import build")
 def test_actual_sdk_compiles_imported_exact_source(self):
  r=self.send(IMPORT_BUILD);out=self.pick(r,doc.source_archive())
  self.assertIn("Zbudowałem testowo podpisany APK",out["answer"]);row=out["history"][-1]["app_archive069"];self.assertEqual(row["state"],"apk_ready")
  apk=self.state.chat.download_app069(row["id"],True);raw=self.state.chat.download_app069(row["id"],False)
  self.assertEqual(apk,doc.verified_apk(raw,self.state.chat.last_anchor()))
  self.assertEqual(self.sentinel.read_text(),"unchanged")
 def test_remote_get_only_default_registration_exact_sha_or_hold(self):
  expected={"wrong":t.NO_REPO,"private":t.NO_REPO,"became_private":t.NO_REPO,"missing":t.NOT_REGISTERED,"wrong_workflow":t.NOT_REGISTERED,"changed_default":t.NOT_REGISTERED,"changed_crlf_default":t.NOT_REGISTERED,"changed_dev":t.UNVERIFIED,"ready":t.READY_HOLD}
  for mode,want in expected.items():
   r=FakeRepo(mode);self.assertEqual(t.readiness(r),want,mode)
   if mode in ("wrong","private"):self.assertFalse(r.calls)
   else:self.assertFalse(any(k not in ("GET","HEAD") for k,_ in r.calls))
   if mode=="ready":self.assertEqual(r.calls,[("GET",""),("GET","/actions/workflows/bob-docx-workshop069.yml"),("HEAD","main"),("GET","/contents/"+t.WORKFLOW+"?ref="+DEFAULT_SHA),("HEAD",t.REF),("GET","/contents/"+t.WORKFLOW+"?ref="+DEV_SHA)])
 def test_remote_explicit_approval_status_no_dispatch_or_creative_mutation(self):
  self.create();self.state.repo=FakeRepo("missing")
  for q in (REMOTE,APPROVE):
   result=self.send(q);self.assertIn(t.NOT_REGISTERED,result["answer"]);self.source(result)
  before=list(self.state.repo.calls);result=self.send(STATUS);self.assertEqual(result["answer"],t.NO_RUN);self.assertEqual(before,self.state.repo.calls);self.source(result)
  out=self.send("Przygotuj APK przez GitHuba i wyślij");self.assertEqual(out["answer"],t.MIXED);self.assertEqual(before,self.state.repo.calls)
  self.assertIsNone(self.state.chat.flow)
 def test_no_scope_and_mixed_import_never_open_picker_or_build(self):
  with patch.object(doc,"build_archive",side_effect=AssertionError("no build")):
   out=self.send("Wczytaj ZIP czytnika DOCX z telefonu i wyślij")
  self.assertEqual(out["answer"],t.MIXED);self.assertNotIn("docx_import069",out["history"][-1])
if __name__=="__main__":unittest.main()
