import os,sys,zipfile,io,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_form069 as f
from native_form_fixture069 import FIELDS
source=f.source_archive(FIELDS);raw=f.build_archive(source)
apk=f.verified_apk(raw,f.anchor(raw,"apk_ready",source));assert apk
target=Path(os.environ["BOB_FORM_QA_APK"]);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(apk)
out=Path("result");out.mkdir(exist_ok=True)
with zipfile.ZipFile(io.BytesIO(raw)) as z:(out/"form-build-proof.json").write_bytes(z.read("build-proof.json"))
print("PASS exact chosen form schema offline signed APK build",f.package_for(FIELDS),flush=True)
