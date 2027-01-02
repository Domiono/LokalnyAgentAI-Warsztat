"""Inert QA-only host build of the actual reviewed Bob-emitted source ZIP.
Not a product compiler/provider; accepts exactly the one public synthetic goal.
Run only after root separately approves the native gate. Disposable signer.
"""
import os,sys,hashlib,subprocess,tempfile,zipfile,io,json,re,secrets
from pathlib import Path
from locked_gate import GOAL
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'bob-python'))
import program_backend071 as backend,document_merge078 as graph
from docx_program069 import toolchain
H=lambda b:hashlib.sha256(b).hexdigest()
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_QA_MERGE078')=='1'
gate=Path(os.environ['RUNNER_TEMP']).resolve()/'bob-merge078-gate';assert gate.is_dir() and not gate.is_symlink()
source=Path(sys.argv[1]).resolve();target=Path(sys.argv[2]).resolve();proof_path=Path(sys.argv[3]).resolve()
assert (source,target,proof_path)==(gate/'bob-visible-source.zip',gate/'generated-qa.apk',gate/'generated-build.json')
assert not Path(sys.argv[1]).is_symlink() and source.is_file()
raw=source.read_bytes()
assert backend.source_goal(raw)==GOAL and backend.valid_archive(raw,backend.anchor(raw,'source_ready'))
assert backend.backend(raw) is backend.merge and backend.toolchain_status(raw) is False
tc=toolchain();assert tc is not None
pins={'android':'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b','aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7','d8':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240','signer':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec','zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a'}
for n,h in pins.items():assert H(tc[n].read_bytes())==h
aapt=tc['aapt2'].with_name('aapt');assert H(aapt.read_bytes())=='c076aeeee8bd3ce58395a093747202265ab80c6c12e59358f598a30a81fde13b'
assert not target.exists() and not proof_path.exists()
package='pl.bob.merge.f'+graph.sha(graph.canonical(GOAL))[:12]
with tempfile.TemporaryDirectory(prefix='bob-merge078-native-',dir=gate) as td:
 d=Path(td);src=d/'src';src.mkdir();classes=d/'classes';classes.mkdir();dex=d/'dex';dex.mkdir()
 members=graph.members(GOAL);assert len(members)==7
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert set(z.namelist())==set(members)
  for n,b in members.items():
   assert z.read(n)==b;p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 def run(*cmd):return subprocess.run([str(x) for x in cmd],cwd=d,check=True,capture_output=True,timeout=120).stdout
 run(tc['java'],'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','8','-target','8','-encoding','UTF-8','-classpath',tc['android'],'-d',classes,*sorted((src/'src').rglob('*.java')))
 compiled=sorted(classes.rglob('*.class'));assert compiled
 run(tc['java'],'-cp',tc['d8'],'com.android.tools.r8.D8','--min-api','28','--lib',tc['android'],'--output',dex,*compiled)
 unsigned=d/'unsigned.apk';run(tc['aapt2'],'link','-I',tc['android'],'--manifest',src/'AndroidManifest.xml','-o',unsigned,'-A',src/'assets')
 with zipfile.ZipFile(unsigned,'a',zipfile.ZIP_DEFLATED) as z:z.write(dex/'classes.dex','classes.dex')
 aligned=d/'aligned.apk';run(tc['zipalign'],'-f','4',unsigned,aligned)
 ks=d/'qa.p12';pw=secrets.token_urlsafe(24)
 run(tc['keytool'],'-genkeypair','-alias','qa','-keyalg','RSA','-keysize','2048','-validity','30','-dname','CN=Bob synthetic merge QA','-keystore',ks,'-storetype','PKCS12','-storepass',pw,'-keypass',pw)
 apk=d/'qa.apk';run(tc['java'],'-jar',tc['signer'],'sign','--ks',ks,'--ks-key-alias','qa','--ks-pass','pass:'+pw,'--out',apk,aligned)
 cert=run(tc['java'],'-jar',tc['signer'],'verify','--print-certs',apk).decode();bad=run(aapt,'dump','badging',apk).decode();run(tc['zipalign'],'-c','4',apk)
 match=re.search(r'Signer #1 certificate SHA-256 digest: ([a-f0-9]{64})',cert);assert match
 assert f"package: name='{package}' versionCode='1' versionName='1.0'" in bad and "sdkVersion:'28'" in bad and "targetSdkVersion:'35'" in bad and "launchable-activity: name='pl.localagent.ai.DocumentFlowActivity'" in bad and 'uses-permission:' not in bad
 with zipfile.ZipFile(apk) as z:assert z.testzip() is None and z.read('assets/goal.json')==graph.canonical(GOAL) and 'classes.dex' in z.namelist() and not any(n.endswith(('.java','.jar','.so')) or n.startswith('lib/') for n in z.namelist())
 data=apk.read_bytes();assert 1000<=len(data)<=2*1024*1024;target.write_bytes(data)
 report={'source_sha':H(raw),'apk_sha':H(data),'package':package,'certificate_sha':match.group(1),'apk_bytes':len(data),'sdk_pins':pins,'ephemeral_qa_signer':True,'compiled_on_host':True,'phone_compiler':False,'installed':False}
assert not d.exists()
proof_path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('PASS exact visible Bob source -> host-built synthetic generated APK, verified ephemeral signature and package (not phone compile/install)')
