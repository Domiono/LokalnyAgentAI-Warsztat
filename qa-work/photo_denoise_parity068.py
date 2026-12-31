import os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import photo_denoise068 as d
from png_alpha056 import decode
from photo_denoise_fixture068 import CASES,FILES,verify
with tempfile.TemporaryDirectory() as root:
 p=Path(root);args=[]
 for name,q,file,want in CASES:
  source=p/file;source.write_bytes(FILES[file]);args += [str(source),str(p/(name+"-out.png"))]
 result=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.PhotoDenoise068Parity",*args],capture_output=True,check=True,text=True)
 assert len(result.stdout.splitlines())==len(CASES),result
 for (name,q,file,want),line in zip(CASES,result.stdout.splitlines()):
  path=p/(name+"-out.png")
  if want:
   assert line.startswith("OK ");output=path.read_bytes();print(name,verify(output,name));assert decode(output)[3]==decode(d.denoise(FILES[file])[0])[3]
  else:assert line=="HOLD" and not path.exists()
  assert (p/file).read_bytes()==FILES[file]
print("PASS actual JVM byte-exact decoded denoise pixels, 2 positive, 2 held")
