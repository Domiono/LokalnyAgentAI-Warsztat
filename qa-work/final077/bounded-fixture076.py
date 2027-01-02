"""QA only: execute exact frozen synthetic fixture; no raw failure output."""
import contextlib,hashlib,io,json,os,pathlib,runpy,sys,traceback
EXPECTED={'qa-work/research-combined076/windows076.py': 'e829acc67bd4976179ac912cd9282bfcb7c48281b5107cdaddd8431dab696339', 'qa-work/table-identity076/windows076.py': '1dfde51118b0fce387209f447f9df1459c0979331ebdfb83a62d04eab3413f96', 'qa-work/docx-picker076/browser076.py': 'b09b1b99e484bc9adcc1627d0a55e1e40eb461ed671abec796ce241b7d36cc40', 'qa-work/constructor076/test_selected076.py': '38b625ce120510c19e274290b391d3606b704b0b329f017877fa3d23540d790f', 'qa-work/constructor076/browser_selected076.py': 'b0dd732bc29b6ad76fc4a9bb3353b770d02a0747a9dc17dd7f82a07c4db5f9cf'}
class Bounded(io.StringIO):
 def write(self,s):
  if self.tell()+len(s)>1048576:raise RuntimeError('bounded output exceeded')
  return super().write(s)
root=pathlib.Path(os.environ['RUNNER_TEMP'],'bob-final-exact').resolve(strict=True)
proof=pathlib.Path(os.environ['GITHUB_WORKSPACE'],'result','native-runtime').resolve(strict=True)
fixture=pathlib.Path(sys.argv[1]).resolve(strict=True)
rel=fixture.relative_to(root).as_posix()
assert rel in EXPECTED and hashlib.sha256(fixture.read_bytes()).hexdigest()==EXPECTED[rel]
sys.argv=sys.argv[1:];sys.path[0]=str(fixture.parent)
buf,err=Bounded(),Bounded()
try:
 with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(err):
  runpy.run_path(str(fixture),run_name='__main__')
except BaseException as exc:
 kind=type(exc).__name__
 allowed={'AssertionError','ImportError','ModuleNotFoundError','FileNotFoundError','FileExistsError','PermissionError','OSError','ValueError','RuntimeError','TimeoutError','TypeError','AttributeError','SystemExit','TargetClosedError','Error','KeyboardInterrupt'}
 frames=[]
 for f,line in traceback.walk_tb(exc.__traceback__):
  try:k=pathlib.Path(f.f_code.co_filename).resolve().relative_to(root).as_posix()
  except (ValueError,OSError):continue
  if k==rel:frames.append({'source':k,'line':line})
 rec={'state':'HOLD_ORIGINAL_FIXTURE_FAILED','exception_class':kind if kind in allowed else 'OtherException','known_frames':frames[:24],'phase':'exact_fixture'}
 dest=proof/(fixture.parent.name+'-'+fixture.stem+'-failure.txt')
 with dest.open('x',encoding='ascii') as f:json.dump(rec,f,sort_keys=True)
 raise SystemExit(1) from None
# Actual complete fixture stdout consists solely of reviewed synthetic proof.
# Do not release private error stream, even on success.
sys.stdout.write(buf.getvalue())
