"""Exact disposable Windows root identity; no preexisting or reparse path cleanup."""
import os,sys,json,stat,shutil
from pathlib import Path
rt=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);assert rt!=Path(rt.anchor)
p=rt/'bob-axis-editor078-native';marker=p/'owned.json'
def regular(path,isdir=True):
 st=path.lstat();assert not path.is_symlink() and not getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024) and (stat.S_ISDIR(st.st_mode) if isdir else stat.S_ISREG(st.st_mode));assert path.resolve(strict=True)==path;return st
def identity():
 st=regular(p);return {'head':os.environ['GITHUB_SHA'],'run':os.environ['GITHUB_RUN_ID'],'job':os.environ['GITHUB_JOB'],'dev':st.st_dev,'ino':st.st_ino}
def verify():
 regular(marker,False);assert json.loads(marker.read_text())==identity()
mode=sys.argv[1]
if mode=='create':
 assert not p.exists() and not p.is_symlink();p.mkdir();marker.write_text(json.dumps(identity(),sort_keys=True));print('PASS exclusive owned disposable Windows root')
elif mode=='check':verify()
elif mode=='cleanup':
 if not p.exists() and not p.is_symlink():print('No owned scratch exists');sys.exit(0)
 verify()
 # A fixture launch whose browser/children weren't confirmed reaped cannot be cleaned up by guessing.
 runtime=p/'axis-editor078-native'/'qa-runtime';started=runtime/'native-started.json';stopped=runtime/'native-reaped.json'
 if started.exists() or started.is_symlink():
  regular(started,False);regular(stopped,False);z=json.loads(stopped.read_text());assert z['browser_closed'] is True and z['all_reaped'] is True and all(x['reaped'] is True for x in z['children'])
 for path in p.rglob('*'):regular(path,path.is_dir())
 shutil.rmtree(p);assert not p.exists() and not p.is_symlink();print('PASS exact owned scratch absent')
else:raise AssertionError('mode')
