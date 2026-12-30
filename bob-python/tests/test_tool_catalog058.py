import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,tool_catalog058 as c,atlas058,normal_height058,glb_texture058,glb_animtime058,glb_transforms058,units058,calendar058,wav_peak058,csv_json058
class NoModel:
 def complete(self,*a):raise AssertionError
class Catalog(unittest.TestCase):
 def test_examples(self):
  self.assertEqual(c.request('Pokaż polecenia do grafiki'),'grafika');self.assertEqual(c.request('Jakie polecenia mogę wpisać?'),'menu');self.assertIsNone(c.request('Zrób grafikę'))
  for req,module in zip(c.rows('grafika'),[atlas058,normal_height058,glb_texture058,glb_animtime058,glb_transforms058]):self.assertIsNotNone(module.request(req['message']))
  self.assertIsNotNone(wav_peak058.request(c.rows('pliki')[-1]['message']));self.assertIsNotNone(csv_json058.request(c.rows('pliki')[1]['message']));self.assertIsNotNone(units058.run(c.rows('codzienne')[0]['message']));self.assertIsNotNone(calendar058.run(c.rows('codzienne')[1]['message']));self.assertEqual(c.current({'kind':'tool_catalog058','category':'bad'}),[])
 def test_latest(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(Path(d)/'m.sqlite');s=gui.State(Workspace(Path(d)),m,NoModel());r=s.action('chat_send',{'text':'Pokaż polecenia do grafiki'});self.assertEqual(len(r['history'][-1]['tool_catalog058']),5);self.assertIn('Sam wybór niczego nie uruchamia',r['answer']);r=s.action('chat_send',{'text':'Przelicz 200 bar na MPa'});self.assertFalse(any('tool_catalog058' in x for x in r['history']));m.db.close()
