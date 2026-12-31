"""Actual runtime proof on own synthetic source only; never execute user projects."""
import os,subprocess,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from trace_keyword_fixture067 import FILES,EXPECTED
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 for k,v in FILES.items():(p/k).write_bytes(v)
 def run():return subprocess.run([sys.executable,"-B",str(p/"main.py")],cwd=p,text=True,capture_output=True,timeout=10)
 before=run();print("BEFORE",before.returncode,before.stderr)
 assert before.returncode!=0 and "TypeError: total() got an unexpected keyword argument 'tax_amunt'" in before.stderr
 mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":"Napraw ten błąd\n"+before.stderr})["answer"];print(answer)
 assert "zgodny ostatni wiersz" in answer and str(p) not in answer
 key=next(iter(state.w.pending));assert str(p) not in str(state.w.pending[key])
 print(state.action("apply",{"id":key})["answer"])
 assert (p/"main.py").read_bytes()==EXPECTED and (p/"invoice.py").read_bytes()==FILES["invoice.py"]
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr)
 assert after.returncode==0 and float(after.stdout.strip())==108 and not after.stderr
 assert not any(str(p) in row[0] for row in mem.db.execute("SELECT content FROM chat_messages"))
 print("PASS actual trusted synthetic Python runtime: TypeError -> 108 after one reviewed exact keyword repair; raw report not stored")
 mem.db.close()
