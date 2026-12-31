"""QA-only exact local assets provision from approved audited text and official archive.
No downloader, no arbitrary executable from caller API, no git push.
"""
import base64,hashlib,io,json,os,shutil,subprocess,sys,tarfile
from pathlib import Path
M=json.loads(Path(__file__).with_name('asset-manifest.json').read_text())
REF=json.loads(Path(__file__).with_name('geometry-reference-pins070.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def exact(path,want):
 b=Path(path).read_bytes();assert sha(b)==want,path;return b
def unpack(archive,root):
 raw=archive.read_bytes();assert len(raw)==289090 and base64.b64encode(hashlib.sha512(raw).digest()).decode()==M['npm_sha512_base64']
 root.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for n in ('LICENSE','manifold.js','manifold.wasm','package.json'):
   hits=[x for x in t.getmembers() if x.name=='package/'+n];assert len(hits)==1
   m=hits[0];assert m.isfile() and m.size<=700000
   b=t.extractfile(m).read();assert len(b)==m.size
   if n=='package.json':
    j=json.loads(b);assert j['name']=='manifold-3d' and j['version']=='4.0.0' and j['license']=='Apache-2.0' and not j.get('dependencies')
   else:assert sha(b)==M['desktop']['package/'+n]
   (root/n).write_bytes(b)
def run(ref,rel):
 subprocess.run([sys.executable,str(ref/rel)],check=True,timeout=30)
def main(mode,reference,archive,target,repo):
 reference=Path(reference).resolve(strict=True);target=Path(target);repo=Path(repo).resolve(strict=True)
 assert not target.exists() and mode in ('desktop','android')
 for n,h in REF.items():exact(reference/n,h)
 target.mkdir(parents=True)
 if mode=='desktop':
  # No Node engine in PATH; caller later passes exact provisioned exe to private launcher.
  unpack(Path(archive),target/'package')
  (target/'geometry.mjs').write_bytes(exact(reference/'geometry/geometry.mjs',M['desktop']['geometry.mjs']))
  for n in ('geometry/verify.py','geometry_chat_pilot.py','revision_pilot070.py'):exact(repo/'bob-python'/n,M['desktop'][n])
  print('PASS exact desktop engine, official Apache2 package/license and integrated host sources')
 else:
  assert os.name!='nt','Linux-generated worker bytes are the native proof'
  ref=target/'ref';ref.mkdir()
  # Copy only the text required by exact audited builders. No generated dependency binary in repository.
  names=['geometry/geometry.mjs','geometry-mobile/build_worker070.py','geometry-mobile/build_shell070.py','geometry-mobile/private_shell070.js','geometry-mobile/OfflineGeometryHost070.java','geometry-mobile/test_shell.mjs','geometry-native/GeometrySmoke070.java','geometry-native/run-native.sh','geometry-native-diagnostic/prepare.py','geometry-native-locatefix/prepare.py']
  assert set(names)==set(REF)
  for n in names:
   p=ref/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(exact(reference/n,REF[n]))
  exact(ref/'geometry/geometry.mjs',M['desktop']['geometry.mjs'])
  unpack(Path(archive),ref/'geometry/package')
  run(ref,'geometry-mobile/build_worker070.py');run(ref,'geometry-mobile/build_shell070.py');run(ref,'geometry-native-diagnostic/prepare.py');run(ref,'geometry-native-locatefix/prepare.py')
  generated=ref/'geometry-native-locatefix/generated'
  for n in ('GeometryHost070.java','GeometryReceiptBridge070.java','OfflineGeometryHost070.java'):
   exact(repo/'bob-android/src/pl/localagent/ai'/n,M['android'][n])
  # Stage only generated assets for disposable QA APK, exact from prior standalone native pass.
  dest=repo/'bob-android/assets/geometry070';assert not dest.exists();dest.mkdir()
  for n,src in (('geometry-worker.mjs',generated/'geometry-worker.mjs'),('shell.html',generated/'shell.html'),('manifold-LICENSE.txt',ref/'geometry/package/LICENSE')):
   b=exact(src,M['android']['geometry070/'+n]);(dest/n).write_bytes(b)
  print('PASS exact Android worker/shell/Apache2 license and integrated host SHA')
if __name__=='__main__':main(*sys.argv[1:])
