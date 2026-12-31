"""Actual aapt2 R.java and javac trusted synthetic fixture; no unknown project execution."""
import sys,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from android_id_fixture069 import *
from docx_program069 import toolchain
from agent import Workspace,Memory
import gui
tc=toolchain();assert tc
for files,path,expected,goal in ((FILES,PATH,EXPECTED,GOAL),(SECOND_FILES,SECOND_PATH,SECOND_EXPECTED,SECOND_GOAL)):
 with tempfile.TemporaryDirectory() as td,tempfile.TemporaryDirectory() as out:
  root=Path(td);build=Path(out)
  for n,b in files.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  manifest=next(n for n in files if n.endswith("AndroidManifest.xml"));resources=root/Path(manifest).parent/"res";generated=build/"gen";generated.mkdir();classes=build/"classes";classes.mkdir()
  subprocess.run([str(tc["aapt2"]),"compile","--dir",str(resources),"-o",str(build/"res.zip")],capture_output=True,check=True,timeout=30)
  subprocess.run([str(tc["aapt2"]),"link","-I",str(tc["android"]),"--manifest",str(root/manifest),"--java",str(generated),"-o",str(build/"out.apk"),str(build/"res.zip")],capture_output=True,check=True,timeout=30)
  r=list(generated.rglob("R.java"));assert len(r)==1
  def compile_java():return subprocess.run([str(tc["java"]),"-m","jdk.compiler/com.sun.tools.javac.Main","-proc:none","-encoding","UTF-8","-source","8","-target","8","-classpath",str(tc["android"]),"-d",str(classes),str(r[0]),str(root/path)],capture_output=True,text=True,timeout=60)
  before=compile_java();print("BEFORE",path,before.returncode,before.stderr)
  assert before.returncode!=0 and "cannot find symbol" in before.stderr and ("stauts_label" in before.stderr or "submti_button" in before.stderr)
  mem=Memory(":memory:")
  try:
   state=gui.State(Workspace(td),mem,gui.PhotoOnlyModel())
   reply=state.action("chat_send",{"text":goal})["answer"];assert "nieistniejącego identyfikatora widoku" in reply,reply
   assert all((root/n).read_bytes()==b for n,b in files.items())
   key=next(iter(state.w.pending));state.action("apply",{"id":key})
   assert (root/path).read_bytes()==expected and all((root/n).read_bytes()==b for n,b in files.items() if n!=path)
   after=compile_java();print("AFTER",path,after.returncode,after.stderr);assert after.returncode==0
   state.undo.propose(state.w);state.action("apply",{"id":next(iter(state.w.pending))});assert (root/path).read_bytes()==files[path]
  finally:mem.db.close()
print("PASS actual Android aapt2-generated R and javac before/after Bob-reviewed Java resource ID, both layouts and exact undo")
