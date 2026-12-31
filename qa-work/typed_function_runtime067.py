"""Independent runtime cross-check only on owned synthetic Python/GDScript fixtures."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from typed_function_fixture067 import *
from typed_function_cases067 import results
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"project";p.mkdir()
 for k,v in FILES.items():(p/k).write_bytes(v)
 (p/"project.godot").write_text('[application]\nconfig/name="QA only"\n')
 (p/"runtime.py").write_text('''from check import accepts
for n,b in [(" Bob ",True),("alice",True),("Bobby",False),("BOB",True),("rob",True)]:
 print("RESULT",str(accepts(n,b)).lower())
''')
 (p/"runtime.gd").write_text('''extends SceneTree
func _initialize():
    var f = load("res://check.gd").new()
    for pair in [[" Bob ",true],["alice",true],["Bobby",false],["BOB",true],["rob",true]]:
        print("RESULT ", f.accepts(pair[0],pair[1]))
    quit(0)
''')
 env=dict(os.environ,HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 for cmd,file,task in [([sys.executable,"-B",str(p/"runtime.py")],"check.py",TASK),(["godot","--headless","--path",str(p),"--script","res://runtime.gd"],"check.gd",TASK_GD)]:
  run=subprocess.run(cmd,cwd=p,env=env,text=True,capture_output=True,timeout=25);print(file,run.returncode,run.stdout,run.stderr);assert run.returncode==0
  actual=[l.split()[-1].lower()=="true" for l in run.stdout.splitlines() if l.startswith("RESULT ")];assert len(actual)==5
  expected=[True,False,False,True,True]
  independent=["pass" if a==b else "fail" for a,b in zip(actual,expected)]
  got=results(file,FILES[file].decode(),CSV.decode());assert got==independent==["pass","pass","pass","pass","fail"]
  mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel());ans=state.action("chat_send",{"text":task})["answer"];print(ans);assert "4/5 zaliczone" in ans and "Niezgodne rekordy: 6" in ans;mem.db.close()
  assert {k:(p/k).read_bytes() for k in FILES}==FILES
 print("PASS typed tester reproduces both actual trusted Python and Godot 4.8 boolean/string results; actual mismatched expected row 6 detected")
