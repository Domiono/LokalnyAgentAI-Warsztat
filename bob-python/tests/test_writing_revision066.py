import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,writing_revision066 as w,natural_chat
from agent import Workspace,Memory
from writing_revision_fixture066 import *
class Revision(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.m=Memory(":memory:");self.writer=Writer();self.state=gui.State(Workspace(self.root),self.m,self.writer)
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_generated_story_then_safe_scoped_edit(self):
  # Baseline writing classifiers did not recognize the chosen novel requests.
  for q,_,_,_ in CASES:self.assertFalse(natural_chat.writing_followup(q,{"kind":"writing"}),q)
  with patch("public_web.read_url",side_effect=AssertionError("network")),patch("web_search.search",side_effect=AssertionError("search")),patch.object(self.state.w,"propose",side_effect=AssertionError("write")):
   self.assertEqual(self.send(START),DRAFT) # synthetic prior generated assistant result
   self.assertEqual(self.send(Q1),w.MODEL_HOLD)
   self.assertEqual(self.send("Zmien zakonczenie na: "+R1),V1)
   self.assertEqual(self.send(Q2),w.MODEL_HOLD)
   self.assertEqual(self.send("Zmien pierwszy akapit na: "+R2),V2)
   self.assertEqual(self.send(QB),w.MODEL_HOLD)
   self.assertEqual(self.send(MIXED),w.BLOCKED)
   self.assertEqual(self.send(Q3),w.MODEL_HOLD)
   self.assertEqual(self.send("Cofnij zmiane tekstu"),V1)
   self.assertEqual(self.send("Cofnij zmiane tekstu"),DRAFT)
  self.assertEqual(len(self.writer.calls),0);self.assertEqual(len(self.writer.writing_calls),1)
  self.assertEqual(list(self.root.iterdir()),[])
 def test_invalid_span_or_private_edit_held_before_model(self):
  self.send("Tekst do redakcji: Jedno zdanie.")
  for q in (Q1,"Przeredaguj akapit 9, zeby byl dluzszy","Zmien wstep i zakonczenie"):
   self.assertEqual(self.send(q),w.SECTION)
  self.assertEqual(self.send(MIXED),w.BLOCKED);self.assertEqual(self.writer.calls,[])
 def test_no_model_reports_hold_not_fabricated_revision(self):
  from gui import PhotoOnlyModel
  self.state.agent.model=PhotoOnlyModel()
  self.send("Tekst do redakcji: "+DRAFT)
  self.assertIn("Nie potwierdziłem niezawodności",self.send(Q1))
  self.assertEqual(self.state.chat.last_anchor()["kind"],"text_repair065")
  next=self.send("Zmień zakończenie na: Lena i kot wrócili do domu.")
  self.assertEqual(next,P1+"\n\n"+P2+"\n\nLena i kot wrócili do domu.")
  self.assertEqual(self.send("Cofnij zmiane tekstu"),DRAFT)
 def test_model_evidence_gate_is_not_generation_route(self):
  # Real pinned Bielik outputs sampled in the local benchmark; reject without promoting model.
  parts=[(DRAFT.rfind("\n\n")+2,len(DRAFT),3,[P1,P2]),(0,len(P1),1,[P2,P3]),(0,len(DRAFT),0,[])]
  returns=["Lena spacerowała wzdłuż jeziora, kiedy nagle zauważyła starą latarnię. W środku znalazła małego kota. Razem weszli po schodach. Nad ranem latarnia zgasła, a Lena wróciła do domu samotnie.","Lena, spacerując wzdłuż jeziora, natknęła się na starą latarnię. W środku znalazła małego kota. Razem weszli po schodach.","Lena szła wzdłuż jeziora, kiedy zobaczyła starą latarnię. W środku znalazła małego kota. Razem weszli po schodach. Nad ranem latarnia zgasła, a Lena wróciła do domu samotnie."]
  for q,part,out in zip((Q1,Q2,Q3),parts,returns):
   self.assertIsNone(w.assemble(DRAFT,part,out,instruction=q))
