import os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import texture_light068 as m
from png_alpha056 import decode
from texture_light_fixture068 import CASES,FILES,verify
with tempfile.TemporaryDirectory() as d:
 d=Path(d);args=[]
 for name,q,file,want in CASES:
  source=d/file;source.write_bytes(FILES[file]);args += [str(source),str(d/(name+"-out.png"))]
 result=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.TextureLight068Parity",*args],capture_output=True,check=True,text=True)
 assert len(result.stdout.splitlines())==len(CASES),result
 for (name,q,file,want),line in zip(CASES,result.stdout.splitlines()):
  path=d/(name+"-out.png")
  if want:
   assert line.startswith("OK ");output=path.read_bytes();print(name,verify(output,name));assert decode(output)[3]==decode(m.convert(FILES[file])[0])[3]
  else:assert line=="HOLD" and not path.exists()
  assert (d/file).read_bytes()==FILES[file]
print("PASS actual JVM byte-exact decoded pixel parity, 2 positive, 2 held")
