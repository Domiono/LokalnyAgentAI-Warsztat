import os,tempfile,unittest,io,zipfile,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,native_form069 as app,native_form_revision069 as rev
from native_form_revision_fixture069 import *
from native_form_intent_fixture069 import ASK,FIELDS
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class RevisionTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.sentinel=self.root/"project.txt";self.sentinel.write_text("unchanged",encoding="utf-8")
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def source(self,r,fields):
  row=r["history"][-1]["app_archive069"];self.assertEqual(row["app_type"],"form");self.assertEqual(row["state"],"source_ready")
  raw=self.state.chat.download_app069(row["id"],False);self.assertEqual(app.source_fields(raw),fields);return raw,row["id"]
 def create(self):
  self.send(ASK);return self.source(self.send(FIELDS),A)
 def test_19_natural_scope_cases(self):
  for q,p,w in CASES:self.assertEqual(rev.request(q,p),w,q)
 def test_four_actual_revisions_preserve_previous_sources(self):
  prior,old_id=self.create();all_old=[(old_id,prior)]
  with patch.object(app,"build_archive",side_effect=AssertionError("no automatic build")),patch("research.run",side_effect=AssertionError("no network")):
   for q,fields in ((ADD,ADDED),(RENAME,RENAMED),(REMOVE,REMOVED),(TYPE,TYPED)):
    out=self.send(q);self.assertIn("Przygotowałem nową wersję źródeł",out["answer"]);self.assertIn("Nie przenosi automatycznie zapisanych wpisów",out["answer"])
    raw,i=self.source(out,fields);self.assertNotEqual(raw,all_old[-1][1]);all_old.append((i,raw))
    with self.assertRaises(ValueError):self.state.chat.download_app069(i,True)
   for i,raw in all_old:self.assertEqual(self.state.chat.download_app069(i,False),raw)
  self.assertEqual(list(self.root.iterdir()),[self.sentinel])
 def test_exact_name_disambiguation_using_actual_schema(self):
  fields=[{"label":"Cena","type":"liczba"},{"label":"Cena na dobę","type":"liczba"}]
  with self.assertRaises(ValueError):rev.apply(fields,rev.request("Zmień nazwę pola Cena na dobę na Stawka",P))
  new,_=rev.apply(fields,rev.request("Zmień nazwę pola „Cena na dobę” na Stawka",P));self.assertEqual(new,[fields[0],{"label":"Stawka","type":"liczba"}])
  exact,_=rev.apply(fields[1:],rev.request("Zmień nazwę pola Cena na dobę na Stawka",P));self.assertEqual(exact,[{"label":"Stawka","type":"liczba"}])
 def test_noop_mixed_duplicate_unknown_and_sensitive_preserve_exact(self):
  old,_=self.create()
  with patch.object(app,"source_archive",side_effect=AssertionError("invalid/nochange not regenerate")),patch.object(app,"build_archive",side_effect=AssertionError("no build")):
   for q,e in (("Ustaw pole Kwota na liczbowe",rev.UNCHANGED),("Dodaj pole Kwota",rev.HOLD),("Usuń pole Data",rev.HOLD),("Dodaj pole PESEL",rev.HOLD),("Dodaj pole Uwagi i zbuduj APK",rev.HOLD),("Zmień pole Kwota na Koszt",rev.HOLD)):
    r=self.send(q);self.assertIn(e,r["answer"]);self.assertEqual(self.source(r,A)[0],old)
 def test_last_field_and_maximum_guard(self):
  only=[{"label":"Nazwa","type":"tekst"}]
  with self.assertRaises(ValueError):rev.apply(only,("remove","Nazwa"))
  fields=[{"label":"Pole "+str(i),"type":"tekst"}for i in range(8)]
  with self.assertRaises(ValueError):rev.apply(fields,("add","Telefon"))
 def test_corrupt_previous_and_reset_prevents_revision(self):
  _,i=self.create();self.mem.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",i));self.mem.db.commit()
  with patch.object(app,"source_archive",side_effect=AssertionError("no source")):
   r=self.send(ADD);self.assertEqual(r["answer"],rev.BAD_SOURCE);self.assertNotIn("app_archive069",r["history"][-1])
  _,i=self.create();self.mem.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=?",(i,));self.mem.db.commit()
  with patch.object(app,"source_archive",side_effect=AssertionError("reset no source")):
   r=self.send(ADD);self.assertNotIn("app_archive069",r["history"][-1])
 def test_existing_html_revision_unchanged(self):
  self.send("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html")
  r=self.send("Dodaj pole Kwota (liczba)")
  self.assertEqual(self.state.chat.last_anchor()["kind"],"local_app064");self.assertNotIn("app_archive069",r["history"][-1])
  self.assertTrue((self.root/"test.html").is_file());self.assertTrue((self.root/"test-v2.html").is_file())
 @unittest.skipUnless(app.toolchain_status(),"Actual local SDK/JDK required")
 def test_actual_built_form_revision_prepares_only_new_source_old_apk_intact(self):
  self.create();built=self.send("Przygotuj APK");i=built["history"][-1]["app_archive069"]["id"];old_apk=self.state.chat.download_app069(i,True);old_zip=self.state.chat.download_app069(i,False)
  with patch.object(app,"build_archive",side_effect=AssertionError("revision must not build")):
   revised=self.send(ADD);raw,new_id=self.source(revised,ADDED);self.assertIn("nie skompilowałem",revised["answer"]);self.assertEqual(self.state.chat.download_app069(i,True),old_apk);self.assertEqual(self.state.chat.download_app069(i,False),old_zip)
   with self.assertRaises(ValueError):self.state.chat.download_app069(new_id,True)
  new=self.send("Przygotuj APK");j=new["history"][-1]["app_archive069"]["id"];new_apk=self.state.chat.download_app069(j,True)
  with zipfile.ZipFile(io.BytesIO(new_apk)) as z:self.assertEqual(json.loads(z.read("assets/fields.json")),ADDED)
  self.assertNotEqual(new_apk,old_apk);self.assertEqual(self.state.chat.download_app069(i,True),old_apk)
if __name__=="__main__":unittest.main()
