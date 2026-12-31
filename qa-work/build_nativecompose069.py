import os,sys,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_composed_form069 as c
from native_composed_form_fixture069 import SPECS
target=Path(os.environ["BOB_COMPOSE_QA_DIR"]);target.mkdir(parents=True,exist_ok=True)
out=Path("result");out.mkdir(exist_ok=True)
for i,spec in enumerate(SPECS,1):
 source=c.source_archive(spec);raw=c.build_archive(source);apk=c.verified_apk(raw,c.anchor(raw,"apk_ready",source));assert apk
 (target/f"ledger-{i}.apk").write_bytes(apk)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:(out/f"ledger-{i}-proof.json").write_bytes(z.read("build-proof.json"))
 print("PASS signed generated composed-app APK",i,c.package_for(spec),flush=True)
