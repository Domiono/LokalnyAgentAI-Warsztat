"""Exact base tree verification + QA-only source overlay to disposable materialized copy."""
import hashlib,json,pathlib,sys,shutil
root=pathlib.Path(sys.argv[1]).resolve(strict=True)
pack=pathlib.Path(__file__).parent.resolve(strict=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pack/"frozen-manifest.json")=="9c9c887adc81cd5313f2bf0092c063a04bf62d8ee052c9116d2ac7422ddc7460"
assert sha(pack/"stage4-map.json")=="94f9f1a300e8c1d1eaceac7044c22347d0d138af37d1f2e592c171f8c45a17da"
assert sha(pack/"independent-manual-proof.json")=="23ca2d74fe03a7eb9b4578dc6b180fe85f734afc8963246f624ca4553724b7d5"
m=json.loads((pack/"frozen-manifest.json").read_text());base=json.loads((pack/"stage4-map.json").read_text())
actual={str(p.relative_to(root)).replace("\\","/"):sha(p) for p in root.rglob("*") if p.is_file()}
assert actual==base,([k for k in set(actual)|set(base) if actual.get(k)!=base.get(k)][:10])
paths=set(m["product_changes"])
allowed={"bob-android/src/pl/localagent/ai/MainActivity.java","bob-android/src/pl/localagent/ai/PythonCallContract072.java","bob-android/src/pl/localagent/ai/PythonCallHost072.java","bob-android/src/pl/localagent/ai/LocalDiagnosticChoice072.java","bob-python/gui.py","bob-python/python_call_host072.py","bob-python/local_diagnostic_choice072.py"}
assert paths==allowed
for rel,row in m["product_changes"].items():
    dst=root/rel;src=pack/"overlay"/rel
    assert (sha(dst) if dst.exists() else None)==row["before"] and sha(src)==row["after"]
    assert src.is_file() and not src.is_symlink()
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assert sha(dst)==row["after"]
expected=dict(base);expected.update({k:v["after"] for k,v in m["product_changes"].items()})
actual={str(p.relative_to(root)).replace("\\","/"):sha(p) for p in root.rglob("*") if p.is_file()}
assert actual==expected
print(json.dumps({"base_count":len(base),"overlay_count":len(actual),"exact_seven_changed":sorted(paths),"status":"PASS exact stage4 + only frozen seven reviewed product paths in disposable copy"},ensure_ascii=False))
