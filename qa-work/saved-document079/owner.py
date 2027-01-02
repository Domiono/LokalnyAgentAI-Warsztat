"""Owned temp root only. No cleanup of a preexisting path or unknown guest."""
import json,os,sys,stat,subprocess,shutil
from pathlib import Path
rt=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);assert rt!=Path('/')
p=rt/'bob-saved-document079-qa';marker=p/'owner.json'
def identity():
 s=p.lstat();assert stat.S_ISDIR(s.st_mode) and not p.is_symlink() and p.resolve()==p
 return {'head':os.environ['GITHUB_SHA'],'run':os.environ['GITHUB_RUN_ID'],'job':os.environ['GITHUB_JOB'],'dev':s.st_dev,'ino':s.st_ino}
def verify():
 assert marker.is_file() and not marker.is_symlink() and json.loads(marker.read_text())==identity()
mode=sys.argv[1]
if mode=='create':
 assert not p.exists() and not p.is_symlink();p.mkdir(mode=0o700);marker.write_text(json.dumps(identity(),sort_keys=True));print('PASS exclusive owned scratch')
elif mode=='check':verify()
elif mode=='cleanup':
 if not p.exists() and not p.is_symlink():print('No owned scratch exists');sys.exit(0)
 verify()
 if (p/'guest-started').exists():
  f=p/'guest-reaped';assert f.is_file() and not f.is_symlink() and f.read_text()=='PASS exact owned emulator reaped\n'
  adb=Path(os.environ['ANDROID_HOME'])/'platform-tools/adb';assert adb.is_file() and not adb.is_symlink()
  result=subprocess.run([str(adb),'devices'],capture_output=True,check=True,timeout=20);assert 'emulator-5554' not in result.stdout.decode()
 assert all(not x.exists() and not x.is_symlink() for x in (p/'android-user',p/'android-avd'))
 shutil.rmtree(p);assert not p.exists() and not p.is_symlink();print('PASS exact owned scratch removed')
else:raise AssertionError('mode')
