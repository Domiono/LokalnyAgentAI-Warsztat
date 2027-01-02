"""Disposable exact product overlay and *QA only* visible Activity injection. No central tree writing."""
from pathlib import Path
import hashlib,json,subprocess,sys,shutil
sha=lambda b:hashlib.sha256(b).hexdigest();here=Path(__file__).resolve().parent;root=Path(sys.argv[1]).resolve(strict=True);assert root!=Path.cwd().resolve() and here.is_relative_to(root)
base_raw=(here/'base-map.json').read_bytes();post_raw=(here/'projected-map.json').read_bytes();assert sha(base_raw)=='38bbe7b50cf18c5d5a6b5967f2db25563a09006c1541665015a6d23df4ad29b5' and sha(post_raw)=='0b67e2dce26de6749dbb812817272d3b33bfa75ae92c86ec42c688f743a9067e'
base=json.loads(base_raw);post=json.loads(post_raw);assert len(base)==5418 and len(post)==5421
rows=json.loads((here/'copy-map.json').read_bytes());assert len(rows)==4 and sha((here/'copy-map.json').read_bytes())=='c3827b312ca60d4fdc96035f0fb9b6bcabc783221e8f3f7f846202194af6b6b0';patch=here/'source.patch';assert sha(patch.read_bytes())=='a382ee2d3b9f2564236d8b77aaf1106ff150be825d49acededdc365fa864a7d7'
for n,h in base.items():p=root/n;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,n
for r in rows:
 n=r['dest'];p=root/n;assert n.startswith(('bob-android/','bob-python/')) and not p.is_symlink() and (sha(p.read_bytes()) if p.is_file() else None)==r['before']
for opt in (['--dry-run'],[]):subprocess.run(['patch','--batch','--forward','--fuzz=0','--no-backup-if-mismatch','-p1',*opt,'-i',str(patch)],cwd=root,check=True)
for r in rows:
 p=root/r['dest'];assert sha(p.read_bytes())==r['after'] and p.stat().st_size==r['bytes'];base[r['dest']]=r['after']
assert base==post
for n,h in post.items():p=root/n;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,n
for prefix in ('bob-android/','bob-python/'):assert {p.relative_to(root).as_posix() for p in (root/prefix).rglob('*') if p.is_file()}=={n for n in post if n.startswith(prefix)}
print(json.dumps({'status':'PASS_EXACT_SPATIAL_PRODUCT_OVERLAY','paths':len(post),'sha256':sha(post_raw)},sort_keys=True))
# No production route changed. Add explicit QA Activity and synthetic input only to disposable APK.
java=root/'bob-android/src/pl/localagent/ai/SpatialQaActivity075.java';asset=root/'bob-android/assets/spatial075-locked.json';manifest=root/'bob-android/AndroidManifest.xml';helper=root/'bob-android/src/pl/localagent/ai/SpatialQaPreference075.java';assert not java.exists() and not helper.exists() and not asset.exists()
original=manifest.read_bytes();assert sha(original)=='0905d817ccbe1c5274027d4b80e87344b5969be6e665c7fd33dad77f95f49c08';text=original.decode();needle='        <activity android:name="pl.localagent.ai.VisualBrowserActivity"';assert text.count(needle)==1 and text.count('<application android:label')==1
updated=text.replace(needle,'        <activity android:name="pl.localagent.ai.SpatialQaActivity075" android:exported="true" android:configChanges="orientation|screenSize|keyboardHidden"/>\n'+needle).replace('versionCode="50"','versionCode="75"').replace('versionName="0.50"','versionName="0.75-qa"').replace('<application android:label','<application android:debuggable="true" android:label').encode();manifest.write_bytes(updated)
shutil.copyfile(here/'SpatialQaActivity075.java',java);shutil.copyfile(here/'SpatialQaPreference075.java',helper);asset.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(here/'locked.json',asset);assert sha(asset.read_bytes())=='8fcc8e7ba2d3a8065de4d866ab9bd909ec72ca5186431990204bea187408fe41'
for p in (manifest,java,helper,asset):print('QA_ONLY',p.relative_to(root),p.stat().st_size,sha(p.read_bytes()))
