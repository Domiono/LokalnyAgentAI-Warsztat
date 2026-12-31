"""Actual loader proof on owned synthetic config only; never execute user projects."""
import subprocess,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from schema_defaults_fixture067 import FILES,EXPECTED,TASK
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 for k,v in FILES.items():(p/k).write_bytes(v)
 (p/"loader.py").write_text('''import json
from pathlib import Path
cfg=json.loads(Path("settings.json").read_text())
assert isinstance(cfg["title"],str)
assert type(cfg["count"]) is int
assert type(cfg["active"]) is bool
assert type(cfg["scale"]) is int
print(cfg["title"], cfg["count"] * cfg["scale"], cfg["active"])
''')
 def run():return subprocess.run([sys.executable,"-B",str(p/"loader.py")],cwd=p,text=True,capture_output=True,timeout=10)
 before=run();print("BEFORE",before.returncode,before.stderr)
 assert before.returncode!=0 and "KeyError: 'active'" in before.stderr
 mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":TASK})["answer"];print(answer)
 assert "brakuje 2 wymaganych pól" in answer
 key=next(iter(state.w.pending));print(state.action("apply",{"id":key})["answer"])
 assert (p/"settings.json").read_bytes()==EXPECTED and (p/"settings.schema.json").read_bytes()==FILES["settings.schema.json"]
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr)
 assert after.returncode==0 and after.stdout.strip()=="Bob 6 True" and not after.stderr
 print("PASS actual trusted synthetic config loader missing field -> Bob 6 True after reviewed schema-declared defaults")
 mem.db.close()
