#!/usr/bin/env python3
"""QA only: direct extracted-image AVD config, following official AOSP local-run pattern.
No SDK package registration, package.xml fabrication, licenses or network.
"""
import hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
NAME='bobdiffusionqa071'
IMAGE_PATH=pathlib.Path('system-images/android-35/google_apis/x86_64')
PINS=json.loads((HERE/'direct-avd-image-pins.json').read_text())
def need(ok,error):
 if not ok:raise ValueError(error)
def safe_dir(p):
 need(p.is_absolute() and p.is_dir() and not p.is_symlink() and p.resolve()==p and '\n' not in str(p) and '\r' not in str(p),'unsafe directory')
def verify_image(image,pins=PINS):
 safe_dir(image);files={}
 for f in image.rglob('*'):
  need(not f.is_symlink(),'unexpected image symlink')
  if f.is_file():files[f.relative_to(image).as_posix()]=f.stat().st_size
  else:need(f.is_dir(),'unexpected image entry')
 need(files==pins['files'],'image member names/size mismatch')
 for name,digest in pins.get('small_sha256',{}).items():need(hashlib.sha256((image/name).read_bytes()).hexdigest()==digest,'image small metadata SHA mismatch')
 props=image/'source.properties';need(hashlib.sha256(props.read_bytes()).hexdigest()==pins['source_properties_sha256'],'source.properties SHA mismatch')
 fields=dict(line.split('=',1) for line in props.read_text().splitlines() if '=' in line)
 for k,v in {'Pkg.Revision':'9','AndroidVersion.ApiLevel':'35','SystemImage.Abi':'x86_64','SystemImage.TagId':'google_apis'}.items():need(fields.get(k)==v,'source.properties identity mismatch')
 return fields

def create(scratch,sdk,avdhome,pins=PINS):
 for p in (scratch,sdk,avdhome):safe_dir(p)
 need(sdk==scratch/'sdk' and avdhome==scratch/'android-avd','outside owned scratch')
 image=sdk/IMAGE_PATH;verify_image(image,pins)
 need(not any(avdhome.iterdir()),'AVD home not fresh')
 avd=avdhome/(NAME+'.avd');ini=avdhome/(NAME+'.ini');avd.mkdir(mode=0o700)
 root={'avd.ini.encoding':'UTF-8','path.rel':f'{NAME}.avd','path':str(avd),'target':'android-35'}
 # AOSP emu_local_run template pattern: absolute image.sysdir.1, explicit ABI/tag and hardware config.
 # No purported physical Pixel ID/hash; this is a fresh disposable generic AVD.
 config={'AvdId':NAME,'avd.ini.displayname':NAME,'avd.ini.encoding':'UTF-8','PlayStore.enabled':'false','disk.dataPartition.size':'6G','fastboot.forceColdBoot':'yes','hw.cpu.ncore':'2','hw.ramSize':'4096','vm.heapSize':'512','hw.accelerometer':'yes','hw.audioInput':'no','hw.audioOutput':'no','hw.battery':'yes','hw.camera.back':'none','hw.camera.front':'none','hw.gpu.enabled':'yes','hw.gpu.mode':'swiftshader_indirect','hw.keyboard':'yes','hw.dPad':'no','hw.mainKeys':'no','hw.trackBall':'no','hw.gps':'yes','hw.sensors.orientation':'yes','hw.sensors.proximity':'yes','hw.initialOrientation':'Portrait','hw.lcd.density':'440','hw.lcd.height':'1920','hw.lcd.width':'1080','runtime.network.latency':'none','runtime.network.speed':'full','tag.display':'Google APIs','tag.id':'google_apis','abi.type':'x86_64','hw.cpu.arch':'x86_64','image.sysdir.1':str(image)+'/'}
 def write(path,values):
  with path.open('x',encoding='utf-8',newline='\n') as f:f.write(''.join(f'{k}={v}\n' for k,v in values.items()))
  path.chmod(0o600)
 write(ini,root);write(avd/'config.ini',config)
 # Read actual newly written data; no package metadata is created or modified.
 need(dict(line.split('=',1) for line in ini.read_text().splitlines())==root,'root ini readback')
 need(dict(line.split('=',1) for line in (avd/'config.ini').read_text().splitlines())==config,'config ini readback')
 verify_image(image,pins)
 print('PASS direct extracted-image AVD exact source files/properties/config readback; actual emulator list/boot pending',flush=True)
if __name__=='__main__':
 need(len(sys.argv)==4,'argument count');create(*(pathlib.Path(x) for x in sys.argv[1:]))
