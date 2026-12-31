"""Actual aapt2 on trusted synthetic Android resources, never compile unknown user source."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from android_theme_fixture069 import *
from docx_program069 import toolchain
from agent import Workspace,Memory
import gui
tc=toolchain();assert tc,"configured SDK required"
for files,path,expected,goal in ((FILES,"AndroidManifest.xml",EXPECTED,GOAL),(SECOND_FILES,"app/src/main/AndroidManifest.xml",SECOND_EXPECTED,SECOND_GOAL)):
 with tempfile.TemporaryDirectory() as td,tempfile.TemporaryDirectory() as out:
  root=Path(td);build=Path(out)
  for n,b in files.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  def compile_link():
   resources=root/Path(path).parent/"res"
   subprocess.run([str(tc["aapt2"]),"compile","--dir",str(resources),"-o",str(build/"res.zip")],capture_output=True,check=True,timeout=30)
   return subprocess.run([str(tc["aapt2"]),"link","-I",str(tc["android"]),"--manifest",str(root/path),"-o",str(build/"out.apk"),str(build/"res.zip")],capture_output=True,text=True,timeout=30)
  before=compile_link();print("BEFORE",path,before.returncode,before.stderr)
  assert before.returncode!=0 and "not found" in before.stderr and "style/" in before.stderr
  mem=Memory(":memory:")
  try:
   state=gui.State(Workspace(td),mem,gui.PhotoOnlyModel())
   reply=state.action("chat_send",{"text":goal})["answer"];assert "nieistniejący zasób" in reply,reply
   assert all((root/n).read_bytes()==b for n,b in files.items())
   key=next(iter(state.w.pending));state.action("apply",{"id":key})
   assert (root/path).read_bytes()==expected and all((root/n).read_bytes()==b for n,b in files.items() if n!=path)
   after=compile_link();print("AFTER",path,after.returncode,after.stderr);assert after.returncode==0 and (build/"out.apk").is_file()
   state.undo.propose(state.w);u=next(iter(state.w.pending));state.action("apply",{"id":u})
   assert (root/path).read_bytes()==files[path]
  finally:mem.db.close()
print("PASS actual Android aapt2 resource-link both trusted layouts: fail before, approved one literal, link succeeds, exact undo")
