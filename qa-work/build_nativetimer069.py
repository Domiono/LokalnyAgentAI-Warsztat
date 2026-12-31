import os,sys,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_timer069 as t
from native_timer_fixture069 import PRESETS
target=Path(os.environ["BOB_TIMER_QA_DIR"]);target.mkdir(parents=True,exist_ok=True)
out=Path("result");out.mkdir(exist_ok=True)
for i,spec in enumerate(PRESETS,1):
 source=t.source_archive(spec);raw=t.build_archive(source);apk=t.verified_apk(raw,t.anchor(raw,"apk_ready",source));assert apk
 (target/f"timer-{i}.apk").write_bytes(apk)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:(out/f"timer-{i}-proof.json").write_bytes(z.read("build-proof.json"))
 print("PASS signed generated timer APK",i,t.package_for(spec),flush=True)
