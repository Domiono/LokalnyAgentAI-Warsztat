"""QA-only one synthetic generated report source APK. Host SDK, disposable signer, no phone compiler."""
import os,sys,hashlib,subprocess,tempfile,zipfile,io,json,re,secrets
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'bob-python'))
import program_backend071 as backend,collection_report079 as graph,collection_graph071 as legacy
from docx_program069 import toolchain
H=lambda b:hashlib.sha256(b).hexdigest()
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_QA_REPORT079')=='1'
gate=Path(os.environ['RUNNER_TEMP']).resolve()/'bob-report079-android';assert gate.is_dir() and not gate.is_symlink()
case=sys.argv[1];assert case in ('equipment','measurements','greenhouse')
c=json.loads((Path(__file__).parent/'locked-native079.json').read_bytes())[case]
goal={'platform':'android_records_report','collection':c['graph'],'report':c['report']}
source=backend.source_archive(goal);assert backend.source_goal(source)==goal and backend.valid_archive(source,backend.anchor(source,'source_ready')) and backend.backend(source) is graph and backend.toolchain_status(source) is False
portable_reference=json.loads((Path(__file__).parent/'portable-members079.json').read_bytes())[case]
assert len(source)==portable_reference['bytes'] and H(source)==portable_reference['sha']
with zipfile.ZipFile(io.BytesIO(source)) as portable:
 assert portable.testzip() is None and all(i.create_system==3 and i.compress_type==zipfile.ZIP_STORED for i in portable.infolist())
 portable_inventory={i.filename:{'bytes':i.file_size,'crc32':f'{i.CRC:08x}','sha256':H(portable.read(i))} for i in portable.infolist()}
 assert portable_inventory==portable_reference['members']
legacy_archive=legacy.source_archive(c['graph']);assert legacy.source_goal(legacy_archive)==c['graph'] and graph.source_goal(legacy_archive) is None and legacy.source_goal(source) is None
# ZIP deflate bytes and creator OS are not a portable parity contract. Compare independently pinned
# exact v1 member inventory/CRC/SHA and retain local deterministic bytes plus provider validation.
reference=json.loads((Path(__file__).parent/'legacy-members079.json').read_bytes())[case]
assert legacy.source_archive(c['graph'])==legacy_archive
with zipfile.ZipFile(io.BytesIO(legacy_archive)) as old:
 assert old.namelist()==sorted(legacy.NAMES) and len(old.namelist())==len(legacy.NAMES) and old.testzip() is None
 legacy_inventory={i.filename:{'bytes':i.file_size,'crc32':f'{i.CRC:08x}','sha256':H(old.read(i))} for i in old.infolist()}
 assert legacy_inventory==reference['members']
tc=toolchain();assert tc is not None
pins={'android':'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b','aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7','d8':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240','signer':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec','zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a'}
for n,h in pins.items():assert H(tc[n].read_bytes())==h
aapt=tc['aapt2'].with_name('aapt');assert H(aapt.read_bytes())=='c076aeeee8bd3ce58395a093747202265ab80c6c12e59358f598a30a81fde13b'
target=gate/'generated-qa.apk';source_path=gate/'generated-source.zip';proof_path=gate/'generated-build.json'
assert not any(x.exists() or x.is_symlink() for x in (target,source_path,proof_path));source_path.write_bytes(source)
package='pl.bob.report.f'+H(graph.canonical(goal))[:12]
with tempfile.TemporaryDirectory(prefix='bob-report079-native-',dir=gate) as td:
 d=Path(td);src=d/'src';src.mkdir();classes=d/'classes';classes.mkdir();dex=d/'dex';dex.mkdir()
 members=graph.members(goal);assert len(members)==9
 with zipfile.ZipFile(io.BytesIO(source)) as z:
  assert z.namelist()==sorted(members)
  for n,b in members.items():assert z.read(n)==b;p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert set(n for n in members if n.startswith('assets/'))=={'assets/goal.json','assets/report.json'} and json.loads(members['assets/goal.json'])==c['graph'] and json.loads(members['assets/report.json'])==c['report']
 def run(*cmd):return subprocess.run([str(x) for x in cmd],cwd=d,check=True,capture_output=True,timeout=120).stdout
 run(tc['java'],'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','8','-target','8','-encoding','UTF-8','-classpath',tc['android'],'-d',classes,*sorted((src/'src').rglob('*.java')))
 compiled=sorted(classes.rglob('*.class'));assert len(compiled)==17
 run(tc['java'],'-cp',tc['d8'],'com.android.tools.r8.D8','--min-api','28','--lib',tc['android'],'--output',dex,*compiled)
 unsigned=d/'unsigned.apk';run(tc['aapt2'],'link','-I',tc['android'],'--manifest',src/'AndroidManifest.xml','-o',unsigned,'-A',src/'assets')
 with zipfile.ZipFile(unsigned,'a',zipfile.ZIP_DEFLATED) as z:z.write(dex/'classes.dex','classes.dex')
 aligned=d/'aligned.apk';run(tc['zipalign'],'-f','4',unsigned,aligned)
 ks=d/'qa.p12';pw=secrets.token_urlsafe(24)
 run(tc['keytool'],'-genkeypair','-alias','qa','-keyalg','RSA','-keysize','2048','-validity','30','-dname','CN=Bob synthetic print report QA','-keystore',ks,'-storetype','PKCS12','-storepass',pw,'-keypass',pw)
 apk=d/'qa.apk';run(tc['java'],'-jar',tc['signer'],'sign','--ks',ks,'--ks-key-alias','qa','--ks-pass','pass:'+pw,'--out',apk,aligned)
 cert=run(tc['java'],'-jar',tc['signer'],'verify','--print-certs',apk).decode();bad=run(aapt,'dump','badging',apk).decode();run(tc['zipalign'],'-c','4',apk)
 match=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]{64})',cert);assert match
 assert f"package: name='{package}' versionCode='1' versionName='1.0'" in bad and "sdkVersion:'28'" in bad and "targetSdkVersion:'35'" in bad and "launchable-activity: name='pl.bob.collection.CollectionReportActivity079'" in bad and 'uses-permission:' not in bad
 with zipfile.ZipFile(apk) as z:
  assert z.testzip() is None and set(n for n in z.namelist() if n.startswith('assets/'))=={'assets/goal.json','assets/report.json'}
  assert z.read('assets/goal.json')==members['assets/goal.json'] and z.read('assets/report.json')==members['assets/report.json'] and 'classes.dex' in z.namelist() and not any(n.endswith(('.java','.jar','.so')) or n.startswith('lib/') for n in z.namelist())
 data=apk.read_bytes();assert 1000<=len(data)<=2*1024*1024;target.write_bytes(data)
 report={'case':case,'source_sha':H(source),'source_members':{n:H(b) for n,b in members.items()},'source_bytes':len(source),'portable_exact_linux_reference':True,'portable_member_inventory':portable_inventory,'legacy_archive_sha':H(legacy_archive),'legacy_archive_bytes':len(legacy_archive),'legacy_reference_archive_sha':reference['reference_archive_sha'],'legacy_exact_member_inventory':legacy_inventory,'legacy_same_platform_repeat':True,'legacy_exact_provider_valid':True,'apk_sha':H(data),'package':package,'certificate_sha':match.group(1),'apk_bytes':len(data),'sdk_pins':pins,'ephemeral_qa_signer':True,'compiled_on_host':True,'phone_compiler':False,'installed':False,'permissions':[],'runtime_rows_in_source_or_apk':False}
assert not d.exists();proof_path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True));print('PASS exact reviewed synthetic source -> separately host-built generated report test APK; no phone compile or install yet')
