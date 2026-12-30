import unittest,tempfile
from pathlib import Path
import gui
from agent import Workspace,Memory
import file_locator056 as f
class NoModel:
 def complete(self,*a):raise AssertionError
class Locator(unittest.TestCase):
 def test_ambiguity_and_partial(self):
  self.assertEqual(f.request('Gdzie jest plik Player.gd?'),'Player.gd')
  self.assertIsNone(f.request('Gdzie jest plik token.json?'))
  self.assertIsNone(f.request('Usuń plik player.gd'))
  self.assertIsNone(f.locate(['a/Player.gd','b/player.gd'],False,'player.gd')[1])
  self.assertIsNone(f.locate(['a/player.gd'],True,'player.gd')[1])
  self.assertEqual(f.locate(['a/player.gd','notes/player.gd.txt'],False,'player.gd')[1],'a/player.gd')
  self.assertIsNone(f.selected({'kind':'project_read','project':'other','located_path':'a.py'},'mine'))
 def test_actual_route_unique_follow_and_ambiguous(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files={'levels/main.gd':'extends Node\nfunc move():\n\tpass\nfunc move():\n\tpass\n','a/settings.json':'{}','b/settings.json':'{}'}
   for name,src in files.items():
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(src)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   def send(text):return s.action('chat_send',{'text':text})['answer']
   r=send('Gdzie jest plik main.gd?');self.assertIn('levels/main.gd',r);self.assertIn('bez odczytu treści',r);self.assertNotIn('func move',r)
   self.assertIn('Powtórzone nazwy funkcji najwyższego poziomu: 1.',send('Zdiagnozuj znaleziony plik'))
   self.assertIn('Znalezione dokładne nazwy pliku: 2.',send('Gdzie jest plik settings.json?'))
   self.assertIn('nie zgaduję',send('Zdiagnozuj znaleziony plik'))
   self.assertEqual(files,{n:(root/n).read_text() for n in files})
   m.db.close()
