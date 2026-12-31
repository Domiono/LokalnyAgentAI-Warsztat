import os,sys,json,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import docx_program069 as d
target=Path(os.environ["BOB_DOCX_QA_APK"])
target.parent.mkdir(parents=True,exist_ok=True)
raw=d.build_archive()
apk=d.verified_apk(raw,d.anchor(raw,"apk_ready"))
assert apk
target.write_bytes(apk)
out=Path("result");out.mkdir(exist_ok=True)
with zipfile.ZipFile(io.BytesIO(raw)) as z:(out/"viewer-build-proof.json").write_bytes(z.read("build-proof.json"))
print("PASS exact audited source offline APK signature and package verification",flush=True)
