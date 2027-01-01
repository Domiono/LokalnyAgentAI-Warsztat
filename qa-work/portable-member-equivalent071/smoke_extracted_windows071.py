"""Authorized Windows only, actual exact assembled portable file, never upload product."""
import argparse,hashlib,json,os,platform,re,stat,subprocess,tempfile,zipfile
from pathlib import Path
HEAD='06a4453d88844f3fd8e9092c0d3f667f1b8ef180';TREE='a58676523a7608eceee10f4575ce3ae963971ac5';MAP='d6e6ea360d076cdf9a623499a2d52ed01a273284a0498fe04795482a7378e10a';PLAN='c03b11f08d18f83e050e38f9be8340c14723641a20aa9a94c0ba0fe791572b34';PREFIX='LokalnyAgentAI-0.71-Windows-x64/'
def need(c,m):
 if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
 return n,h.hexdigest()
def safe(n):
 return isinstance(n,str) and n.startswith(PREFIX) and 0<len(n)<=250 and '\\' not in n and not any(ord(c)<32 or c in ':<>"|?*' for c in n) and all(t and t not in ('.','..') and not t.endswith((' ','.')) and not re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',t) for t in n.split('/'))
def unique(pairs):
 d={}
 for k,v in pairs:
  need(k not in d,'duplicate JSON field');d[k]=v
 return d
def load_json(p,h):
 raw=p.read_bytes();need(sha(raw)==h,'exact JSON digest');return json.loads(raw,object_pairs_hook=unique)
def verify_scope(plan,proof,package_sha):
 need(plan['head']=='47dc1a18f499ed8e89ed596736668175e5492bb8' and plan['entry_count']==770 and plan['uncompressed_bytes']==220064419,'reviewed selected plan')
 need((proof['head'],proof['tree'],proof['source_manifest_sha256'],proof['plan_sha256'],proof['package_sha256'])==(HEAD,TREE,MAP,PLAN,package_sha),'actual package proof scope')
 need(proof['status']=='PASS_EXACT_WINDOWS_PORTABLE_ZIP' and proof['entry_count']==770 and proof['total_uncompressed_bytes']==220064419,'actual package proof status')
 rows=plan['entries'];values=proof['members']
 need(set(rows)==set(values) and len(rows)==len({n.casefold() for n in rows})==770,'member count/scope')
 for n,row in rows.items():
  v=values[n];need(safe(n) and row['bytes']==v['bytes'] and row['sha256']==v['sha256'] and re.fullmatch('[a-f0-9]{8}',v['CRC32']),'member proof')
 return values
STAGES=frozenset(('interpreter','imports','vc_runtime','source_templates','dpapi','state_owner','http_page','http_unauthorized','http_chat_history','http_calculation','geometry_status','geometry_enable','geometry_prepare','geometry_select','geometry_export','geometry_repeat_held','geometry_final','cleanup','llama_version','sd_help','network_audit'))
EXACT_RELEASE_ZIP='2b5f54894406a38ef9453b6df570cd876600593ccb7d8802b1ab636d78afc566'
EXACT_RECONSTRUCTED_PROOF='54d7dd6e050a8d114525da26a7b443747a94bbab0831454582619c83da47df15'
def diagnostic_record(code,stdout,stderr):
 # Never expose raw child stdout/stderr or arbitrary exception messages.
 info={'exit_code':code,'stdout_bytes':len(stdout),'stdout_sha256':sha(stdout),'stderr_bytes':len(stderr),'stderr_sha256':sha(stderr),'stage':'unobserved'}
 if len(stderr)<=65536:
  for line in stderr.splitlines():
   if not line.startswith(b'BOB071_DIAG ') or len(line)>4096:continue
   try:
    d=json.loads(line[len(b'BOB071_DIAG '):],object_pairs_hook=unique)
    need(set(d)=={'stage','exception_type','frames'} and d['stage'] in STAGES and re.fullmatch('[A-Za-z0-9_]{1,80}',d['exception_type']),'diagnostic structure')
    need(type(d['frames'])==list and len(d['frames'])<=8,'diagnostic bounds')
    for f in d['frames']:need(set(f)=={'file','line'} and re.fullmatch(r'[A-Za-z0-9_ .-]{1,80}\.py',f['file']) and type(f['line'])==int and 1<=f['line']<=100000,'diagnostic frame')
    info.update(d)
   except (ValueError,TypeError,KeyError):pass
 return info
def main(a):
 need(os.name=='nt' and platform.machine().lower() in ('amd64','x86_64'),'HOLD: authorized real x64 Windows required; no Linux PE execution')
 need(a.archive.name=='LokalnyAgentAI-0.71-Windows-x64-portable.zip' and a.archive.is_file() and a.proof.is_file(),'actual assembled archive/proof needed')
 need(re.fullmatch('[a-f0-9]{64}',a.package_sha) and re.fullmatch('[a-f0-9]{64}',a.proof_sha),'root reviewed actual archive/proof digests')
 need(a.package_sha==EXACT_RELEASE_ZIP and a.proof_sha==EXACT_RECONSTRUCTED_PROOF,'exact prior delivered outer and reconstructed proof required before PE')
 plan=load_json(a.plan,PLAN);proof=load_json(a.proof,a.proof_sha);rows=verify_scope(plan,proof,a.package_sha)
 before=digest(a.archive);need(before==(proof['package_bytes'],a.package_sha),'actual assembled ZIP digest')
 with tempfile.TemporaryDirectory(prefix='bobpack071-') as td:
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
  app=root/PREFIX.rstrip('/')
  # Explicit fresh synthetic profile, no ambient tokens/proxies, no downloads.
  home=scratch/'home';local=scratch/'local';roam=scratch/'roam';tmp=scratch/'tmp'
  for d in (home,local,roam,tmp):d.mkdir()
  env={k:os.environ[k] for k in ('SystemRoot','WINDIR','COMSPEC','SYSTEMDRIVE','PROCESSOR_ARCHITECTURE') if k in os.environ}
  env.update(USERPROFILE=str(home),HOME=str(home),APPDATA=str(roam),LOCALAPPDATA=str(local),TEMP=str(tmp),TMP=str(tmp),PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
  try:
   r=subprocess.run([str(app/'python/python.exe'),str(Path(__file__).with_name('embedded_smoke071.py').resolve()),str(app),str(scratch)],cwd=str(app),env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
  except subprocess.TimeoutExpired as e:
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME_TIMEOUT','diagnostic':diagnostic_record(-1,e.stdout or b'',e.stderr or b'')},sort_keys=True),flush=True);raise ValueError('embedded runtime timeout') from None
  if not (r.returncode==0 and 0<len(r.stdout)<=65536 and len(r.stderr)<=65536):
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME','diagnostic':diagnostic_record(r.returncode,r.stdout,r.stderr)},sort_keys=True),flush=True);raise ValueError('embedded runtime HOLD')

  try:
   result=json.loads(r.stdout.decode('utf-8'),object_pairs_hook=unique)
   need(result['status']=='PASS_ACTUAL_EXTRACTED_WINDOWS_PORTABLE_RUNTIME','embedded runtime status')
  except (ValueError,TypeError,KeyError,UnicodeError):
   print(json.dumps({'status':'HOLD_EMBEDDED_RUNTIME_RESULT','diagnostic':diagnostic_record(r.returncode,r.stdout,r.stderr)},sort_keys=True),flush=True);raise ValueError('embedded runtime result HOLD') from None
  for n,row in rows.items():need(digest(root.joinpath(*n.split('/')))==(row['bytes'],row['sha256']),'selected extracted bytes changed')
 need(digest(a.archive)==before,'package changed')
 print(json.dumps({'status':'PASS_EXACT_ACTUAL_WINDOWS_PORTABLE_RUNTIME','head':HEAD,'tree':TREE,'package_sha256':a.package_sha,'package_proof_sha256':a.proof_sha,'member_count':770,'all_extracted_sha_crc':True,'all_extracted_rechecked':True,'runtime':result,'payload_uploaded':False,'model_downloaded':False},sort_keys=True,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('archive','proof','plan'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--package-sha',required=True);p.add_argument('--proof-sha',required=True);main(p.parse_args())
