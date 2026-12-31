import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_bundle_body_fixture069 as f
class BundleBody(unittest.TestCase):
 def test_archive_bound_and_no_metadata_promotion(self):
  import research_bundle054,research_audit059
  url="https://example.com/archive"
  body=[f"Fikcyjny, rzeczywiście odczytany akapit testowy o silniku numer {i}." for i in range(10)]
  metadata="Niezweryfikowany nagłówek o silniku podaje nieprawdziwą wartość."
  row={"kind":"web","url":url,"excerpts":[metadata]+body,"citation_indexes":[1,2],"body_indexes":list(range(1,11))}
  saved=research_bundle054.saved_rows([row],"silnik")[0]
  self.assertEqual(research_audit059.quoted(saved),body[:2]);self.assertEqual(research_audit059.passages(saved),body[:8]);self.assertNotIn(metadata,saved["excerpts"])
  legacy=research_bundle054.saved_rows([{"kind":"web","url":url,"excerpts":[metadata]+body}],"silnik")[0]
  self.assertLessEqual(len(legacy["excerpts"]),2);self.assertEqual(research_audit059.quoted(legacy),[])
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   search,queries=f.searcher()
   with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=f.read) as r:
    state.action("chat_send",{"text":f.Q});state.action("chat_send",{"text":f.MORE})
    r1=state.action("chat_send",{"text":f.BUNDLE});self.assertEqual(r1["history"][-1]["sources"],f.URLS);self.assertIn(f.CONFLICT,r1["answer"])
    for q in (f.CERTAIN,f.REPORT):
     result=state.action("chat_send",{"text":q})
     if q==f.CERTAIN:self.assertIn(f.CONFLICT,result["answer"])
     else:
      raw=result["history"][-1]["research_report"]
      self.assertTrue(all(v in raw for v in f.NUM+f.URLS),raw);self.assertNotIn("99 kg",raw)
    self.assertEqual(queries,[f.QUERY]*2);self.assertEqual([x.args[0] for x in r.call_args_list],f.URLS)
   mem.db.close()
if __name__=="__main__":unittest.main()
