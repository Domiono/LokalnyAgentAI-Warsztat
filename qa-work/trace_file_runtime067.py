"""Actual runtime proof on own synthetic source only; never execute user projects."""
import os,subprocess,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from trace_file_fixture067 import FILES,EXPECTED
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 for k,v in FILES.items():
  f=p/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
 def run():return subprocess.run([sys.executable,"-B",str(p/"main.py")],cwd=p,text=True,capture_output=True,timeout=10)
 before=run();print("BEFORE",before.returncode,before.stderr)
 assert before.returncode!=0 and "FileNotFoundError: [Errno 2] No such file or directory: 'data/prce.json'" in before.stderr
 mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":"Napraw ten błąd\n"+before.stderr})["answer"];print(answer)
 assert "zgodny ostatni wiersz" in answer and str(p) not in answer
 key=next(iter(state.w.pending));assert str(p) not in str(state.w.pending[key])
 print(state.action("apply",{"id":key})["answer"])
 assert (p/"main.py").read_bytes()==EXPECTED and (p/"data/price.json").read_bytes()==FILES["data/price.json"]
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr)
 assert after.returncode==0 and after.stdout.strip()=='{"price":108}' and not after.stderr
 assert not any(str(p) in row[0] for row in mem.db.execute("SELECT content FROM chat_messages"))
 print("PASS actual trusted synthetic Python runtime: FileNotFoundError -> content after one reviewed exact read path repair; raw report not stored")
 mem.db.close()
