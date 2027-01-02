"""Actual Windows native root replacement/open-gap. No mocked WinDLL/OS handles."""
import os,subprocess,tempfile,json,hashlib,sys
from pathlib import Path
from unittest.mock import patch
from snapshot_windows070 import permitted,Hold
assert os.name=='nt'
def identity(p):
 st=p.stat(follow_symlinks=False);return st.st_dev,st.st_ino
with tempfile.TemporaryDirectory(prefix='callgraph-win073-') as td:
 p=Path(td).resolve(strict=True);root=p/'root';root.mkdir();(root/'source.py').write_bytes(b'old source');outside=p/'outside';outside.mkdir();sentinel=outside/'source.py';sentinel.write_bytes(b'foreign synthetic')
 expected=identity(root);assert permitted(root,'source.py',expected_root=expected)[0]==b'old source'
 root.rename(p/'former');root.mkdir();(root/'source.py').write_bytes(b'replacement');events=[]
 try:permitted(root,'source.py',expected_root=expected,checkpoint=events.append);raise AssertionError('replacement accepted')
 except Hold:pass
 assert not events;(root/'source.py').unlink();root.rmdir()
 out=subprocess.run(['cmd','/d','/c','mklink','/J',str(root),str(outside)],capture_output=True,timeout=10);assert out.returncode==0,out.stderr
 try:
  try:permitted(root,'source.py',expected_root=expected,checkpoint=events.append);raise AssertionError('junction accepted')
  except Hold:pass
  assert not events
 finally:os.rmdir(root);(p/'former').rename(root)
 assert sentinel.read_bytes()==b'foreign synthetic' and (root/'source.py').read_bytes()==b'old source'
 # Deterministic OS action in actual preflight stat -> native open gap. No
 # mocked Windows handles: the first exact expected_root stat returns genuine
 # old identity, then replace directory using real NTFS rename. A second real
 # stat while CreateFileW no-delete handle held must show replacement identity;
 # provider must HOLD before root-opened/directory-opened/file-opened/read.
 replacement=p/'replacement';replacement.mkdir();(replacement/'source.py').write_bytes(b'replacement source');new_ident=identity(replacement);assert new_ident!=expected
 real_stat=Path.stat;observed=[];swapped=False
 def race_stat(self,*args,**kwargs):
  global swapped
  st=real_stat(self,*args,**kwargs)
  caller=sys._getframe(1)
  if self==root and caller.f_code.co_name=='selected_identity' and caller.f_globals.get('__name__')=='snapshot_windows070':
   observed.append((st.st_dev,st.st_ino))
   if len(observed)==1:
    assert observed[0]==expected
    root.rename(p/'held-original');replacement.rename(root);swapped=True
  return st
 try:
  with patch.object(Path,'stat',race_stat):
   try:permitted(root,'source.py',expected_root=expected,checkpoint=events.append);raise AssertionError('open-gap replacement accepted')
   except Hold:pass
  assert swapped and observed==[expected,new_ident],('native post-open identity not reached',observed)
  assert not events,events
 finally:
  if swapped:root.rename(replacement);(p/'held-original').rename(root)
 assert identity(root)==expected and identity(replacement)==new_ident
 assert (replacement/'source.py').read_bytes()==b'replacement source'
 # On held root directory actual Windows normally blocks rename; if permitted,
 # only a Hold is accepted, not reading a replacement root.
 moved=[]
 def race(event):
  if event!='root-opened':return
  try:root.rename(p/'moved');moved.append('moved')
  except OSError:moved.append('blocked')
 try:
  try:
   data=permitted(root,'source.py',expected_root=expected,checkpoint=race)[0]
   assert moved==['blocked'] and data==b'old source'
  except Hold:assert moved==['moved']
 finally:
  if moved==['moved']:(p/'moved').rename(root)
 assert (root/'source.py').read_bytes()==b'old source' and sentinel.read_bytes()==b'foreign synthetic'
 print(json.dumps({'status':'PASS_ACTUAL_WINDOWS_EXPECTED_ROOT','native_windows':True,'valid_bound_read':True,'replacement_preflight_hold':True,'junction_preflight_hold':True,'open_gap_native_post_identity_reached':True,'open_gap_checkpoint_events':events,'open_gap_held_before_child_or_file':True,'live_root_rename':moved[0],'original_sha':hashlib.sha256(b'old source').hexdigest(),'replacement_sha':hashlib.sha256(b'replacement source').hexdigest(),'outside_sha':hashlib.sha256(b'foreign synthetic').hexdigest(),'originals_unchanged':True},sort_keys=True))
