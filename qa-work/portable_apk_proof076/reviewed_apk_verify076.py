"""Isolated legacy APK re-verification. No build/install or authority conferred."""
import hashlib,io,zipfile,stat,json,re,subprocess,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
import docx_program069 as docx
import native_calc069 as calc
import native_timer069 as timer
import native_form069 as form
import native_composed_form069 as ledger
import flow_program070 as flow
PROVIDERS={p.KIND:(p,stem) for p,stem in ((docx,'Bob-DOCX'),(calc,'Bob-Calc'),(timer,'Bob-Timer'),(form,'Bob-Form'),(ledger,'Bob-Ledger'),(flow,'Bob-Flow'))}
SHA=lambda b:hashlib.sha256(b).hexdigest()
ANDROID='{http://schemas.android.com/apk/res/android}'
def bounded(raw,limit,partlimit,count):
 if type(raw)is not bytes or not 22<=len(raw)<=limit or raw[-22:-18]!=b'PK\x05\x06' or raw[-2:]!=b'\0\0':raise ValueError('archive bounds')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  infos=z.infolist()
  if not 1<=len(infos)<=count or len({i.filename for i in infos})!=len(infos):raise ValueError('archive count')
  if any(i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1 or i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) or i.file_size>partlimit or not re.fullmatch(r'[A-Za-z0-9._/-]+',i.filename) or any(x in ('','.','..') for x in i.filename.split('/')) for i in infos):raise ValueError('archive member')
  if sum(i.file_size for i in infos)>limit:raise ValueError('archive expanded bounds')
  return {i.filename:z.read(i) for i in infos}
def activity_fqn(package,name):
 ident=r'[A-Za-z_$][A-Za-z0-9_$]*'
 if type(package)is not str or not re.fullmatch(ident+r'(?:\.'+ident+r')+',package) or type(name)is not str or not name:raise ValueError('invalid component identity')
 # Match Android/AAPT2 manifest semantics; never derive from the APK's claim.
 if name.startswith('.'):canonical=package+name
 elif '.' not in name:canonical=package+'.'+name
 else:canonical=name
 if not re.fullmatch(ident+r'(?:\.'+ident+r')+',canonical):raise ValueError('invalid component identity')
 return canonical
def manifest_evidence(bad,si):
 lines=bad.splitlines()
 packages=[l for l in lines if l.startswith('package:')]
 launch=[l for l in lines if l.startswith('launchable-activity:')]
 sdks=[l for l in lines if l.startswith('sdkVersion:')]
 targets=[l for l in lines if l.startswith('targetSdkVersion:')]
 permissions=[l for l in lines if l.startswith('uses-permission')]
 issues=[]
 if len(packages)!=1 or not packages[0].startswith(f"package: name='{si['package']}' versionCode='1' versionName='1.0'"):issues.append('package_version')
 if len(launch)!=1 or not launch[0].startswith(f"launchable-activity: name='{si['activity']}'"):issues.append('launcher')
 if sdks!=["sdkVersion:'28'"]:issues.append('min_sdk')
 if targets!=["targetSdkVersion:'35'"]:issues.append('target_sdk')
 if permissions:issues.append('uses_permission')
 # Bounded parsed nonsecret values only, no raw command output/keys.
 def parsed(seq,prefix,pattern):
  if len(seq)!=1:return None
  m=re.match(prefix+pattern,seq[0]);return m.group(1) if m else None
 return issues,{'expected_package':si['package'],'expected_launcher':si['activity'],'observed_package':parsed(packages,r"package: name='",r"([A-Za-z0-9_.$]{1,160})'"),'observed_launcher':parsed(launch,r"launchable-activity: name='",r"([A-Za-z0-9_.$]{1,160})'"),'observed_min_sdk':parsed(sdks,"sdkVersion:'",r"([0-9]{1,3})'$"),'observed_target_sdk':parsed(targets,"targetSdkVersion:'",r"([0-9]{1,3})'$"),'package_count':len(packages),'launcher_count':len(launch),'permission_count':len(permissions)}
def source_info(source,kind):
 provider,stem=PROVIDERS[kind]
 members=bounded(source,65536,65536,32)
 if set(members)!=provider.NAMES or not provider.valid_archive(source,provider.anchor(source,'source_ready')):raise ValueError('unreviewed source')
 manifest=ET.fromstring(members['AndroidManifest.xml']);pkg=manifest.get('package')
 app=manifest.find('application');acts=app.findall('activity') if app is not None else []
 uses=manifest.find('uses-sdk')
 if not pkg or len(acts)!=1 or uses is None or manifest.get(ANDROID+'versionCode')!='1' or manifest.get(ANDROID+'versionName')!='1.0' or uses.get(ANDROID+'minSdkVersion')!='28' or uses.get(ANDROID+'targetSdkVersion')!='35':raise ValueError('unexpected source manifest')
 return {'package':pkg,'activity':activity_fqn(pkg,acts[0].get(ANDROID+'name')),'assets':{n:b for n,b in members.items() if n.startswith('assets/')},'members':members}
def inspect(raw,anchor,tc=None,*,rebuild_dex=False):
 result={'state':'hold','source_verified':False,'signature_verified':False,'manifest_verified':False,'assets_verified':False,'source_dex_verified':False,'installed':False,'device_tested':False}
 try:
  if type(anchor)is not dict or set(anchor)!={'kind','source_sha','archive_sha','build_state'} or anchor['kind'] not in PROVIDERS or anchor['build_state'] not in ('source_ready','apk_ready') or anchor['archive_sha']!=SHA(raw):return result
  provider,stem=PROVIDERS[anchor['kind']]
  if anchor['build_state']=='source_ready':
   if anchor['source_sha']!=SHA(raw):return result
   si=source_info(raw,anchor['kind']);result.update(state='source_ready',source_verified=True,source_sha=SHA(raw),member_sha={n:SHA(b) for n,b in si['members'].items()});return result
  outer=bounded(raw,8*1024*1024,2*1024*1024,3)
  if set(outer)!={stem+'.apk',stem+'-source.zip','build-proof.json'}:return result
  source=outer[stem+'-source.zip']
  if anchor['source_sha']!=SHA(source):return result
  si=source_info(source,anchor['kind']);result.update(state='source_ready_apk_unverified',source_verified=True,source_sha=SHA(source),member_sha={n:SHA(b) for n,b in si['members'].items()})
  apk=outer[stem+'.apk'];proof=json.loads(outer['build-proof.json'])
  # Preserve older exact source/anchor/proof schema validation as a prerequisite,
  # but do not consider the historical boolean proof sufficient.
  if provider.verified_apk(raw,anchor)!=apk:return result
  actual=bounded(apk,2*1024*1024,2*1024*1024,128)
  if not {'AndroidManifest.xml','classes.dex'}<=set(actual) or {n:b for n,b in actual.items() if n.startswith('assets/')}!=si['assets']:return result
  if any(n not in ('AndroidManifest.xml','classes.dex','resources.arsc') and n not in si['assets'] and not re.fullmatch(r'META-INF/[A-Za-z0-9._-]+',n) for n in actual):return result
  result['assets_verified']=True
  if tc is None:return result
  with tempfile.TemporaryDirectory(prefix='bob-reviewed-apk-verifier-') as name:
   root=Path(name);path=root/'app.apk';path.write_bytes(apk)
   def run(*cmd,timeout=60):
    return subprocess.run([str(x) for x in cmd],cwd=root,check=True,capture_output=True,timeout=timeout).stdout.decode('utf-8','strict')
   cert=run(tc['java'],'-jar',tc['signer'],'verify','--verbose','--print-certs',path)
   digests=re.findall(r'^Signer #\d+ certificate SHA-256 digest: ([0-9a-f]{64})$',cert,re.M)
   if digests!=[proof['certificate_sha'].lower()] or not re.search(r'^Number of signers: 1$',cert,re.M):return result
   if not any(re.search(r'^Verified using v'+ver+r' scheme .*: true$',cert,re.M) for ver in ('2','3')):return result
   result['signature_verified']=True
   bad=run(tc['aapt2'],'dump','badging',path)
   issues,observed=manifest_evidence(bad,si);result.update(manifest_failures=issues,manifest_observed=observed)
   if issues:return result
   try:run(tc['zipalign'],'-c','4',path)
   except (OSError,subprocess.SubprocessError):result['manifest_failures']=['zipalign'];return result
   result.update(state='signed_structure_verified',manifest_verified=True,apk_sha=SHA(apk),certificate_sha=digests[0],apk_member_sha={n:SHA(b) for n,b in actual.items()})
   # Optional independent source-to-DEX reproduction using only already exactly
   # validated reviewed Java members, no project scripts, processors or execution.
   if rebuild_dex:
    src=root/'src';classes=root/'classes';dex=root/'dex';src.mkdir();classes.mkdir();dex.mkdir();java=[]
    for n,b in si['members'].items():
     if n.startswith('src/') and n.endswith('.java'):
      p=src/Path(n).relative_to('src');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);java.append(p)
    if not java:return result
    run(tc['java'],'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','8','-target','8','-encoding','UTF-8','-classpath',tc['android'],'-d',classes,*sorted(java),timeout=120)
    compiled=sorted(classes.rglob('*.class'))
    if not compiled:return result
    run(tc['java'],'-cp',tc['d8'],'com.android.tools.r8.D8','--min-api','28','--lib',tc['android'],'--output',dex,*compiled,timeout=120)
    if {p.name for p in dex.iterdir()}!={'classes.dex'}:return result
    result['source_dex_verified']=(dex/'classes.dex').read_bytes()==actual['classes.dex']
    if result['source_dex_verified']:result['state']='signed_source_dex_verified'
   return result
 except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,UnicodeError,ET.ParseError,subprocess.SubprocessError,RecursionError):return result
