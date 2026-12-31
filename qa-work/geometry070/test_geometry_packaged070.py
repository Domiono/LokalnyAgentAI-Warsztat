"""Actual Linux synthetic licensed package checks, no Windows executable/model run.
Pass one already verified official ZIP and a pinned Manifold source directory.
"""
import json,os,shutil,sys,tempfile,hashlib
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
import launch,geometry_gui070 as g,node_windows_pin070 as n
from geometry_package070 import verify_geometry_package,packaged_layout,DEPS,ENGINE
from geometry_desktop_review070 import LocalRuntime,Review,file_sha
from geometry_ui_cases070 import CASES
from geometry_ui_verify070 import verify
assert os.name!='nt'
archive=Path(sys.argv[1]).resolve();reference=Path(sys.argv[2]).resolve()
def held(fn):
 try:fn()
 except (OSError,ValueError):return
 raise AssertionError('package tamper accepted')
with tempfile.TemporaryDirectory() as td:
 root=Path(td);app=root/'Bob';app.mkdir();geo=app/'geometry';geo.mkdir()
 (geo/'geometry.mjs').write_bytes((reference/'geometry.mjs').read_bytes());shutil.copytree(reference/'package',geo/'package')
 runtime=geo/'node-runtime';node=n.provision_local(archive,runtime)
 assert packaged_layout(app)==(runtime,geo/'geometry.mjs')
 for path in [geo/'geometry.mjs',*(geo/'package'/x for x in DEPS),runtime/'LICENSE']:
  raw=path.read_bytes();path.write_bytes(raw+b'\n');held(lambda:packaged_layout(app));path.write_bytes(raw)
 assert packaged_layout(app)==(runtime,geo/'geometry.mjs')
 missing=geo/'package'/'manifold.wasm';raw=missing.read_bytes();missing.unlink();held(lambda:packaged_layout(app));missing.write_bytes(raw)
 extra=geo/'package'/'extra.js';extra.write_text('synthetic');held(lambda:packaged_layout(app));extra.unlink()
 extra=runtime/'extra.dll';extra.write_bytes(b'fake');held(lambda:packaged_layout(app));extra.unlink()
 link=root/'linked';link.symlink_to(app,target_is_directory=True);held(lambda:packaged_layout(link));link.unlink()
 # Actual launcher helper on Linux does not mount Windows runtime or start text.
 project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'untouched')
 s=launch.managed_gui_state(PhotoOnlyModel(),project,str(root/'db.sqlite'),False)
 try:
  assert not hasattr(s,'_geometry070_packaged_root') and g.action(s,'pilot070_geometry_status',{})=={'available':False,'enabled':False}
  held(lambda:g.action(s,'pilot070_geometry_enable',{'confirmation':True}))
  # Synthetic Windows version admission only; exact archive/member/dependency bytes
  # are real on Linux. Do not execute the foreign EXE or claim Windows success.
  s._geometry070_packaged_root=app
  with patch.object(n,'verified_windows_runtime',return_value=(node,n.EXE_SHA)):
   assert g.action(s,'pilot070_geometry_status',{})=={'available':True,'enabled':False}
   assert g.action(s,'pilot070_geometry_enable',{'confirmation':True})=={'enabled':True}
   p=geo/'package'/'manifold.js';raw=p.read_bytes();p.write_bytes(raw+b'bad')
   assert g.action(s,'pilot070_geometry_status',{})=={'available':False,'enabled':False}
   held(lambda:g.action(s,'pilot070_geometry_enable',{'confirmation':True}))
   p.write_bytes(raw);assert g.action(s,'pilot070_geometry_status',{})=={'available':True,'enabled':False}
  assert (project/'keep.txt').read_bytes()==b'untouched' and len(list(project.iterdir()))==1
 finally:s.m.db.close()
 # Real local Node geometry proves preflight before idle, each generation exact
 # deps, and environment-strip prevents inherited Node require injection.
 local=Path(shutil.which('node')).resolve();rt=LocalRuntime(local,file_sha(local),geo/'geometry.mjs')
 review=Review(rt,enabled=True);scope='a'*64;f=CASES['bored-box'];d,_=review.offer(f,scope,True)
 path=geo/'package'/'package.json';raw=path.read_bytes();path.write_bytes(raw+b'\n');count=[0]
 def idle():count[0]+=1;return True
 held(lambda:review.select(d,scope,explicit=True,confirmed_idle=idle));assert count[0]==0
 path.write_bytes(raw);d,_=review.offer(f,scope,True)
 with patch.dict(os.environ,{'NODE_OPTIONS':'--require=BOB-QA-nonexistent-module','NODE_PATH':'BOB-QA-nonexistent-path'}):
  t,h,png,proof=review.select(d,scope,explicit=True,confirmed_idle=idle)
 ticket=review.begin_export(t,h,scope,True);glb=review.consume_export(ticket,scope,True)
 print(json.dumps(verify(glb,'bored-box','python'),sort_keys=True))
 assert count[0]==1
 print('PASS actual Linux package bytes, missing/tampered/extra/junction-like symlink held, lazy launcher unavailable Linux, simulated Windows-version admission only, tamper disables exact owned review, dependency preflight before idle, real Node sanitized environment, source unchanged; no Windows executable/model run')
