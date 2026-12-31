import tempfile,unittest
from pathlib import Path
import form_app064 as a
from form_app_fixture064 import Q,BAD,EXPECTED,BODY,check
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*arg):raise AssertionError
class Form(unittest.TestCase):
 def test_browser_script(self):self.assertIn("PASS executable",check(a.build(BODY)[0]))
 def test_custom_fields(self):
  self.assertEqual(a.parse("Sprzęt (tekst), Ilość (liczba), Termin (data)"),[{"label":"Sprzęt","type":"tekst"},{"label":"Ilość","type":"liczba"},{"label":"Termin","type":"data"}])
 def test_hold(self):
  for f in ("nazwa tekst, nazwa liczba","token tekst","<script> tekst","ilosc", "nazwa tekst,"):
   self.assertRaises(ValueError,a.parse,f)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   try:
    self.assertIn(EXPECTED,s.action("chat_send",{"text":Q})["answer"])
    raw=(d/"dane.html").read_bytes();check(raw)
    self.assertIn("Nie nadpisałem",s.action("chat_send",{"text":Q})["answer"]);self.assertEqual((d/"dane.html").read_bytes(),raw)
    self.assertIn(a.BAD,s.action("chat_send",{"text":BAD})["answer"]);self.assertFalse((d/"zly.html").exists())
   finally:m.db.close()
