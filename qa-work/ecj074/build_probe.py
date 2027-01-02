"""Fixed synthetic native feasibility QA. Local host build only; no installation.
No SDK stubs/raw JARs/key material in APK. Default removes all binaries.
"""
import argparse,hashlib,os,sys,subprocess,tempfile,secrets,struct,zipfile,json,shutil,time
from pathlib import Path
base=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
p.add_argument('--tools',type=Path,required=True)
p.add_argument('--ecj',type=Path,required=True)
p.add_argument('--android',type=Path,required=True)
p.add_argument('--proof',type=Path,required=True)
# Future isolated authorized emulator gate only; never product delivery.
p.add_argument('--native-qa-output',type=Path)
a=p.parse_args();tools=a.tools.resolve(strict=True);android=a.android.resolve(strict=True)
pins={tools/'aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7',tools/'zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a',tools/'lib/d8.jar':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240',tools/'lib/apksigner.jar':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec',android:'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b'}
assert not a.proof.exists() and all(sha(f.read_bytes())==h for f,h in pins.items())
src=base/'source';source={f.relative_to(src).as_posix():sha(f.read_bytes()) for f in src.rglob('*') if f.is_file()};assert len(source)==8
ecj=a.ecj.resolve(strict=True);assert ecj.stat().st_size==3312549 and sha(ecj.read_bytes())=='05cc22a24e7982970f63a405fc6c820bc80b806f27f3c5a6236fc475f8f7152b' and hashlib.sha512(ecj.read_bytes()).hexdigest()=='096c8063097f4aae0ce678200884c70e92773f748a852a20c92d808425ef8fe8d7bd57a5b4ce868a3ec1c71abeaaf92a92871e62e53041d48fc7e86483ecd8ee'
java=shutil.which('java');keytool=shutil.which('keytool');assert java and keytool
cp=os.pathsep.join(map(str,[tools/'lib/d8.jar',ecj]))
records=[]
with tempfile.TemporaryDirectory(prefix='bob-art-libs074-') as td:
 root=Path(td).resolve();env={k:os.environ[k] for k in ('PATH','LANG','LC_ALL') if k in os.environ}
 for d in ('home','tmp','host','app','assets','outer-dex','empty'):(root/d).mkdir()
 env.update(HOME=str(root/'home'),TMPDIR=str(root/'tmp'),XDG_CONFIG_HOME=str(root/'home'),XDG_CACHE_HOME=str(root/'home'),BOB_QA_EPHEMERAL_PASS=secrets.token_urlsafe(24))
 def run(stage,args,timeout=60,expected=None):
    start=time.monotonic();r=subprocess.run(list(map(str,args)),cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
    record={'stage':stage,'exit':r.returncode,'seconds':round(time.monotonic()-start,3),'output_bytes':len(r.stdout),'output_sha256':sha(r.stdout)}
    records.append(record);print(json.dumps(record,sort_keys=True),flush=True)
    if r.returncode or expected is not None and expected not in r.stdout:
        if stage not in ('key','fixture_signature','probe_signature'):print(r.stdout.decode('utf-8','replace')[:3000])
        raise RuntimeError(stage)
    return r.stdout
 javac=[java,'-Xmx512m','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','8','-target','8','-encoding','UTF-8']
 # Exact invented API floor, never copied from SDK/JDK.
 boot=root/'assets/bootstrap';boot.mkdir()
 run('synthetic_bootstrap',javac+['-bootclasspath',root/'empty','-classpath',root/'empty','-d',boot,src/'bootstrap/java/lang/Object.java'])
 assert sha((boot/'java/lang/Object.class').read_bytes())=='54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f'
 (root/'assets/empty').mkdir()
 for mode in ('bad','good'):
    (root/'assets'/mode).mkdir();shutil.copyfile(src/'good/pl/bob/ecjfixture/Rate.java',root/'assets'/mode/'Rate.java');shutil.copyfile(src/mode/'pl/bob/ecjfixture/Invoice.java',root/'assets'/mode/'Invoice.java')
 run('host_reference_compile',javac+['-cp',cp,'-d',root/'host',src/'harness/EcjCore.java',src/'harness/HostEcjReference.java'])
 raw=run('host_ECJ_D8_no_SDK_stub',[java,'-Xmx512m','-cp',cp+os.pathsep+str(root/'host'),'pl.bob.ecjqa.HostEcjReference',root/'assets'],expected=b'BAD_REJECTED_PARTIAL_CLEANED')
 assert raw.decode().splitlines()==['BAD_REJECTED_PARTIAL_CLEANED','class_sha pl/bob/ecjfixture/Invoice.class d7268abb080bfedaf6ba8d54dee6c0134b0c9f6e3d55b05e56545eff224d0529','class_sha pl/bob/ecjfixture/Rate.class 14f8cbb45ab6c40ef779190c5901cdff89a7837faf29dca03dca496d6c6b54ac','DEX_SHA e5cece6d6641b4c8719bda0d4f9cd5d31182532316fbaf480ef9fd8d24ba560f bytes=904','PASS ECJ fixed synthetic sources then D8; no SDK bootstrap; no generated code loaded']
 expected={'dex_sha256':'e5cece6d6641b4c8719bda0d4f9cd5d31182532316fbaf480ef9fd8d24ba560f','dex_bytes':904,'bad_source_rejected_and_partial_output_removed':True,'class_hashes':{'Invoice.class':'d7268abb080bfedaf6ba8d54dee6c0134b0c9f6e3d55b05e56545eff224d0529','Rate.class':'14f8cbb45ab6c40ef779190c5901cdff89a7837faf29dca03dca496d6c6b54ac'}}
 assert not (root/'assets/bad-out').exists();shutil.rmtree(root/'assets/good-out');(root/'assets/empty').rmdir()
 key=root/'ephemeral.p12';run('key',[keytool,'-genkeypair','-alias','synthetic','-keyalg','RSA','-keysize','2048','-validity','1','-dname','CN=Bob synthetic only','-keystore',key,'-storetype','PKCS12','-storepass:env','BOB_QA_EPHEMERAL_PASS','-keypass:env','BOB_QA_EPHEMERAL_PASS'])
 sign=[java,'-jar',tools/'lib/apksigner.jar','sign','--ks',key,'--ks-key-alias','synthetic','--ks-pass','env:BOB_QA_EPHEMERAL_PASS','--v1-signing-enabled','false','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false']
 d8=[java,'-Xmx768m','-cp',tools/'lib/d8.jar','com.android.tools.r8.D8','--thread-count','2']
 run('probe_compile_android',javac+['-cp',str(android)+os.pathsep+cp,'-d',root/'app',src/'harness/EcjCore.java',src/'ProbeActivity.java'])
 classes=sorted((root/'app').rglob('*.class'));assert len(classes)<=8
 run('static_ECJ_D8_and_probe',d8+['--min-api','35','--release','--lib',android,'--output',root/'outer-dex',tools/'lib/d8.jar',ecj,*classes],timeout=120)
 dex=sorted((root/'outer-dex').glob('classes*.dex'));assert 1<=len(dex)<=4 and (root/'outer-dex/classes.dex').exists()
 run('probe_resources',[tools/'aapt2','link','-I',android,'--manifest',src/'AndroidManifest.xml','-A',root/'assets','-o',root/'probe-unsigned.apk'])
 # Preserve exact library resource bytes: service and API database are classpath
 # root entries, not Android assets. No raw JAR, SDK stubs or duplicate manifest.
 resources={}
 resource_pins=json.loads((base/'resource-pins.json').read_text());assert len(resource_pins)==110 and sum(r['bytes'] for r in resource_pins.values())==7525224
 for tag,jar in [('d8',tools/'lib/d8.jar'),('ecj',ecj)]:
    with zipfile.ZipFile(jar) as z:
       for n in z.namelist():
          if n.endswith(('.class','/')) or n in ('META-INF/MANIFEST.MF','META-INF/ECLIPSE_.SF','META-INF/ECLIPSE_.RSA'):continue
          assert n not in resources and not n.startswith('/') and '\\' not in n and all(part not in ('','.','..') for part in n.split('/'))
          pin=resource_pins[n];assert pin['jar']==tag and z.getinfo(n).file_size==pin['bytes']
          data=z.read(n);assert len(data)==pin['bytes'] and sha(data)==pin['sha256']
          resources[n]=data
 assert set(resources)==set(resource_pins) and 'resources/new_api_database.ser' in resources and 'META-INF/services/com.android.tools.r8.internal.yW' in resources
 with zipfile.ZipFile(root/'probe-unsigned.apk','a',zipfile.ZIP_DEFLATED) as z:
    for f in dex:z.write(f,f.name)
    for n,data in sorted(resources.items()):z.writestr(n,data)
 run('probe_align',[tools/'zipalign','-f','4',root/'probe-unsigned.apk',root/'probe-aligned.apk'])
 probe=root/'probe.apk';run('probe_signature',sign+['--out',probe,root/'probe-aligned.apk'])
 run('probe_verify',[java,'-jar',tools/'lib/apksigner.jar','verify','--verbose','--print-certs',probe],expected=b'Verifies')
 badges=run('probe_badging',[tools/'aapt2','dump','badging',probe],expected=b"package: name='pl.bob.ecjqa' versionCode='1' versionName='1.0'")
 assert b'minSdkVersion:\'35\'' in badges and b'targetSdkVersion:\'35\'' in badges and b'uses-permission:' not in badges
 run('probe_align_check',[tools/'zipalign','-c','4',probe])
 member={}
 with zipfile.ZipFile(probe) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    exact={'AndroidManifest.xml','resources.arsc','assets/bootstrap/java/lang/Object.class','assets/good/Rate.java','assets/good/Invoice.java','assets/bad/Rate.java','assets/bad/Invoice.java'}|{f.name for f in dex}|set(resources)
    assert set(z.namelist())==exact,(z.namelist(),exact)
    member={n:{'sha256':sha(z.read(n)),'bytes':len(z.read(n))} for n in sorted(z.namelist())}
    assert all(member[n]['sha256']==sha(data) for n,data in resources.items())
 assert all(sha((src/n).read_bytes())==h for n,h in source.items())
 raw=probe.read_bytes()
 if a.native_qa_output:
    assert not a.native_qa_output.exists() and a.native_qa_output.name=='fixed-ecj-probe074.apk'
    with a.native_qa_output.open('xb') as f:f.write(raw)
 proof={'status':'PASS_HOST_STATIC_NATIVE_PROBE_BUILD_ONLY','source_sha256':source,'sdk_pins':{f.name:h for f,h in pins.items()},'host_reference':expected,'probe':{'sha256':sha(raw),'bytes':len(raw),'member_proof':member,'permissions':[]},'records':records,'native_APK_retained_for_authorized_emulator':bool(a.native_qa_output),'sdk_stub_in_probe':False,'raw_compiler_jar_in_probe':False,'native_ART_tested':False,'generated_code_loaded':False,'user_key_used':False,'ecj_sha256':sha(ecj.read_bytes()),'synthetic_bootstrap_only':True}
assert not root.exists()
with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps({'status':proof['status'],'probe_sha256':proof['probe']['sha256'],'probe_bytes':proof['probe']['bytes'],'reference':expected,'native_ART_tested':False},sort_keys=True))
