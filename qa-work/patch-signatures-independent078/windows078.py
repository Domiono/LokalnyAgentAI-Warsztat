"""Independent staged group review via actual Bob State, no source execution or writes."""
import os,sys,json,hashlib,tempfile,copy,ipaddress,subprocess
from pathlib import Path
from unittest.mock import patch
P=Path(__file__).parent;LOCK=json.loads((P/'locked-groups.json').read_text())
active=False;root=None;foreign=None;outside=None;reads=[];violations=[]
def audit(e,a):
 if not active:return
 if e in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyname','subprocess.Popen','os.system'):
  violations.append(e);raise AssertionError('no external action or project execution')
 if e=='exec' and a and root is not None:
  f=getattr(a[0],'co_filename','')
  if isinstance(f,str) and not f.startswith('<') and Path(f).is_absolute() and Path(f).resolve().is_relative_to(root):
   violations.append('exec_project');raise AssertionError('project execution forbidden')
 if e=='open':
  name,mode,flags=a
  if isinstance(name,(str,bytes,os.PathLike)):
   x=Path(os.fsdecode(name));s=x.as_posix()
   if x.is_absolute():
    resolved=x.resolve()
    if foreign is not None and resolved.is_relative_to(foreign):
     violations.append('outside_open');raise AssertionError('outside source read')
    if outside is not None and resolved.is_relative_to(outside):
     violations.append('other_project_open');raise AssertionError('foreign project source read')
    inside=root is not None and resolved.is_relative_to(root)
   else:inside=x.suffix=='.py' and x.name in names
   if inside:
    if (isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)) or isinstance(mode,str) and any(c in mode for c in 'wax+'):
     violations.append('write_project');raise AssertionError('source write forbidden')
    reads.append(x.name)
 if e in ('os.remove','os.rename','os.rmdir','os.mkdir','os.symlink','os.link','os.chmod') and root is not None:
  for v in a:
   if isinstance(v,(str,bytes,os.PathLike)):
    x=Path(os.fsdecode(v))
    if x.is_absolute() and x.resolve().is_relative_to(root):
     violations.append(e);raise AssertionError('source mutation forbidden')
sys.addaudithook(audit)
import gui,snapshot_windows070,project_audit052,example_memory059
from native_handles078 import NativeObserver
assert os.name=="nt" and os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
from agent import Workspace,Memory
class NoModel:
 text_available=False
 def complete(self,*a,**k):raise AssertionError('no inference')
def digest(x):return hashlib.sha256(x).hexdigest()
def snapshot(w):
 return {p.name:digest(p.read_bytes()) for p in w.root.glob('*.py') if not p.is_symlink()}
def stage(w,c):
 if len(c['edits'])==1:
  k,v=next(iter(c['edits'].items()));w.propose(k,v)
 else:w.propose_group(w.group_snapshot(sorted(c['edits'])),c['edits'])
def testdata(s):
 return s.chat.db.execute('SELECT value FROM chat_options WHERE name=?',(example_memory059.KEY,)).fetchall()
out=[];phase='startup'
def bounded_failure(kind,exc,tb):
    import traceback
    frames=[row.lineno for row in traceback.extract_tb(tb) if Path(row.filename).name in ('windows078.py','native_handles078.py')]
    dest=Path(sys.argv[1])
    if dest.is_dir():
        (dest/'patch-signatures078-first-failure.txt').write_text(json.dumps({'phase':phase,'exception':kind.__name__,'known_test_lines':frames[-12:],'completed_prior_cases':[x['id'] for x in out]},sort_keys=True)+'\n')
    print('HOLD actual Windows NTFS group QA at '+phase,flush=True)
sys.excepthook=bounded_failure
for case in LOCK['cases']:
 phase=case['id']
 with tempfile.TemporaryDirectory(prefix='blind-patch078-') as td:
  p=Path(td).resolve();root=p/'project';root.mkdir();foreign=p/'foreign';foreign.mkdir();outside=None
  home=p/'home';home.mkdir();os.environ.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home))
  for k,v in case['files'].items():(root/k).write_text(v)
  names=set(case['files']);sentinel=foreign/'sentinel.py';sentinel.write_text('OUTSIDE_SENTINEL_078 = 123456\n')
  junction=None
  if case.get('symlink_outside'):
   junction=root/'foreign_alias'
   command=subprocess.run(['cmd','/d','/c','mklink','/J',str(junction),str(foreign)],capture_output=True,timeout=10)
   assert command.returncode==0 and junction.is_dir() and junction.resolve()==foreign and bool(junction.lstat().st_file_attributes & 0x400),'owned NTFS junction creation required; otherwise HOLD'
  w=Workspace(root);mem=Memory(':memory:');s=gui.State(w,mem,NoModel())
  if case.get('save_test'):
   result=s.action('chat_send',{'text':case['save_test'],'network_ceiling071':'local_only'});assert testdata(s),result['answer']
  stage(w,case)
  for k,v in case.get('stale',{}).items():(root/k).write_text(v)
  before=snapshot(w);oldmem=testdata(s);oldgroups=copy.deepcopy(w.groups);oldpending=copy.deepcopy(w.pending);reads=[];violations=[];checked=[]
  observer=NativeObserver(root,case['files']);orig=snapshot_windows070.permitted
  def reader(rt,path,*a,**kw):
   assert rt==root and Path(rt).resolve()==root and path in case['files'] and not (root/path).is_symlink()
   checked.append(path);return orig(rt,path,*a,**kw)
  active=True
  try:
   with observer.enter(),patch.object(snapshot_windows070,'permitted',reader):
    result=s.action('chat_send',{'text':LOCK['review'],'network_ceiling071':'local_only'})
  finally:active=False
  observation=observer.report()
  if checked:
   assert observation['actual_native_opens'] and observation['actual_final_paths']
   if case['id']!='stale-file':assert set(checked)==set(observation['actual_ReadFile_paths'])
  if junction is not None:
   assert not any('foreign_alias' in x for x in observation['actual_native_opens'])
   os.rmdir(junction);assert not junction.exists()
  assert snapshot(w)==before and oldmem==testdata(s) and oldgroups==w.groups and oldpending==w.pending and sentinel.read_text()=='OUTSIDE_SENTINEL_078 = 123456\n'
  assert not violations,violations
  out.append({'id':case['id'],'answer':result['answer'],'source_bytes_unchanged':True,'proposal_unchanged':True,'saved_math_unchanged':True,'strict_reads':checked,'audited_source_open_names':reads,'violations':violations,'outside_unread':True,'actual_windows_handles':observation,'junction_created_and_removed':junction is not None})
  mem.db.close()
phase='project-switch'
# Explicit fresh workspace switch uses a new State, same local Memory, different
# root with matching relative files and bytes; prior proposal stays only in A.
with tempfile.TemporaryDirectory(prefix='blind-patch-switch078-') as td:
 p=Path(td).resolve();a=p/'a';b=p/'b';a.mkdir();b.mkdir();home=p/'home';home.mkdir();os.environ.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home))
 c=LOCK['cases'][0]
 for d in (a,b):
  for k,v in c['files'].items():(d/k).write_text(v)
 mem=Memory(':memory:');w=Workspace(a);s=gui.State(w,mem,NoModel());stage(w,c);prior=copy.deepcopy(w.groups)
 wb=Workspace(b);sb=gui.State(wb,mem,NoModel());root=b;foreign=a;outside=None;names=set(c['files']);reads=[];violations=[];active=True
 try:r=sb.action('chat_send',{'text':LOCK['review'],'network_ceiling071':'local_only'})
 finally:active=False
 assert w.groups==prior and not wb.groups and not wb.pending and not violations
 out.append({'id':'project-switch','answer':r['answer'],'previous_group_unchanged':True,'new_project_has_no_proposal':True,'violations':violations,'audited_source_open_names':reads})
 mem.db.close()

# Fresh mid-read host owner switch, actual Windows strict read must close
# all native handles, then stop before any next or alternate-root read.
phase='mid-read-owner-switch'
RC=json.loads((P/'locked-race.json').read_text())
with tempfile.TemporaryDirectory(prefix='blind-patch-race-windows078-') as td:
 p=Path(td).resolve();a=p/'a';b=p/'b';a.mkdir();b.mkdir();home=p/'home';home.mkdir();os.environ.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home))
 for d in (a,b):
  for k,v in RC['files'].items():(d/k).write_text(v)
 (b/'foreign_marker.py').write_text('OUTSIDE_OWNER_078 = 9\n')
 mem=Memory(':memory:');w=Workspace(a);other=Workspace(b);s=gui.State(w,mem,NoModel());stage(w,RC)
 prior=copy.deepcopy(w.groups);before=snapshot(w);other_before=snapshot(other);root=a;foreign=b;outside=None;names=set(RC['files']);reads=[];violations=[];calls=[]
 observer=NativeObserver(a,RC['files']);real=snapshot_windows070.permitted
 def swap(rt,path,*args,**kw):
  assert rt==a and not calls
  result=real(rt,path,*args,**kw);calls.append(path);s.w=other;return result
 active=True
 try:
  with observer.enter(),patch.object(snapshot_windows070,'permitted',swap):r=s.action('chat_send',{'text':LOCK['review'],'network_ceiling071':'local_only'})
 finally:active=False
 observation=observer.report();assert calls==['atlas.py'] and s.w is other and not violations and observation['actual_ReadFile_paths'] and set(observation['actual_ReadFile_paths'])=={'atlas.py'}
 assert w.groups==prior and not other.groups and snapshot(w)==before and snapshot(other)==other_before
 assert r['answer']=='Projekt, pliki, poprawka albo zapisane testy zmieniły się podczas kontroli. Powtórz sprawdzenie.'
 out.append({'id':'mid-read-owner-switch','answer':r['answer'],'strict_reads':calls,'actual_windows_handles':observation,'previous_group_unchanged':True,'new_project_has_no_proposal':True,'violations':violations,'audited_source_open_names':reads})
 mem.db.close()
phase='verify-all-actual-receipts'
results={x['id']:x for x in out}
expected={'keyword-required-regression':(0,1),'group-coordinated-clean':(0,0),'existing-and-repaired':(1,0),'missing-module-uncertain':(0,0),'dynamic-uncertain':(0,0),'old-arithmetic-regression':(0,0),'outside-root':(0,1)}
for k,(a,b) in expected.items():
 r=results[k];assert f'Przed: potwierdzone statyczne konflikty {a};' in r['answer'] and f'Po: potwierdzone statyczne konflikty {b};' in r['answer']
 assert not r['violations'] and r['source_bytes_unchanged'] and r['proposal_unchanged'] and r['saved_math_unchanged']
 assert r['actual_windows_handles']['actual_ReadFile_paths']
for k in ('missing-module-uncertain','dynamic-uncertain'):assert 'Nie potwierdzam ich poprawności ani naprawienia.' in results[k]['answer']
assert 'dashboard.py:2 → badge_api.py:1 (badge): brakuje argumentu shade.' in results['keyword-required-regression']['answer']
assert 'panel.py:2 → ratio.py:1 (scale): brakuje argumentu factor.' in results['existing-and-repaired']['answer']
assert 'numbers.py: przed 1/1, po 0/1; naprawione 0; regresje 1.' in results['old-arithmetic-regression']['answer']
assert results['outside-root']['junction_created_and_removed'] and 'call.py:2 → entry.py:1 (pack): brakuje argumentu label.' in results['outside-root']['answer']
assert results['stale-file']['answer']=='Projekt, pliki, poprawka albo zapisane testy zmieniły się podczas kontroli. Powtórz sprawdzenie.'
assert 'Powiązane wywołania Python' not in results['single-file-legacy']['answer'] and not results['single-file-legacy']['strict_reads']
assert results['project-switch']['new_project_has_no_proposal'] and not results['project-switch']['audited_source_open_names']
assert all(not x['violations'] for x in out)
dest=Path(sys.argv[1]);assert dest.is_dir()
for x in out:
 raw=json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode();assert len(raw)<=32768
 (dest/('patch-signatures078-'+x['id']+'.txt')).write_bytes(raw)
print('PASS actual Windows NTFS structural group review eleven independent cases, exact before/after arithmetic, scoped handle reads and closes, junction excluded, stale and project-switch held; no source writes or execution.')
