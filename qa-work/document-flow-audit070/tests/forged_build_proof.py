"""Independent actual signature check rejects public proof forgery."""
from pathlib import Path
import io,zipfile,json
import document_program070 as doc,document_graph070 as g
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'artifacts/app5-source.zip').read_bytes();built=(ROOT/'artifacts/app5-built.zip').read_bytes()
with zipfile.ZipFile(io.BytesIO(built)) as z:
 original=z.read('Bob-Document.apk');proof=json.loads(z.read('build-proof.json'))
inner=io.BytesIO()
with zipfile.ZipFile(io.BytesIO(original)) as z,zipfile.ZipFile(inner,'w',zipfile.ZIP_DEFLATED) as w:
 for n in z.namelist():w.writestr(n,z.read(n))
forged_apk=inner.getvalue();assert g.sha(forged_apk)!=g.sha(original);proof['apk_sha']=g.sha(forged_apk)
out=io.BytesIO()
with zipfile.ZipFile(out,'w') as w:
 w.writestr('Bob-Document.apk',forged_apk);w.writestr('Bob-Document-source.zip',source);w.writestr('build-proof.json',json.dumps(proof))
assert doc.inspect_built(out.getvalue(),source) is None
print('PASS unsigned rebuilt APK with recomputed public SHA/proof and exact source/assets held by independent actual signature checker; no forged metadata trust.')
