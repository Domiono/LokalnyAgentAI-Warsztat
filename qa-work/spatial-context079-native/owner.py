"""One exact owned disposable runner root; refuses unknown children/reparse paths."""
import os,sys,json,stat,shutil,subprocess
from pathlib import Path
platform,mode=sys.argv[1:];assert platform in ('android','windows') and (os.name=='nt')==(platform=='windows')
rt=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);assert rt!=Path(rt.anchor);root=rt/('bob-spatial-context079-'+platform);marker=root/'owner.json'
def regular(p,directory):
 s=p.lstat();assert not p.is_symlink() and not getattr(s,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024) and (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)) and p.resolve(strict=True)==p;return s
def identity():
 s=regular(root,True);return {'head':os.environ['GITHUB_SHA'],'run':os.environ['GITHUB_RUN_ID'],'job':os.environ['GITHUB_JOB'],'dev':s.st_dev,'ino':s.st_ino,'platform':platform}
def check():regular(marker,False);assert json.loads(marker.read_text())==identity()
if mode=='create':
 assert not root.exists() and not root.is_symlink();root.mkdir(mode=0o700);marker.write_text(json.dumps(identity(),sort_keys=True));print('PASS exclusive exact owned scratch')
elif mode=='check':check()
elif mode=='cleanup':
 if not root.exists() and not root.is_symlink():print('No owned scratch exists');sys.exit(0)
 check()
 runner=root/('result' if platform=='android' else 'proof')/'runner-proof.json'
 if runner.exists() or runner.is_symlink():
  regular(runner,False);z=json.loads(runner.read_text());assert z['fixture_process_reaped'] is True and z['timeout'] is False, 'HOLD fixture watchdog: descendant cleanup not established'
 if platform=='android':
  if (root/'guest-started').exists() or (root/'guest-started').is_symlink():
   f=root/'guest-reaped';regular(f,False);assert f.read_text()=='PASS exact owned emulator reaped\n'
   adb=Path(os.environ['ANDROID_HOME'])/'platform-tools/adb';assert adb.is_file() and not adb.is_symlink();devices=subprocess.check_output([str(adb),'devices'],timeout=20).decode();assert 'emulator-5554' not in devices
  assert all(not x.exists() and not x.is_symlink() for x in (root/'android-user',root/'android-avd'))
 else:
  runtime=root/'spatial-context079-native'/'qa-runtime';started=runtime/'native-started.json';stopped=runtime/'native-reaped.json'
  if started.exists() or started.is_symlink():
   regular(started,False);regular(stopped,False);assert json.loads(started.read_text())=={'owned':True,'schema':'spatial-context079-native-started'};z=json.loads(stopped.read_text());assert z['owned'] is True and z['browser_closed'] is True and z['all_backend_children_reaped'] is True and type(z['pids']) is list and all(type(x)is int and x>0 for x in z['pids'])
 for p in root.rglob('*'):regular(p,p.is_dir())
 shutil.rmtree(root);assert not root.exists() and not root.is_symlink();print('PASS exact owned scratch absent')
else:raise AssertionError('mode')
