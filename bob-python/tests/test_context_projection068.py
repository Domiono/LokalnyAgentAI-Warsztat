"""Actual long persisted chat with research anchors and binary result refs."""
import os,sys,time,tempfile,unittest,json,gc,tracemalloc,statistics,importlib.util,io,zipfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,chat_agent,research_more054,material_jobs
class Recorder:
 text_available=True
 def __init__(self):self.payloads=[]
 def complete(self,messages,tools):self.payloads.append(messages);return {"content":json.dumps({"name":"final","arguments":{"text":"QA gotowe."}})}
 def write_text(self,messages):self.payloads.append(messages);return "QA gotowe."
def seed(root):
 recorder=Recorder();state=gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),recorder);chat=state.chat
 png=material_jobs.png_bytes(256,256,bytes([45,90,120])*256*256,3)
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("basecolor.png",png)
 archive=out.getvalue()
 for i in range(18):
  chat.add("user","Sprawdź dane publiczne projektu testowego "+str(i))
  sources=[]
  for j in range(3):
   excerpts=[(f"Projekt testowy {i} źródło {j} fragment {k} "+("syntetyczny opis projektu i pomiary. "*12))[:350] for k in range(32)]
   sources.append({"kind":"web","url":f"https://example.com/fixture-{i}-{j}","excerpts":excerpts,"citation_indexes":[0,1],"body_indexes":[0,1,2],"read_at_epoch_ms":1700000000000})
  a=research_more054.anchor("projekt testowy",[x["url"] for x in sources],sources)
  mid=chat.add("assistant","Potwierdzone syntetyczne fragmenty.")
  chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,json.dumps(a,ensure_ascii=False)))
 chat.add("user","Pokaż testowy materiał")
 mid=chat.add("assistant","Wynik materiału",png,archive=archive)
 chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,json.dumps({"kind":"material","size":256})))
 chat.add("user","Napisz opis: podsumuj temat testowy.")
 chat.db.commit()
 return state,recorder,mid,png,archive
class Projection(unittest.TestCase):
 def test_actual_payload_once_and_history_preserved(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);state,model,mid,png,archive=seed(root);chat=state.chat
   try:
    before=chat.history();old_anchors=chat.db.execute("SELECT message_id,detail FROM chat_anchors ORDER BY message_id").fetchall()
    original=chat.history
    with patch.object(chat,"history",side_effect=original) as history:
     self.assertEqual(chat.conversation(), "QA gotowe.")
     self.assertEqual(history.call_count,1)
     self.assertEqual(history.call_args.kwargs,{"context_only":True})
    payload=model.payloads[0]
    self.assertTrue(any("Pytanie" in m["content"] or "podsumuj temat" in m["content"] for m in payload))
    self.assertNotIn("syntetyczny opis projektu i pomiary",str(payload))
    self.assertEqual(chat.history(),before);self.assertEqual(chat.db.execute("SELECT message_id,detail FROM chat_anchors ORDER BY message_id").fetchall(),old_anchors)
    self.assertEqual(chat.download_archive066(mid),archive)
    import base64
    self.assertEqual(base64.b64decode(chat.preview_media066(mid)["data"]),png)
   finally:state.m.db.close()
def benchmark():
 here=Path(__file__).resolve().parent
 spec=importlib.util.spec_from_file_location("legacy_context068",here/"base_chat_agent.py");legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
 with tempfile.TemporaryDirectory() as td:
  state,model,mid,png,archive=seed(Path(td));fixed=state.chat;old=legacy.ChatAgent(state)
  try:
   assert old.history(context_only=True)==fixed.history(context_only=True)
   assert old.history()==fixed.history()
   old.conversation();expected=model.payloads[-1];fixed.conversation();assert model.payloads[-1]==expected
   old_media=state.m.db.execute("SELECT message_id,png,archive FROM chat_media").fetchall()
   saved=state.m.db.execute("SELECT sum(length(CAST(detail AS BLOB))) FROM chat_anchors").fetchone()[0]
   def stats(agent):
    values=[];peaks=[]
    for _ in range(12):
     model.payloads.clear();gc.collect();tracemalloc.start();start=time.perf_counter();agent.conversation();values.append(time.perf_counter()-start)
     peaks.append(tracemalloc.get_traced_memory()[1]);tracemalloc.stop();assert model.payloads[-1]==expected
    return {"median_ms":round(statistics.median(values)*1000,3),"median_peak_kib":round(statistics.median(peaks)/1024,3)}
   print(json.dumps({"history_rows":len(fixed.history()),"anchor_bytes":saved,"old":stats(old),"new":stats(fixed),"same_model_payload":True},ensure_ascii=False))
   assert state.m.db.execute("SELECT message_id,png,archive FROM chat_media").fetchall()==old_media
   assert fixed.download_archive066(mid)==archive
  finally:state.m.db.close()
if __name__=="__main__":
 if os.environ.get("BOB_CONTEXT_BENCHMARK")=="1":benchmark()
 else:unittest.main()
