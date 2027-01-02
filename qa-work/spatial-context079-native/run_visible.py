"""Bounded fixture runner: no raw exception/messages/paths emitted, no broad child kill."""
import json,sys,subprocess,time,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;platform,proof,*args=sys.argv[1:];assert platform in ('android','windows');proof=Path(proof).resolve(strict=True);assert proof.is_dir() and not proof.is_symlink();fixture=D/platform/('native_context079.py' if platform=='android' else 'browser_context079.py');assert fixture.is_file() and not fixture.is_symlink();budget=360 if platform=='android' else 240
CHILD=r'''
import json,sys,traceback,runpy
from pathlib import Path
fixture=Path(sys.argv[1]).resolve(strict=True);fail=Path(sys.argv[2]);sys.argv=[str(fixture)]+sys.argv[3:];sys.path[0]=str(fixture.parent)
try:runpy.run_path(str(fixture),run_name='__main__')
except BaseException as e:
 frames=[]
 for fr,line in traceback.walk_tb(e.__traceback__):
  p=Path(fr.f_code.co_filename)
  if p.resolve()==fixture:frames.append({'source':fixture.name,'line':line})
  elif p.name in ('android_controls.py','android_input065.py','host_stream_zero079.py','geometry_gui070.py','node_windows_pin070.py','geometry_package070.py'):frames.append({'source':p.name,'line':line})
 kind=type(e).__name__;allowed={'AssertionError','RuntimeError','TimeoutError','CalledProcessError','ValueError','TypeError','OSError','FileNotFoundError','FileExistsError','PermissionError','ImportError','ModuleNotFoundError','Error','KeyboardInterrupt','SystemExit'}
 fail.write_text(json.dumps({'status':'HOLD_VISIBLE_FIXTURE_FAILED','exception':kind if kind in allowed else 'OtherException','frames':frames[:20]},sort_keys=True));raise SystemExit(1) from None
'''
log=proof/'visible-private.log';fail=proof/'first-failure.json';report=proof/'runner-proof.json';assert not any(p.exists() or p.is_symlink() for p in (log,fail,report));start=time.monotonic();timed_out=False
with log.open('xb') as f:
 p=subprocess.Popen([sys.executable,'-B','-c',CHILD,str(fixture),str(fail),*args],stdout=f,stderr=subprocess.STDOUT)
 try:rc=p.wait(timeout=budget)
 except subprocess.TimeoutExpired:
  timed_out=True;p.kill();rc=p.wait(timeout=10) # only exact directly owned fixture; owner guard must HOLD if descendants not proven reaped
elapsed=time.monotonic()-start;assert log.stat().st_size<=2*1024*1024;b=log.read_bytes();marker=b'PASS_NATIVE_CONTEXT079';passed=rc==0 and not timed_out and elapsed<=budget and b.count(marker)==1 and not fail.exists()
result={'status':'PASS_BOUNDED_VISIBLE_FIXTURE' if passed else 'HOLD_BOUNDED_VISIBLE_FIXTURE','platform':platform,'returncode':rc,'timeout':timed_out,'elapsed_seconds':elapsed,'budget_seconds':budget,'actual_success_marker':b.count(marker),'raw_log_bytes':len(b),'raw_log_sha256':hashlib.sha256(b).hexdigest(),'raw_log_emitted':False,'fixture_process_reaped':p.poll() is not None};report.write_text(json.dumps(result,sort_keys=True));print(json.dumps(result,sort_keys=True),flush=True);raise SystemExit(0 if passed else 1)
