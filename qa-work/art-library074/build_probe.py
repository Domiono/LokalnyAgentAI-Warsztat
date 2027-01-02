"""Fixed synthetic native feasibility QA. Local host build only; no installation.
No SDK stubs/raw JARs/key material in APK. Default removes all binaries.
"""
import argparse,hashlib,os,sys,subprocess,tempfile,secrets,struct,zipfile,json,shutil,time
from pathlib import Path
base=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
p.add_argument('--tools',type=Path,required=True)
p.add_argument('--android',type=Path,required=True)
p.add_argument('--proof',type=Path,required=True)
# Future isolated authorized emulator gate only; never product delivery.
p.add_argument('--native-qa-output',type=Path)
a=p.parse_args();tools=a.tools.resolve(strict=True);android=a.android.resolve(strict=True)
pins={tools/'aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7',tools/'zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a',tools/'lib/d8.jar':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240',tools/'lib/apksigner.jar':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec',android:'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b'}
assert not a.proof.exists() and all(sha(f.read_bytes())==h for f,h in pins.items())
src=base/'source';source={f.name:sha(f.read_bytes()) for f in src.iterdir() if f.is_file()};assert set(source)=={'Payload.java','ProbeCore.java','HostReference.java','ProbeActivity.java','AndroidManifest.xml','FixtureManifest.xml'}
java=shutil.which('java');keytool=shutil.which('keytool');assert java and keytool
cp=os.pathsep.join(map(str,[tools/'lib/d8.jar',tools/'lib/apksigner.jar']))
records=[]
with tempfile.TemporaryDirectory(prefix='bob-art-libs074-') as td:
 root=Path(td).resolve();env={k:os.environ[k] for k in ('PATH','LANG','LC_ALL') if k in os.environ}
 for d in ('home','tmp','payload','host','app','assets','fixture-dex','outer-dex'):(root/d).mkdir()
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
 run('payload_class',javac+['-d',root/'payload',src/'Payload.java'])
 payload=root/'payload/pl/bob/artfixture/Payload.class';payload_raw=payload.read_bytes()
 run('host_reference_compile',javac+['-cp',cp,'-d',root/'host',src/'ProbeCore.java',src/'HostReference.java'])
 d8=[java,'-Xmx768m','-cp',tools/'lib/d8.jar','com.android.tools.r8.D8','--thread-count','2']
 run('fixture_dex',d8+['--min-api','35','--debug','--output',root/'fixture-dex',payload])
 run('fixture_manifest',[tools/'aapt2','link','-I',android,'--manifest',src/'FixtureManifest.xml','-o',root/'fixture-unsigned.apk'])
 with zipfile.ZipFile(root/'fixture-unsigned.apk','a',zipfile.ZIP_DEFLATED) as z:z.write(root/'fixture-dex/classes.dex','classes.dex')
 run('fixture_align',[tools/'zipalign','-f','4',root/'fixture-unsigned.apk',root/'fixture-aligned.apk'])
 key=root/'ephemeral.p12';run('key',[keytool,'-genkeypair','-alias','synthetic','-keyalg','RSA','-keysize','2048','-validity','1','-dname','CN=Bob synthetic only','-keystore',key,'-storetype','PKCS12','-storepass:env','BOB_QA_EPHEMERAL_PASS','-keypass:env','BOB_QA_EPHEMERAL_PASS'])
 sign=[java,'-jar',tools/'lib/apksigner.jar','sign','--ks',key,'--ks-key-alias','synthetic','--ks-pass','env:BOB_QA_EPHEMERAL_PASS','--v1-signing-enabled','false','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false']
 fixture=root/'assets/fixture.apk'
 run('fixture_signature',sign+['--out',fixture,root/'fixture-aligned.apk'])
 vr=run('fixture_independent_verify',[java,'-jar',tools/'lib/apksigner.jar','verify','--verbose','--print-certs',fixture],expected=b'Verifies')
 cert=next(line.split(b':',1)[1].strip().decode() for line in vr.splitlines() if line.startswith(b'Signer #1 certificate SHA-256 digest:'))
 with zipfile.ZipFile(fixture) as z:entry=z.getinfo('classes.dex')
 ap=fixture.read_bytes();tampered=bytearray(ap);n,e=struct.unpack_from('<HH',tampered,entry.header_offset+26);offset=entry.header_offset+30+n+e+entry.compress_size//2;tampered[offset]^=1
 bad=root/'assets/tampered.apk';bad.write_bytes(tampered)
 (root/'assets/payload.class').write_bytes(payload_raw)
 raw=run('host_D8_verifier_no_android_stub',[java,'-Xmx512m','-cp',cp+os.pathsep+str(root/'host'),'pl.bob.artlibraryqa.HostReference',payload,fixture,bad],expected=b'tamper=REJECT')
 expected=dict(line.split('=',1) for line in raw.decode('utf-8').splitlines() if '=' in line)
 assert set(expected)=={'input_sha','dex_sha','dex_bytes','fixture_sha','cert_sha','tampered_sha','tamper'} and expected['input_sha']==sha(payload_raw) and expected['fixture_sha']==sha(ap) and expected['tampered_sha']==sha(tampered) and expected['cert_sha']==cert and expected['tamper']=='REJECT'
 assert expected['input_sha']=='20665f7664d5de936064309d7cec13e10f2a359ebfaf35f5e3d2e14fdd937d66' and expected['dex_sha']=='1588ef41c64590ce757ed23365a64e3e9a50b46c1cade38f4b1d7d68da286eca' and expected['dex_bytes']=='728', 'frozen host reference mismatch'
 pinsjava=root/'Pins.java';pinsjava.write_text('package pl.bob.artlibraryqa; public final class Pins {\n'+''.join('static final String '+field+'="'+expected[k]+'";\n' for field,k in [('INPUT','input_sha'),('DEX','dex_sha'),('FIXTURE','fixture_sha'),('TAMPERED','tampered_sha'),('CERT','cert_sha')])+'static final int DEX_BYTES='+expected['dex_bytes']+';\n}\n')
 run('probe_compile_android',javac+['-cp',str(android)+os.pathsep+cp,'-d',root/'app',src/'ProbeCore.java',src/'ProbeActivity.java',pinsjava])
 classes=sorted((root/'app').rglob('*.class'));assert len(classes)<=8
 run('static_D8_apksig_and_probe',d8+['--min-api','35','--release','--lib',android,'--output',root/'outer-dex',tools/'lib/d8.jar',tools/'lib/apksigner.jar',*classes],timeout=120)
 dex=sorted((root/'outer-dex').glob('classes*.dex'));assert 1<=len(dex)<=4 and (root/'outer-dex/classes.dex').exists()
 run('probe_resources',[tools/'aapt2','link','-I',android,'--manifest',src/'AndroidManifest.xml','-A',root/'assets','-o',root/'probe-unsigned.apk'])
 # Preserve exact library resource bytes: service and API database are classpath
 # root entries, not Android assets. No raw JAR, SDK stubs or duplicate manifest.
 resources={}
 resource_pins=json.loads((base/'resource-pins.json').read_text());assert len(resource_pins)==16 and sum(r['bytes'] for r in resource_pins.values())<7*1024*1024
 for jar in (tools/'lib/d8.jar',tools/'lib/apksigner.jar'):
    with zipfile.ZipFile(jar) as z:
       for n in z.namelist():
          if n.endswith(('.class','/')) or n=='META-INF/MANIFEST.MF':continue
          assert n not in resources and not n.startswith('/') and '\\' not in n and all(part not in ('','.','..') for part in n.split('/'))
          pin=resource_pins[n];assert pin['jar']==jar.name and z.getinfo(n).file_size==pin['bytes']
          data=z.read(n);assert len(data)==pin['bytes'] and sha(data)==pin['sha256']
          resources[n]=data
 assert set(resources)==set(resource_pins) and 'resources/new_api_database.ser' in resources and 'META-INF/services/com.android.tools.r8.internal.yW' in resources
 with zipfile.ZipFile(root/'probe-unsigned.apk','a',zipfile.ZIP_DEFLATED) as z:
    for f in dex:z.write(f,f.name)
    for n,data in sorted(resources.items()):z.writestr(n,data)
 run('probe_align',[tools/'zipalign','-f','4',root/'probe-unsigned.apk',root/'probe-aligned.apk'])
 probe=root/'probe.apk';run('probe_signature',sign+['--out',probe,root/'probe-aligned.apk'])
 run('probe_verify',[java,'-jar',tools/'lib/apksigner.jar','verify','--verbose','--print-certs',probe],expected=b'Verifies')
 badges=run('probe_badging',[tools/'aapt2','dump','badging',probe],expected=b"package: name='pl.bob.artlibraryqa' versionCode='1' versionName='1.0'")
 assert b'minSdkVersion:\'35\'' in badges and b'targetSdkVersion:\'35\'' in badges and b'uses-permission:' not in badges
 run('probe_align_check',[tools/'zipalign','-c','4',probe])
 member={}
 with zipfile.ZipFile(probe) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    exact={'AndroidManifest.xml','resources.arsc','assets/payload.class','assets/fixture.apk','assets/tampered.apk'}|{f.name for f in dex}|set(resources)
    assert set(z.namelist())==exact,(z.namelist(),exact)
    member={n:{'sha256':sha(z.read(n)),'bytes':len(z.read(n))} for n in sorted(z.namelist())}
    assert all(member[n]['sha256']==sha(data) for n,data in resources.items())
 assert all(sha((src/n).read_bytes())==h for n,h in source.items())
 raw=probe.read_bytes()
 if a.native_qa_output:
    assert not a.native_qa_output.exists() and a.native_qa_output.name=='fixed-art-library-probe074.apk'
    with a.native_qa_output.open('xb') as f:f.write(raw)
 proof={'status':'PASS_HOST_STATIC_NATIVE_PROBE_BUILD_ONLY','source_sha256':source,'sdk_pins':{f.name:h for f,h in pins.items()},'host_reference':expected,'probe':{'sha256':sha(raw),'bytes':len(raw),'member_proof':member,'permissions':[]},'records':records,'native_APK_retained_for_authorized_emulator':bool(a.native_qa_output),'sdk_stub_in_probe':False,'raw_compiler_jar_in_probe':False,'native_ART_tested':False,'generated_code_loaded':False,'user_key_used':False}
assert not root.exists()
with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps({'status':proof['status'],'probe_sha256':proof['probe']['sha256'],'probe_bytes':proof['probe']['bytes'],'reference':expected,'native_ART_tested':False},sort_keys=True))
