"""Compile exactly the saved Bob source. QA only; no install or user source."""
import argparse,hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--apk',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.root.resolve(strict=True)/'bob-python'))
import docx_program069 as doc
from app_build069 import build_verified
sha=lambda x:hashlib.sha256(x).hexdigest()
raw=a.source.read_bytes();assert raw==doc.source_archive()==(a.root/'bob-android/assets/docx-viewer069.zip').read_bytes() and sha(raw)==doc.SOURCE_SHA
assert not a.apk.exists() and not a.apk.is_symlink()
tc=doc.toolchain();assert tc is not None
package=build_verified(raw,doc.NAMES,'pl.bob.docxviewer',doc.KIND,'Bob-DOCX',tc)
apk=doc.verified_apk(package,doc.anchor(package,'apk_ready'));assert apk is not None
with zipfile.ZipFile(io.BytesIO(package)) as z:
 assert z.read('Bob-DOCX-source.zip')==raw and z.read('Bob-DOCX.apk')==apk
 pr=json.loads(z.read('build-proof.json'));assert pr['apk_sha']==sha(apk) and pr['source_sha']==sha(raw) and pr['test_key_ephemeral'] is True and pr['signature_verified'] is True and pr['installed'] is False and pr['device_tested'] is False and pr['permissions']==[]
a.apk.write_bytes(apk)
# Independent SDK checks of the exact written bytes, no project or release signing key.
verify=subprocess.check_output([tc['java'],'-jar',tc['signer'],'verify','--verbose','--print-certs',a.apk],timeout=30).decode('utf-8')
badging=subprocess.check_output([tc['aapt2'],'dump','badging',a.apk],timeout=30).decode('utf-8')
assert 'Signer #1 certificate SHA-256 digest: '+pr['certificate_sha'] in verify and "package: name='pl.bob.docxviewer' versionCode='1' versionName='1.0'" in badging and 'uses-permission:' not in badging
assert a.source.read_bytes()==raw and a.apk.read_bytes()==apk
print(json.dumps({'status':'PASS_EXACT_SOURCE_HOST_BUILD','source_sha':sha(raw),'source_bytes':len(raw),'package_sha':sha(package),'apk_bytes':len(apk),'proof':pr,'independent_signature_verified':True,'independent_manifest_verified':True,'compiler_location':'external_host_sdk_not_phone','device_tested':False},ensure_ascii=False,sort_keys=True),flush=True)
