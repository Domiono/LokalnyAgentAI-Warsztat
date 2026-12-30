import unittest,tempfile
from pathlib import Path
import gui,wav_trim057 as t
from agent import Workspace,Memory
from wavtrim_fixture057 import FILES,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class Trim(unittest.TestCase):
 def test_frames(self):
  self.assertEqual(t.trim(FILES['input.wav']),(EXPECTED,2,3,3,8000))
  for raw in [FILES['silence.wav'],EXPECTED,FILES['input.wav'][:-2],FILES['input.wav']+b'cue ']:
   with self.assertRaises(ValueError):t.trim(raw)
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Przytnij cisze WAV input.wav do copy.wav'});self.assertIn('Usunięto 2 zerowych ramek',r['answer']);self.assertEqual((root/'copy.wav').read_bytes(),EXPECTED)
   r=s.action('chat_send',{'text':'Przytnij cisze WAV input.wav do existing.wav'});self.assertIn('Nie nadpisałem',r['answer'])
   r=s.action('chat_send',{'text':'Przytnij cisze WAV silence.wav do bad.wav'});self.assertIn('Nie potwierdziłem',r['answer']);self.assertFalse((root/'bad.wav').exists())
   self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
