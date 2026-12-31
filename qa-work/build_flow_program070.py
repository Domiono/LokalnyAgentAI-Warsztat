"""Actual audited generated APK build for disposable native QA only."""
import os,sys,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import flow_program070 as p
from flow_program_fixture070 import TRIP
target=Path(os.environ["BOB_FLOW_QA_DIR"]);target.mkdir(parents=True,exist_ok=True)
out=Path("result");out.mkdir(exist_ok=True)
raw=p.source_archive(TRIP);built=p.build_archive(raw);apk=p.verified_apk(built,p.anchor(built,"apk_ready",raw));assert apk
(target/"flow-trip.apk").write_bytes(apk)
with zipfile.ZipFile(io.BytesIO(built)) as z:(out/"flow-build-proof.json").write_bytes(z.read("build-proof.json"))
print("PASS exact audited dataflow app signed APK",p.package_for(TRIP),flush=True)
