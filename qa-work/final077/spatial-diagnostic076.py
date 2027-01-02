"""QA-only exact original fixture execution with sanitized failure evidence."""
import hashlib,json,pathlib,runpy,sys,traceback
scratch=pathlib.Path.cwd().resolve(strict=True)
assert scratch.name=='saved-spatial-program-combined076'
fixture=pathlib.Path(sys.argv[1]).resolve(strict=True)
source=scratch/'exact'
assert fixture==source/'qa-work/saved-spatial-program-combined076/browser_lifecycle076.py'
assert hashlib.sha256(fixture.read_bytes()).hexdigest()=='452261ee6d55dcfd7431a2b12f00cf61f8dae93ea0e7db6ab2ca038fb9d78dcb'
sys.argv=sys.argv[1:]
sys.path[0]=str(fixture.parent)
try:
 runpy.run_path(str(fixture),run_name='__main__')
except BaseException as exc:
 known={'qa-work/saved-spatial-program-combined076/browser_lifecycle076.py','bob-python/node_windows_pin070.py','bob-python/geometry_package070.py','bob-python/gui.py','bob-python/private_experience070.py','bob-python/geometry_gui070.py','bob-python/saved_revision076.py','bob-python/revision076.py','bob-python/saved_spatial_gui076.py','bob-python/program_pilot_panel070.py','bob-python/geometry_chat_pilot.py','bob-python/revision_gui076.py'}
 frames=[];fixture_line=None
 for fr,line in traceback.walk_tb(exc.__traceback__):
  try:relative=pathlib.Path(fr.f_code.co_filename).resolve().relative_to(source).as_posix()
  except (ValueError,OSError):continue
  if relative not in known:continue
  if relative=='qa-work/saved-spatial-program-combined076/browser_lifecycle076.py':fixture_line=line
  if len(frames)<24:frames.append({'source':relative,'line':line})
 phase='unresolved'
 if fixture_line is not None:
  phase='imports_or_fixture_lock' if fixture_line<33 else 'runtime_package_or_node' if fixture_line<=37 else 'browser_path_or_owned_workspace' if fixture_line<=42 else 'helper_or_browser_launch' if fixture_line<=196 else 'native_test_or_cleanup'
 allowed={'AssertionError','ImportError','ModuleNotFoundError','FileNotFoundError','FileExistsError','PermissionError','OSError','ValueError','RuntimeError','TimeoutError','CalledProcessError','Error','TypeError','AttributeError','SystemExit','KeyboardInterrupt'}
 kind=type(exc).__name__;kind=kind if kind in allowed else 'OtherException'
 out=scratch/'result';out.mkdir(exist_ok=True)
 assert not out.is_symlink() and out.resolve()==scratch/'result'
 data={'state':'HOLD_ORIGINAL_FIXTURE_FAILED','exception_class':kind,'fixture_line':fixture_line,'phase':phase,'known_frames':frames}
 raw=json.dumps(data,sort_keys=True,separators=(',',':')).encode('ascii');assert len(raw)<8192
 with (out/'early-failure076.json').open('xb') as f:f.write(raw)
 raise SystemExit(1) from None
