"""Actual trusted synthetic Python/Godot execution, independent holdout inputs not used by repair."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from typed_condition_fixture067 import *
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"project";p.mkdir()
 for k,v in FILES.items():(p/k).write_bytes(v)
 (p/"project.godot").write_text('[application]\nconfig/name="QA only"\n')
 (p/"runtime.py").write_text('''from check import accepts
for n,b in [(" Bob ",True),("alice",True),("Bobby",False),("rob",False),("BOBcat",False),("ewa",True),(" bobcat ",True)]:
 print("RESULT",str(accepts(n,b)).lower())
''')
 (p/"runtime.gd").write_text('''extends SceneTree
func _initialize():
    var f = load("res://check.gd").new()
    for pair in [[" Bob ",true],["alice",true],["Bobby",false],["rob",false],["BOBcat",false],["ewa",true],[" bobcat ",true]]:
        print("RESULT ", f.accepts(pair[0],pair[1]))
    quit(0)
''')
 env=dict(os.environ,HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 for cmd,file,task,expected_bytes in [([sys.executable,"-B",str(p/"runtime.py")],"check.py",TASK,EXPECTED),(["godot","--headless","--path",str(p),"--script","res://runtime.gd"],"check.gd",TASK_GD,EXPECTED_GD)]:
  def run():
   r=subprocess.run(cmd,cwd=p,env=env,text=True,capture_output=True,timeout=25);print(file,r.returncode,r.stdout,r.stderr);assert r.returncode==0
   return [l.split()[-1].lower()=="true" for l in r.stdout.splitlines() if l.startswith("RESULT ")]
  before=run();assert before==[True,True,True,False,True,True,True]
  mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel());ans=state.action("chat_send",{"text":task})["answer"];print(ans);assert "wcześniej 2/4 prób, po zmianie 4/4" in ans
  k=next(iter(state.w.pending));print(state.action("apply",{"id":k})["answer"]);assert (p/file).read_bytes()==expected_bytes;mem.db.close()
  after=run();assert after==[True,False,False,False,False,False,True]
  assert (p/"cases.csv").read_bytes()==CSV
 print("PASS actual trusted Python and Godot 4.8 before -> after; 4 selected cases + 3 independent held-out inputs pass solely after reviewed operator repair")
