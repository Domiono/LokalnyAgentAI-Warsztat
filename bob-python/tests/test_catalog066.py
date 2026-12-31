"""Current 0.66 catalog; actual router and all direct user examples."""
import importlib,tempfile,unittest
from pathlib import Path
import catalog066,tool_catalog058 as c,gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*arg):raise AssertionError("catalog must not call a model")
 def write_text(self,*arg):raise AssertionError("catalog must not call a model")
class Catalog(unittest.TestCase):
 def test_actual_router_and_buttons(self):
  with tempfile.TemporaryDirectory() as td:
   m=Memory(":memory:");state=gui.State(Workspace(td),m,NoModel())
   def send(t):return state.action("chat_send",{"text":t})
   out=send("Pokaż nowe polecenia");self.assertIn("Wybierz temat nowych poleceń Boba 0.66.",out["answer"]);self.assertIn("Ulepszenia automatyczne nie wymagają poleceń",out["answer"])
   menu=out["history"][-1]["tool_catalog058"];self.assertEqual(len(menu),8)
   all_rows=[]
   for item in menu:
    cat=c.request(item["message"]);self.assertTrue(cat.startswith("batch66:"));out=send(item["message"])
    rows=out["history"][-1]["tool_catalog058"];self.assertEqual(rows,c.current(c.anchor(cat)));self.assertLessEqual(len(rows),8)
    self.assertIn("Sam wybór niczego nie uruchamia",out["answer"]);all_rows.extend(rows)
   self.assertEqual(len(all_rows),49);self.assertEqual(len({r["message"] for r in all_rows}),49);self.assertTrue(all(0<len(r["message"])<=300 for r in all_rows))
   self.assertIn("Wybierz temat nowych poleceń Boba 0.65.",send("Pokaż polecenia 0.65")["answer"])
   self.assertIn("Wybierz temat 20 nowych funkcji i poprawek Boba 0.64.",send("Pokaż polecenia 0.64")["answer"])
   found=send("Znajdź polecenia do doboru narzędzi")["history"][-1]["tool_catalog058"]
   self.assertTrue(any(r["message"]=="Przetestuj dobór narzędzi modelu" for r in found))
   self.assertFalse(state.w.pending);self.assertFalse(state.w.groups);self.assertFalse(list(Path(td).iterdir()));m.db.close()
 def test_all_direct_examples_use_implemented_parsers(self):
  mapping={
   "rozmowa":[("web_capability066","request"),("web_capability066","request"),("writing_revision066","request"),("pending_control066","request"),("pending_control066","request"),("pending_control066","request"),("ram_live061","requested")],
   "internet":[("current_research066","request"),("research_matrix066","request"),("research","query"),("site_question066","request")],
   "zrodla":[("research_conflicts066","request"),("research_source052","request"),("source_document066","request"),("source_document066","follow")],
   "dane":[("polite_read066","normalize"),("natural_read_plan066","request"),("read_correction066","request"),("read_correction066","request"),("natural_read_plan066","request"),("review_propose066","request")],
   "programowanie":[("example_memory059","request"),("symptom_repair066","request"),("symptom_repair066","request"),("godot_signal_repair066","request"),("package_import_repair066","request"),("helper_composition066","request")],
   "nauka":[("intent_corrections066","request"),("intent_corrections066","request"),("portable_lessons066","request"),("portable_lessons066","request"),("intent_audit066","request"),("intent_benchmark066","request"),("intent_benchmark066","request")],
   "modelowanie":[("template_preset","parse"),("creative_choice066","parse"),("composition_model066","request"),("natural_composition066","request"),("glb_bezier_sweep066","request"),("model_context_metrics066","request"),("model_context_metrics066","request"),("sketch_stack_height066","request")],
   "grafika":[("glb_relative_place066","request"),("glb_surface_tune066","request"),("glb_uv_project066","request"),("texture_quilt066","request"),("scene_render066","request"),("scene_render066","request"),("ambient_pbr066","request")]}
  for key,*_,rows in catalog066.GROUPS:
   self.assertEqual(len(rows),len(mapping[key]))
   for (_,msg),(module,name) in zip(rows,mapping[key]):
    with self.subTest(message=msg,parser=module):
     value=getattr(importlib.import_module(module),name)(msg)
     self.assertTrue(value)
     if module=="polite_read066":self.assertNotEqual(value[0],msg);self.assertFalse(value[1])
 def test_invalid_and_legacy(self):
  self.assertEqual(c.current(c.anchor("batch66:bad")),[])
  self.assertEqual(c.request("Pokaż polecenia 0.65 rozmowa"),"batch65:rozmowa")
  self.assertEqual(c.request("Pokaż polecenia 0.64 do grafiki"),"batch64:grafika")
