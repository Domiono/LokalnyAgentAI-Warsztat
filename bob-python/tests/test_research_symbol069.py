import unittest,tempfile
from unittest.mock import patch
from research_symbol_fixture069 import *
import web_search
class SymbolResearch(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertNotIn(BODY[0],result["answer"])
    a=state.chat.last_anchor();self.assertEqual(a["sources"],[URLS[1]])
    result=state.action("chat_send",{"text":NEXT});self.assertIn(EXTRA,result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    result=state.action("chat_send",{"text":Q2});self.assertIn(BODY[0],result["answer"]);self.assertNotIn(BODY[1],result["answer"])
    self.assertEqual(state.chat.last_anchor()["sources"],[URLS[0]])
    self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual(r.call_count,6)
   mem.db.close()
 def test_exact_symbol_and_version_constraints(self):
  import page_evidence,web_terms059 as w,research
  for term in ("C++","C#","F#","C++20","C#12"):
   self.assertEqual(page_evidence.local_keys(term),{term.lower()})
   self.assertEqual(research._terms(term),{term.lower()})
   self.assertEqual(page_evidence.matches(["Dokumentacja "+term+" standard."],{term.lower()})[0][0],{term.lower()})
  for decoy in ["C# standard","C+++ standard","XC++ standard","C++20 standard","C standard"]:
   self.assertFalse(page_evidence.matches([decoy],{"c++","standard"}),decoy)
   self.assertEqual(research._match(decoy,{"c++","standard"}),(0,0,0),decoy)
  self.assertFalse(page_evidence.matches(["C++17 wersja"],{"c++20"}))
  self.assertFalse(page_evidence.matches(["C#11 wersja"],{"c#12"}))
  self.assertFalse(page_evidence.matches(["C# standard"],{"f#","standard"}))
