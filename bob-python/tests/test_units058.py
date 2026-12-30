import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,units058 as u
class NoModel:
 def complete(self,*a):raise AssertionError
class Units(unittest.TestCase):
 def test_units(self):
  cases=[('Przelicz 1,5 m na cm','1,5 m = 150 cm.'),('Przelicz 200 bar na MPa','200 bar = 20 MPa.'),('Przelicz 720 l/h na l/min','720 l/h = 12 l/min.'),('Przelicz 3,6 km/h na m/s','3,6 km/h = 1 m/s.'),('Przelicz 2 m² na cm²','2 m² = 20000 cm².'),('Przelicz 32 °F na °C','32 °F = 0 °C.'),('Przelicz 0 °C na K','0 °C = 273,15 K.'),('Przelicz 1000 mW na W','1000 mW = 1 W.'),('Przelicz 1 MW na W','1 MW = 1000000 W.')]
  for req,want in cases:self.assertEqual(u.run(req),want,req)
  self.assertIn('zera absolutnego',u.run('Przelicz -1 K na °C'));self.assertIn('różnych wielkości',u.run('Przelicz 2 kg na m'));self.assertIsNone(u.run('Przelicz 2 USD na PLN'))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(Path(d)/'m.sqlite');s=gui.State(Workspace(Path(d)),m,NoModel());self.assertEqual(s.action('chat_send',{'text':'Przelicz 200 bar na MPa'})['answer'],'200 bar = 20 MPa.');m.db.close()
