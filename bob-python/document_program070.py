"""HOLD: exact reviewed document-source build adapter. No arbitrary code or install."""
import hashlib,io,json,re,zipfile,subprocess,tempfile,zlib,stat
from pathlib import Path
import document_graph070 as g
from docx_program069 import toolchain
KIND='document_flow070';STEM='Bob-Document'
NAMES={'AndroidManifest.xml','assets/goal.json','README.txt','src/pl/bob/docxviewer/DocxReader.java','src/pl/localagent/ai/CsvCheck053.java','src/pl/localagent/ai/DocumentFlow.java','src/pl/localagent/ai/DocumentFlowActivity.java'}
source_goal=g.source_goal
def package_for(goal):g.compile_goal(goal);return 'pl.bob.document.f'+g.sha(g.canonical(goal))[:12]
def build_archive(raw):
 goal=source_goal(raw)
 if goal is None:raise ValueError('Niepotwierdzone źródła dokumentu.')
 from app_build069 import build_verified
 tc=toolchain()
 built=build_verified(raw,NAMES,package_for(goal),KIND,STEM,tc)
 if inspect_built(built,raw,tc) is None:raise ValueError('Niepotwierdzony wynik kompilacji.')
 return built
def inspect_built(built,expected_source,tc=None):
 return inspect_fixed_built(built,expected_source,tc,source_goal,package_for,KIND,STEM,"pl.localagent.ai.DocumentFlowActivity")
def inspect_fixed_built(built,expected_source,tc,source_check,package_check,kind,stem,activity,*,asset_check=None):
 # Independent signed/badging verification uses locally configured trusted
 # tools only; metadata from a ZIP alone is not considered cryptographic proof.
 try:
  if tc is None:tc=toolchain()
  if tc is None or type(built)is not bytes or not 22<=len(built)<=8*1024*1024:return None
  goal=source_check(expected_source)
  if goal is None:return None
  pkg=package_check(goal)
  with zipfile.ZipFile(io.BytesIO(built)) as z:
   expected={stem+'.apk',stem+'-source.zip','build-proof.json'}
   if len(z.namelist())!=len(expected) or set(z.namelist())!=expected or any(i.file_size>2*1024*1024 or i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1 or i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) for i in z.infolist()):return None
   if z.read(stem+'-source.zip')!=expected_source:return None
   apk=z.read(stem+'.apk');proof=json.loads(z.read('build-proof.json'))
  fixed={'kind':kind,'source_sha':g.sha(expected_source),'apk_sha':g.sha(apk),'package':pkg,'version_code':1,'version_name':'1.0','build_tools':'36.0.0','platform':35,'signature_verified':True,'test_key_ephemeral':True,'installed':False,'device_tested':False,'permissions':[]}
  if type(proof)is not dict or set(proof)!=set(fixed)|{'java_version','certificate_sha'} or any(type(proof[k]) is not type(v) or proof[k]!=v for k,v in fixed.items()):return None
  if type(proof['java_version'])is not str or not 1<=len(proof['java_version'])<=200 or type(proof['certificate_sha'])is not str or not re.fullmatch('[a-fA-F0-9]{64}',proof['certificate_sha']):return None
  with zipfile.ZipFile(io.BytesIO(apk)) as app:
   if len(set(app.namelist()))!=len(app.namelist()) or not {'AndroidManifest.xml','classes.dex','assets/goal.json'}.issubset(app.namelist()):return None
   if app.getinfo('assets/goal.json').file_size>8192 or app.read('assets/goal.json')!=(g.canonical(goal) if asset_check is None else asset_check(goal)):return None
   if any(n.endswith('.jar') or n.endswith('.java') or n.startswith('lib/') for n in app.namelist()):return None
  with tempfile.TemporaryDirectory(prefix='bob-document-check-') as td:
   path=Path(td)/'app.apk';path.write_bytes(apk)
   def run(*cmd):return subprocess.run([str(x) for x in cmd],cwd=td,check=True,capture_output=True,timeout=60).stdout.decode('utf-8','strict')
   cert=run(tc['java'],'-jar',tc['signer'],'verify','--print-certs',path)
   actual=next((x.split(':',1)[1].strip() for x in cert.splitlines() if x.startswith('Signer #1 certificate SHA-256 digest:')),None)
   if actual!=proof['certificate_sha']:return None
   bad=run(tc['aapt2'],'dump','badging',path)
   if f"package: name='{pkg}' versionCode='1' versionName='1.0'" not in bad or 'uses-permission:' in bad or f"launchable-activity: name='{activity}'" not in bad:return None
   run(tc['zipalign'],'-c','4',path)
  return apk,proof
 except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,zlib.error,UnicodeError,subprocess.SubprocessError):return None
