import base64,unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,natural_model064 as a
from natural_model_fixture064 import Q,EDIT,BAD,verify
class NoModel:
 def complete(self,*args):raise AssertionError
class Natural(unittest.TestCase):
 def test_different_description(self):
  q="Zrób mi biurko. Biały blat 120 na 60 cm, gruby na 5 cm. Spód blatu 75 cm nad podłogą. Ustaw dwie czarne płyty po bokach, każda 6 cm grubości i 45 cm głębokości."
  mode,spec=a.request(q);r=a.build(spec)
  self.assertEqual(r["parts"][0]["size"],[1.2,.6,.05]);self.assertEqual(r["parts"][2]["position"][0],.48)
  self.assertEqual(r["parts"][0]["material"],"rgb_e8e8e8")
 def test_hold(self):
  self.assertEqual(a.request(BAD)[0],"bad");self.assertIsNone(a.request("Napisz bajkę o stoliku."))
  r=a.build(a.request(Q)[1]);self.assertRaises(ValueError,a.edit,r,30)
 def test_edit_preserves(self):
  r=a.build(a.request(Q)[1]);before=a.pack(r)[2];after=a.pack(a.edit(r,90))[2];verify(before,after)
 def test_actual_preview_chat(self):
  with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{"HOME":d,"USERPROFILE":d,"LOCAL_AGENT_MODEL_MODE":"bielik_chat_preview"}):
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    self.assertIn(a.HOLD,s.action("chat_send",{"text":EDIT})["answer"])
    r=s.action("chat_send",{"text":Q});before=base64.b64decode(r["model_archive"]);after=base64.b64decode(s.action("chat_send",{"text":EDIT})["model_archive"]);verify(before,after)
    self.assertIn("Nie utworzyłem szkicu",s.action("chat_send",{"text":BAD})["answer"])
    s.action("chat_send",{"text":"Jak masz na imię?"});self.assertIn(a.HOLD,s.action("chat_send",{"text":EDIT})["answer"])
   finally:mem.db.close()
