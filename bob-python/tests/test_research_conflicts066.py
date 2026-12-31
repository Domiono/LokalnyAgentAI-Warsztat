import unittest,tempfile
from unittest.mock import patch
from research_conflicts_fixture066 import *
import research_conflicts066 as c,research_export054,research,web_search
class Conflicts066(unittest.TestCase):
 def test_literal_and_genitive_negation(self):
  spec=c.request(Q);self.assertEqual(spec,(CLAIM,2));self.assertEqual(c.request(Q_ASCII),('Silnik Gamma obsluguje format XYZ',2))
  self.assertEqual(c.polarity(BODY[0],*spec),'yes');self.assertEqual(c.polarity(BODY[1],*spec),'no')
  for bad in (BODY[2],'Silnik Gamma nie obsługuje formatów XYZ.','Silnik Gamma nie obsługuje formatu XYZ..','Silnik Gamma nie obsługuje formatu ABC.','Ktoś napisał: Silnik Gamma obsługuje format XYZ.','Silnik Gamma nie zawsze obsługuje formatu XYZ.'):
   self.assertIsNone(c.polarity(bad,*spec),bad)
  self.assertEqual(c.request('Czy te źródła potwierdzają, że mój projekt działa normalnie?'),())
  self.assertIsNone(c.request('Czy źródła są niezależne?'))
 def anchor(self):
  text,links,rows=research.run(Q0,QUERY,search=search,reader=read,prefer_full=True)
  return {'kind':'research','sources':links,'read_sources':rows,'research_bundle':True}
 def test_all_current_sources_and_provenance(self):
  a=self.anchor();text,kept=c.run(a,c.request(Q));self.assertIn(EXPECTED,text);self.assertIn(COUNTS,text);self.assertEqual(kept['sources'],URLS);self.assertEqual(kept['read_sources'],a['read_sources']);self.assertNotIn('UNVERIFIED',text)
  for i,url in enumerate(URLS,1):self.assertIn('[S%d] %s'%(i,url),text);self.assertIn('2026-03-0'+str(i)+' (deklaracja strony)',text)
  report=research_export054.report(kept);self.assertIn(EXPECTED,report);self.assertIn(BODY[1],report);self.assertNotIn('Zapisz lokalny raport',report)
 def test_invalid_missing_and_internal_conflict(self):
  a=self.anchor();self.assertEqual(c.run(None,c.request(Q))[1],None)
  self.assertEqual(c.run({**a,'sources':URLS[::-1]},c.request(Q))[1],None)
  # Metadata/title and legacy without indexed evidence must not fabricate a declaration.
  a['read_sources'][0]['citation_indexes']=[];a['read_sources'][1]['excerpts']=[BODY[0],BODY[1]];a['read_sources'][1]['citation_indexes']=[0,1];a['read_sources'][1].pop('body_indexes',None)
  text,_=c.run(a,c.request(Q));self.assertIn('wewnętrznie sprzeczne 1',text);self.assertIn('zgodne 0, przeciwne 0',text);self.assertIn('nierozstrzygające 2',text)
 def test_actual_dispatch_and_artifact(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(':memory:');state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,'search',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
    state.action('chat_send',{'text':Q0});result=state.action('chat_send',{'text':Q});self.assertIn(EXPECTED,result['answer']);self.assertEqual(result['history'][-1]['sources'],URLS);self.assertIn(COUNTS,result['history'][-1]['research_report']);self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,3)
   mem.db.close()
