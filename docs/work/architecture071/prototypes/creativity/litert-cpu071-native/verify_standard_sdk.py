#!/usr/bin/env python3
"""Check official installed SDK bytes/metadata before standard disposable AVD launch."""
import hashlib,json,pathlib,sys,zlib,xml.etree.ElementTree as ET
P=json.loads(pathlib.Path(__file__).with_name('standard-image-pins.json').read_text())
TOOLS={
 'platforms/android-35/android.jar':'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b',
 'build-tools/36.0.0/aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7',
 'build-tools/36.0.0/d8':'b773a721be3d4988dea9660815a9e441b76100e5b0f5c72b5893cfadadc76c6f',
 'build-tools/36.0.0/zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a',
 'build-tools/36.0.0/apksigner':'b47549e373b895ce6ca620d0c7887e674d9615ffa837a86ac601dcfd04adb0f0',
 'platform-tools/adb':'7c8042370cb04ad0f6ead179174d8cc52f119ffbcafdefe6db9a4db49b731f95',
 'emulator/emulator':'5c48296df39c35bad694a361312e3c9915e47d4061eed475b061c98625599173'}
def need(ok,error):
 if not ok:raise ValueError(error)
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def crc(f):
 c=0
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1024*1024),b''):c=zlib.crc32(b,c)
 return f'{c:08x}'
def check_image(root,pins=P):
 need(root.is_dir() and not root.is_symlink(),'official installed image absent')
 files={}
 for f in root.rglob('*'):
  need(not f.is_symlink(),'unexpected image symlink')
  if f.is_file():files[f.relative_to(root).as_posix()]=f.stat().st_size
  else:need(f.is_dir(),'unexpected image entry')
 # SDK manager's real package.xml is allowed and mandatory, not manufactured.
 need('package.xml' in files and files['package.xml']<=1024*1024,'installed package metadata absent')
 xml=ET.parse(root/'package.xml').getroot();packages=[x for x in xml.iter() if x.tag.rsplit('}',1)[-1]=='localPackage']
 need(len(packages)==1 and packages[0].attrib.get('path')=='system-images;android-35;google_apis;x86_64','package path identity')
 revs=[x for x in packages[0] if x.tag.rsplit('}',1)[-1]=='revision'];need(len(revs)==1,'package revision missing')
 major=[x.text for x in revs[0] if x.tag.rsplit('}',1)[-1]=='major'];need(major==['9'],'installed image revision mismatch')
 del files['package.xml'];need(files==pins['files'],'system image exact archive member sizes/names mismatch')
 need(sha(root/'source.properties')==pins['source_properties_sha256'],'source properties SHA')
 for n,h in pins['small_sha256'].items():need(sha(root/n)==h,'small metadata SHA mismatch')
 # Compare every original payload CRC against the official verified archive central directory. SDK manager authenticates its package; CRC not a cryptographic substitute for a whole ZIP hash.
 for n,h in pins['zip_central_crc32'].items():need(crc(root/n)==h,'installed image payload CRC mismatch: '+n)
 print(f'PASS installed SDK manager image package.xml revision9 + all{len(files)} expected archive member sizes/CRC + metadata SHA; not a whole installed ZIP SHA',flush=True)
def main():
 sdk=pathlib.Path(sys.argv[1]).resolve();need(sdk.is_dir(),'SDK missing')
 for n,h in TOOLS.items():
  f=sdk/n;need(f.is_file() and sha(f)==h,'pinned SDK tool differs: '+n)
 check_image(sdk/'system-images/android-35/google_apis/x86_64')
 print('PASS standard SDK tools and image exact known pinned content',flush=True)
if __name__=='__main__':main()
