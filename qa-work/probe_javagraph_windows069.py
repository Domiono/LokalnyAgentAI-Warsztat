"""Exact old launcher probe on disposable synthetic source; no project data."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import docx_program069 as d,java_import_group069 as g
from java_import_group_fixture069 import FILES,EXPECTED
tc=d.toolchain()
assert tc is not None,"Expected runner SDK/JDK"
print("JAVA_HOME",os.environ.get("JAVA_HOME"),"JAVA_HOME_21_X64",os.environ.get("JAVA_HOME_21_X64"),flush=True)
java=Path(tc["java"]);print("java",java,flush=True)
version=subprocess.run([str(java),"-version"],capture_output=True,timeout=10)
print(version.stderr.decode(errors="replace"),flush=True)
env={k:v for k,v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS","JDK_JAVA_OPTIONS","JDK_JAVAC_OPTIONS","_JAVA_OPTIONS","CLASSPATH")}
sources={n:b.decode() for n,b in {**FILES,**EXPECTED}.items()}
with tempfile.TemporaryDirectory(prefix="bob-javagraph069-oldprobe-") as name:
 root=Path(name);out=root/"out";out.mkdir();empty=root/"empty";empty.mkdir();paths=[]
 for p,s in sorted(sources.items()):
  q=root/"src"/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(s.encode());paths.append(q)
 cmd=[str(java),"-Xmx256m","-m","jdk.compiler/com.sun.tools.javac.Main","-proc:none","-implicit:none","-Xmaxerrs","20","-source","8","-target","8","-encoding","UTF-8","-sourcepath",str(empty),"-classpath",str(tc["android"]),"-d",str(out),*map(str,paths)]
 r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,timeout=20)
 print("OLD returncode",r.returncode,"stderr",r.stderr.decode(errors="replace"),flush=True)
diag=[]
try:ok=g.compile_copy(sources,tc=tc,diagnostics=diag)
except ValueError:ok=None
print("NEW default toolchain compiler",ok,diag,flush=True)
# If default installed JDK is too old, verify the explicitly installed JDK21
# used by the existing signed-APK workflow, not an external download.
configured=os.environ.get("JAVA_HOME_21_X64")
if configured:
 os.environ["JAVA_HOME"]=configured;tc=d.toolchain();assert tc is not None
 diag=[];assert g.compile_copy(sources,tc=tc,diagnostics=diag) is True,diag
 print("NEW explicit JDK21 compiler",diag,flush=True)
else:assert ok is True,diag
