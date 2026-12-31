"""Current 0.65 catalog: real router, exact parser examples, no execution."""
import importlib,inspect,tempfile,unittest
from pathlib import Path
import catalog065,tool_catalog058 as c,gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*arg):raise AssertionError("catalog must not call a model")
class Catalog(unittest.TestCase):
 def test_actual_router_and_buttons(self):
  with tempfile.TemporaryDirectory() as td:
   m=Memory(Path(td)/"m.sqlite");state=gui.State(Workspace(td),m,NoModel())
   def send(text):return state.action("chat_send",{"text":text})
   out=send("Pokaż polecenia 0.65")
   self.assertIn("Wybierz temat nowych poleceń Boba 0.65.",out["answer"])
   self.assertIn("Ulepszenia automatyczne nie wymagają poleceń",out["answer"])
   menu=out["history"][-1]["tool_catalog058"];self.assertEqual(len(menu),8)
   all_rows=[]
   for item in menu:
    cat=c.request(item["message"]);self.assertTrue(cat.startswith("batch65:"))
    out=send(item["message"]);rows=out["history"][-1]["tool_catalog058"]
    self.assertEqual(rows,c.current(c.anchor(cat)));self.assertLessEqual(len(rows),8)
    self.assertIn("Sam wybór niczego nie uruchamia",out["answer"])
    all_rows.extend(rows)
   self.assertEqual(len(all_rows),52)
   self.assertEqual(len({r["message"] for r in all_rows}),52)
   self.assertTrue(all(0<len(r["message"])<=300 for r in all_rows))
   self.assertIn("Wybierz temat 20 nowych funkcji i poprawek Boba 0.64.",send("Pokaż nowe polecenia 0.64")["answer"])
   self.assertIn("Zbuduj własny model 3D z części",send("Pokaż polecenia 0.64 do grafiki")["history"][-1]["tool_catalog058"][0]["label"])
   found=send("Znajdź polecenia do rutyny")["history"][-1]["tool_catalog058"]
   self.assertTrue(any(r["message"]=="Uruchom rutynę Przeglad" for r in found))
   self.assertTrue(any(r["message"]=="Porównaj rutynę Przeglad z punktem odniesienia" for r in found))
   self.assertFalse(any("tool_catalog058" in r for r in send("Oblicz 1+2")["history"]))
   m.db.close()
 def test_all_direct_examples_use_implemented_parsers(self):
  mapping={
   "rozmowa":["conversation_switch065","result_scope065","text_workshop065","text_workshop065","text_workshop065","text_extract065","topic_recall065","topic_recall065"],
   "dane":["readonly_batch065","readonly_follow065","artifact_intent065","chat_calculator065","chat_calculator065","chat_table065","chat_table065","chat_table065"],
   "internet":["research_investigation065","research_claim065","table_research065","public_web","site_explore065","research_followanswer065"],
   "zrodla":["source_dates065","source_identity065","web_tables055"],
   "diagnoza":["diagnosis_evidence065","diagnosis_fallback065","pasted_trace065","project_import_audit065","project_diagnose065","tool_selfcheck065"],
   "poprawki":["pending_contract065","project_patch_tests065","pending_revision065","project_example_repair065","negative_lesson065"],
   "nauka":["repair_lesson065","model_evaluation065","model_evaluation065","project_routines065","project_routines065","routine_baseline065","routine_baseline065","project_vocabulary065"],
   "grafika":["relational_model065","glb_pbr_bind065","glb_texture_reduce065","glb_index_exact065","glb_grid_instances065","glb_loft065","glb_wall_open065","glb_godot_collision065"]}
  for key,_,_,_,rows in catalog065.GROUPS:
   self.assertEqual(len(rows),len(mapping[key]))
   for i,((_,msg),mod) in enumerate(zip(rows,mapping[key])):
    with self.subTest(category=key,position=i,parser=mod):
     module=importlib.import_module(mod)
     if mod=="public_web":self.assertEqual(module.wants_web(msg),"read");continue
     if mod=="web_tables055":self.assertTrue(module.requested(msg));continue
     if mod=="diagnosis_fallback065":
      from chat_agent import intent
      self.assertTrue(module.eligible(intent(msg),msg));continue
     f=module.request;args=[msg]
     if len(inspect.signature(f).parameters)==2:args.append({"kind":"topic_recall065"} if key=="rozmowa" and i==7 else {"kind":"research"} if mod=="research_followanswer065" else {})
     val=f(*args);self.assertIsNotNone(val);self.assertIsNot(val,False)
     if isinstance(val,(tuple,list,str,dict)):self.assertTrue(val)
 def test_legacy_and_invalid(self):
  self.assertEqual(c.request("Pokaż nowe polecenia 0.60"),"new:menu")
  self.assertEqual(c.request("Pokaż nowe polecenia 0.61"),"latest:menu")
  self.assertEqual(c.request("Pokaż nowe polecenia 0.62"),"batch62:menu")
  self.assertEqual(c.request("Pokaż nowe polecenia 0.63"),"batch63:menu")
  self.assertEqual(c.request("Pokaż nowe polecenia 0.64"),"batch64:menu")
  self.assertEqual(c.request("Pokaż nowe polecenia do githuba"),"new:github")
  self.assertEqual(c.current(c.anchor("batch65:not-real")),[])
  self.assertEqual(c.current(c.anchor("batch65:menu")),catalog065.rows("batch65:menu"))
