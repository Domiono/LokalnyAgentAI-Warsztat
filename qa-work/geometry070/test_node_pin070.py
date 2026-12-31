"""Small verify-only proof: no Windows binary download, no execution."""
import tempfile,pathlib,zipfile,json,os
import node_windows_pin070 as n
p=pathlib.Path(__file__).parent
manifest=json.loads((p/'node-runtime-pin.json').read_text())
assert manifest["official_zip_sha256"]==n.ZIP_SHA and manifest["official_exe_sha256"]==n.EXE_SHA and manifest["official_tag_license_sha256"]==n.LICENSE_SHA
def held(fn):
 try:fn()
 except ValueError:return
 raise AssertionError("invalid runtime accepted")
with tempfile.TemporaryDirectory() as d:
 r=pathlib.Path(d);fake=r/n.ZIP_NAME
 with zipfile.ZipFile(fake,'w') as z:z.writestr('node-v24.24.0-win-x64/node.exe',b'not official')
 held(lambda:n.provision_local(fake,r/'dest'));assert not (r/'dest').exists()
 d=r/'loose';d.mkdir();(d/'node.exe').write_bytes(b'wrong');(d/'LICENSE').write_text('wrong');held(lambda:n.verify_files(d))
 if os.name!='nt':held(lambda:n.verified_windows_runtime(d))
 print('PASS exact official metadata pins, wrong archive/loose binary/license/platform held; no runtime download or execution')
