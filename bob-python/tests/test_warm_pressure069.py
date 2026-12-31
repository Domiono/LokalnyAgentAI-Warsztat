"""Actual allocated child and model POST, with explicit synthetic low RAM samples."""
import tempfile,time,unittest,os,json,threading
from pathlib import Path
from unittest.mock import patch
from warm_pressure_fixture069 import Fixture,MIB
from warm_pressure069 import MESSAGE
from model_stop059 import observe,generation,Cancelled
class Warm(unittest.TestCase):
 def test_actual_warm_admission_and_recovery(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   f=Fixture(td);events=[]
   def send(q): 
    with observe(events.append,lambda:False):return f.state.chat.send(q)["answer"]
   try:
    q1="Napisz opis: pierwsza scena testowa."
    q2="Napisz opis: druga scena testowa."
    held="Napisz opis: nieprzekazany tekst testowy."
    q4="Napisz opis: trzecia scena testowa."
    self.assertIn("QA gotowa",send(q1));first=f.processes[0]
    f.mode("transient");n=len(f.samples);start=time.monotonic()
    self.assertIn("QA gotowa",send(q2));self.assertGreaterEqual(time.monotonic()-start,.75)
    self.assertEqual(f.samples[n:],[("transient",128*MIB),("transient",2*1024**3)])
    self.assertEqual(len(f.processes),1);self.assertIsNone(first.poll())
    f.mode("sustained");n=len(f.samples);wire_count=len(f.wire());start=time.monotonic()
    # Direct non-stream entrypoint ALSO protects and persists the held turn.
    self.assertEqual(f.state.chat.send(held)["answer"],MESSAGE)
    elapsed=time.monotonic()-start
    self.assertGreaterEqual(elapsed,.75);self.assertLess(elapsed,4)
    self.assertEqual(f.samples[n:],[("sustained",128*MIB)]*2)
    self.assertEqual(len(f.wire()),wire_count,"no health/tokenize/completion under confirmed pressure")
    self.assertEqual(len(f.completions()),2)
    self.assertIsNotNone(first.poll());self.assertIsNone(f.manager.proc)
    self.assertEqual(f.state.chat.last_anchor()["kind"],"interrupted_generation")
    self.assertNotIn(held,[r["content"] for r in f.state.chat.history(context_only=True)])
    f.mode("normal");self.assertIn("QA gotowa",send(q4));self.assertEqual(len(f.processes),2)
    self.assertEqual([x["completion"] for x in f.completions()],[0,0,1])
    messages=f.completions()[-1]["messages"]
    self.assertNotIn(held,json.dumps(messages,ensure_ascii=False));self.assertIn(q1,json.dumps(messages,ensure_ascii=False))
    self.assertIn(q2,json.dumps(messages,ensure_ascii=False));self.assertIn(q4,json.dumps(messages,ensure_ascii=False))
    f.mode("unknown");self.assertIn("QA gotowa",send("Napisz opis: kolejna scena testowa."));self.assertEqual(len(f.processes),2)
    self.assertIsNone(f.processes[-1].poll());self.assertTrue(f.manager.preferred.samefile(f.model))
    self.assertEqual(f.model.read_bytes(),b"synthetic model")
    mem=json.loads((f.root/"ready-0.json").read_text())
    print("Actual resident child working set before/after allocation",mem["before"],mem["after"],"reaped after",round(elapsed,3),"s, exact previous turns kept, no model POST for held turn",flush=True)
   finally:f.close()
 def test_cancel_during_warm_preflight_no_request(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   f=Fixture(td);events=[];cancel=threading.Event()
   try:
    f.state.chat.send("Napisz opis: pierwsza scena testowa.")
    first=f.processes[0];f.mode("sustained");timer=threading.Timer(.2,cancel.set);timer.start()
    try:
     with observe(events.append,cancel.is_set),self.assertRaisesRegex(Cancelled,"Nie wysłałem pytania"):
      with generation(f.manager):self.fail("new inference admitted")
    finally:timer.join()
    self.assertEqual(len(f.completions()),1);self.assertIs(f.manager.proc,first);self.assertIsNone(first.poll())
    print("Cancelled before any new request, existing idle owned child retained for ordinary idle release")
   finally:f.close()
