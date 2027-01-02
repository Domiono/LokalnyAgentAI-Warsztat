"""Authorized Windows only, actual exact assembled portable file, never upload product."""
import argparse,hashlib,json,os,platform,re,stat,subprocess,tempfile,zipfile
from pathlib import Path
import binding077 as B
from package_common077 import *
STAGES=frozenset(('interpreter','imports','vc_runtime','source_templates','dpapi','state_owner','http_page','http_unauthorized','http_chat_history','http_calculation','browser_local_scope','memory_provenance','geometry_status','geometry_enable','geometry_prepare','geometry_select','geometry_export','geometry_repeat_held','geometry_final','cleanup','llama_version','sd_help','network_audit','constructor_scope'))
def diagnostic_record(code,stdout,stderr):
 # Never expose raw child stdout/stderr or arbitrary exception messages.
 info={'exit_code':code,'stdout_bytes':len(stdout),'stdout_sha256':sha(stdout),'stderr_bytes':len(stderr),'stderr_sha256':sha(stderr),'stage':'unobserved'}
 if len(stderr)<=65536:
  for line in stderr.splitlines():
   if not line.startswith(b'BOB077_DIAG ') or len(line)>4096:continue
   try:
    d=json.loads(line[len(b'BOB077_DIAG '):],object_pairs_hook=unique)
    need(set(d)=={'stage','exception_type','frames'} and d['stage'] in STAGES and re.fullmatch('[A-Za-z0-9_]{1,80}',d['exception_type']),'diagnostic structure')
    need(type(d['frames'])==list and len(d['frames'])<=8,'diagnostic bounds')
    for f in d['frames']:need(set(f)=={'file','line'} and re.fullmatch(r'[A-Za-z0-9_ .-]{1,80}\.py',f['file']) and type(f['line'])==int and 1<=f['line']<=100000,'diagnostic frame')
    info.update(d)
   except (ValueError,TypeError,KeyError):pass
 return info
def main(a):
 delivery_bound();need(os.name=='nt' and platform.machine().lower() in ('amd64','x86_64'),'HOLD: authorized real x64 Windows required; no Linux PE execution')
 need(a.archive.name==B.ARCHIVE and a.archive.is_file() and a.proof.is_file(),'actual assembled archive/proof needed')
 need(re.fullmatch('[a-f0-9]{64}',a.package_sha) and re.fullmatch('[a-f0-9]{64}',a.proof_sha),'root reviewed actual archive/proof digests')
 need(a.package_sha==B.EXACT_RELEASE_ZIP and a.proof_sha==B.EXACT_RECONSTRUCTED_PROOF,'exact prior delivered outer and reconstructed proof required before PE')
 plan=load_json(a.plan,B.PLAN);selected=validate_plan(plan);proof=load_json(a.proof,a.proof_sha)
 independent=proof_for(a.archive,selected,ephemeral=True);need(independent==proof,'exact complete ephemeral ZIP proof independently verified')
 rows=proof['members'];before=file_digest(a.archive);need(before==(proof['package_bytes'],a.package_sha),'actual assembled ZIP digest')
 with tempfile.TemporaryDirectory(prefix='bobpack077-') as td:
  root=Path(td).resolve();scratch=root/'qa';scratch.mkdir()
  with zipfile.ZipFile(a.archive) as z:
   names=z.namelist();need(names==sorted(rows) and len(names)==len(set(names)) and not z.comment,'exact package order/scope')
   for i in z.infolist():
    n=i.filename;r=rows[n];need(safe(n) and not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1 and i.file_size==r['bytes'] and f'{i.CRC:08x}'==r['CRC32'],'ZIP metadata')
    dest=root.joinpath(*n.split('/'));dest.parent.mkdir(parents=True,exist_ok=True)
    h=hashlib.sha256();count=0
    with z.open(i) as f,dest.open('xb') as w:
     for block in iter(lambda:f.read(1024*1024),b''):count+=len(block);need(count<=r['bytes'],'member grew');h.update(block);w.write(block)
    need((count,h.hexdigest())==(r['bytes'],r['sha256']),'extraction SHA/CRC')
   need(z.testzip() is None,'full CRC')
  app=root/B.PREFIX.rstrip('/')
  # Explicit fresh synthetic profile, no ambient tokens/proxies, no downloads.
  home=scratch/'home';local=scratch/'local';roam=scratch/'roam';tmp=scratch/'tmp'
  for d in (home,local,roam,tmp):d.mkdir()
  env={k:os.environ[k] for k in ('SystemRoot','WINDIR','COMSPEC','SYSTEMDRIVE','PROCESSOR_ARCHITECTURE') if k in os.environ}
  env.update(USERPROFILE=str(home),HOME=str(home),APPDATA=str(roam),LOCALAPPDATA=str(local),TEMP=str(tmp),TMP=str(tmp),PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
  try:
   r=subprocess.run([str(app/'python/python.exe'),str(Path(__file__).with_name('embedded_smoke077.py').resolve()),str(app),str(scratch)],cwd=str(app),env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
  except subprocess.TimeoutExpired as e:
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME_TIMEOUT','diagnostic':diagnostic_record(-1,e.stdout or b'',e.stderr or b'')},sort_keys=True),flush=True);raise ValueError('embedded runtime timeout') from None
  if not (r.returncode==0 and 0<len(r.stdout)<=65536 and len(r.stderr)<=65536):
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME','diagnostic':diagnostic_record(r.returncode,r.stdout,r.stderr)},sort_keys=True),flush=True);raise ValueError('embedded runtime HOLD')

  try:
   result=json.loads(r.stdout.decode('utf-8'),object_pairs_hook=unique)
   need(result['status']=='PASS_ACTUAL_EXTRACTED_WINDOWS_PORTABLE_RUNTIME','embedded runtime status')
  except (ValueError,TypeError,KeyError,UnicodeError):
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME_RESULT','diagnostic':diagnostic_record(r.returncode,r.stdout,r.stderr)},sort_keys=True),flush=True);raise ValueError('embedded runtime result HOLD') from None
  for n,row in rows.items():need(file_digest(root.joinpath(*n.split('/')))==(row['bytes'],row['sha256']),'selected extracted bytes changed')
 need(file_digest(a.archive)==before,'package changed')
 print(json.dumps({'status':'PASS_EXACT_ACTUAL_WINDOWS_PORTABLE_RUNTIME','head':B.HEAD,'tree':B.TREE,'package_sha256':a.package_sha,'package_proof_sha256':a.proof_sha,'member_count':len(rows),'all_extracted_sha_crc':True,'all_extracted_rechecked':True,'runtime':result,'payload_uploaded':False,'model_downloaded':False},sort_keys=True,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('archive','proof','plan'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--package-sha',required=True);p.add_argument('--proof-sha',required=True);main(p.parse_args())
