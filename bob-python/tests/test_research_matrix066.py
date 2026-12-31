import unittest,tempfile
from unittest.mock import patch
from research_matrix_fixture066 import *
import research_matrix066 as m,web_search,research_audit059
class Matrix066(unittest.TestCase):
 def test_policy(self):
  for t in (Q,Q_NATURAL,'Inkscape i Krita pod kątem licencji oraz eksportu SVG'):
   self.assertEqual(m.request(t),('Inkscape','Krita','licencji','eksportu SVG'))
  self.assertEqual(m.request('Czym różnią się Inkscape i Krita?'),('Inkscape','Krita'))
  self.assertEqual(m.request('Czym różni się mój projekt od Krita?'),())
  self.assertEqual(m.request('Czym różnią się Inkscape i Krita i Blender?'),())
  self.assertIsNone(m.request('Porównaj w internecie Inkscape i Krita pod kątem licencji oraz ceny'))
  self.assertIsNone(m.request('Porównaj źródła pod kątem cennika'))
  self.assertIsNone(m.request('Napisz bajkę'))
  for query in ('Porównaj publiczne wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI','Porównaj wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI','Porównaj publiczne wydania pakietu DemoLib 1.0.0 i 2.0.0 pod kątem Pythona','Porównaj modele A i B'):
   self.assertIsNone(m.request(query),query)
  self.assertIsNone(m.request('Napisz opis Inkscape i Krita pod kątem licencji'))
  self.assertEqual(m.request('Porównaj plik A i plik B pod kątem rozmiaru'),())
 def test_existing_package_route_preserved(self):
  import gui,pypi_compat063
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:');state=gui.State(Workspace(d),mem,NoModel())
   q='Porównaj wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI'
   with patch.object(pypi_compat063,'read',return_value=('>=3.9',1)) as r,patch.object(web_search,'search',side_effect=AssertionError('unexpected broad search')):
    result=state.action('chat_send',{'text':q});self.assertIn('potwierdzone wydania 2/2',result['answer']);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_actual_matrix(self):
  events=[]
  with patch.object(web_search,'search',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
   text,a=m.run(m.request(Q_NATURAL),preview=events.append)
   self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   self.assertIn(EXPECTED,text);self.assertEqual(a['sources'],URLS);self.assertNotIn('UNVERIFIED',text)
   self.assertEqual([x['source'] for x in a['natural_matrix066']],[1,1,1,2]);self.assertEqual(len(research_audit059.quoted(a['read_sources'][0])),3);self.assertEqual(len(events),2);self.assertIn('Wspólne numery S',text)
 def test_missing_and_private(self):
  def r(u):
   if u==URLS[-1]:return public_web.extract(b'<title>Krita eksport SVG</title><p>Unrelated material in this fixture, not a supporting claim.</p>',u)
   return read(u)
  with patch.object(web_search,'search',side_effect=search),patch.object(public_web,'read_url',side_effect=r):
   text,a=m.run(m.request(Q));self.assertIn('3/4',text);self.assertIn('Krita: brak pasującego odczytu',text);self.assertEqual(a['sources'],URLS[:1]);self.assertEqual(a['natural_matrix066'][-1]['source'],0)
  with patch.object(web_search,'search',side_effect=AssertionError('leaked private query')):
   text,a=m.run(m.request('Czym różni się mój projekt od Krita?'));self.assertEqual(a,None);self.assertIn('Nie wysyłam prywatnego kontekstu',text)
 def test_actual_dispatch(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:');state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,'search',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
    result=state.action('chat_send',{'text':Q});self.assertIn(EXPECTED,result['answer']);self.assertEqual(result['history'][-1]['sources'],URLS);self.assertEqual(s.call_count,2);self.assertEqual(r.call_count,2)
   mem.db.close()
