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
src=base/'source';source={f.relative_to(src).as_posix():sha(f.read_bytes()) for f in src.rglob('*') if f.is_file()};assert len(source)==17
ecj=a.ecj.resolve(strict=True);assert ecj.stat().st_size==3296560 and sha(ecj.read_bytes())=='01f5a92ac19bb2b3bf85e295a68f2c73c264369109158b566ce9b490af982948' and hashlib.sha512(ecj.read_bytes()).hexdigest()=='8b99bf69dc13a8b58a5507818be9222887f33b7120f4e92bcae89af108d38b9412715f6fe749eec0c07fc9bde9d84e5f8deacd74030559fab22f14697c12a1a9'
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
 # Independently authored synthetic floor. All compiler sources are bounded exact assets.
 boot=root/'assets/bootstrap';boot.mkdir()
 run('synthetic_bootstrap',javac+['-bootclasspath',root/'empty','-classpath',root/'empty','-d',boot,src/'fixtures/bootstrap/java/lang/Object.java'])
 assert sha((boot/'java/lang/Object.class').read_bytes())=='54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f'
 source_rows=[]
 for mode in ('bad','good','missing','valid','ambiguous'):
    files=sorted((src/'fixtures'/mode).rglob('*.java'));assert len(files)==2
    for f in files:
       rel=f.relative_to(src/'fixtures'/mode).as_posix();q=root/'assets'/mode/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,q);source_rows.append([mode,rel[:-5].replace('/','.'),mode+'/'+rel,sha(f.read_bytes())])
 # Core host run with only java.base; desktop javax compiler APIs explicitly unreachable.
 hostjavac=[java,'-Xmx512m','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','11','-target','11','-encoding','UTF-8']
 run('host_core_compile',hostjavac+['-cp',cp,'-d',root/'host',src/'CoreCompile.java',src/'HostCore.java',src/'CoreDex.java',src/'HostDex.java'])
 raw=run('host_core_no_compiler_module',[java,'--limit-modules','java.base','-Xmx512m','-cp',cp+os.pathsep+str(root/'host'),'pl.bob.ecjcoreqa.HostCore',root/'assets'],expected=b'NO_DESKTOP_COMPILER_MODULE')
 exact_lines=['NO_DESKTOP_COMPILER_MODULE','CASE bad seen=2 lookups=10 discarded=2 ok=false','DIAG pl/bob/ecjfixture/Invoice.java:3:67108979:The method total(int, int, int) in the type Rate is not applicable for the arguments (int, int)','CASE good seen=2 lookups=10 discarded=0 ok=true','CLASS good pl/bob/ecjfixture/Invoice.class d7268abb080bfedaf6ba8d54dee6c0134b0c9f6e3d55b05e56545eff224d0529','CLASS good pl/bob/ecjfixture/Rate.class 14f8cbb45ab6c40ef779190c5901cdff89a7837faf29dca03dca496d6c6b54ac','CASE missing seen=2 lookups=12 discarded=2 ok=false','DIAG pl/bob/app/Result.java:3:67108964:The method unknown(int, int) is undefined for the type Measure','CASE valid seen=2 lookups=12 discarded=0 ok=true','CLASS valid pl/bob/app/Result.class 75c84dd79a87f7c47aea22a88108b74a5a1352939e3455a9f4f7dc499ce95147','CLASS valid pl/bob/library/Measure.class 64773326f77416993fcec114381737f2f7f1d4ecf813fef1291ee2ab991a9ba9','CASE ambiguous seen=2 lookups=12 discarded=2 ok=false','DIAG pl/bob/app/Result.java:3:67108966:The method blend(int, long) is ambiguous for the type Measure']
 assert raw.decode().splitlines()==exact_lines
 dex_raw=run('host_core_D8',[java,'-Xmx512m','-cp',cp+os.pathsep+str(root/'host'),'pl.bob.ecjcoreqa.HostDex',root/'assets'])
 assert dex_raw.decode().splitlines()==['DEX good bytes=904 sha256=e5cece6d6641b4c8719bda0d4f9cd5d31182532316fbaf480ef9fd8d24ba560f','DEX valid bytes=1052 sha256=842e1ed962248c2d5ca55147b46756f77035ae3924af9597a13cec200951e731']
 class_rows=[line.split()[1:] for line in exact_lines if line.startswith('CLASS ')]
 expected={'dex_sha256':'e5cece6d6641b4c8719bda0d4f9cd5d31182532316fbaf480ef9fd8d24ba560f','dex_bytes':904,'fresh_dex_sha256':'842e1ed962248c2d5ca55147b46756f77035ae3924af9597a13cec200951e731','fresh_dex_bytes':1052,'bad_source_rejected_and_partial_output_removed':True,'actual_cases':5,'host_java_compiler_modules_absent':True,'class_rows':class_rows,'exact_host_diagnostics':[x for x in exact_lines if x.startswith('DIAG ')]}
 for mode in ('bad','missing','ambiguous'):assert not (root/'assets'/(mode+'-out')).exists()
 for mode in ('good','valid'):shutil.rmtree(root/'assets'/(mode+'-out'))
 # Independently compile same synthetic sources with javac in fresh per-case scopes with no processors.
 for mode in ('bad','good','missing','valid','ambiguous'):
    dest=root/('ref-'+mode);dest.mkdir();fs=sorted((root/'assets'/mode).rglob('*.java'));assert len(fs)==2
    r=subprocess.run(list(map(str,javac+['-bootclasspath',boot,'-classpath',root/'empty','-sourcepath',root/'empty','-d',dest,*fs])),cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
    expected_rc=0 if mode in ('good','valid') else 1;assert r.returncode==expected_rc
    if expected_rc==0:assert len(list(dest.rglob('*.class')))==2
    else:assert {'bad':b'cannot be applied to given types','missing':b'cannot find symbol','ambiguous':b'reference to blend is ambiguous'}[mode] in r.stdout
    records.append({'stage':'independent_javac_'+mode,'exit':r.returncode,'expected_exit':expected_rc,'output_bytes':len(r.stdout),'output_sha256':sha(r.stdout)})
    shutil.rmtree(dest)
 pinsjava=root/'Pins.java'
 import json as j
 pinsjava.write_text('package pl.bob.ecjcoreqa; final class Pins { static final String[][] SOURCES={'+','.join('{'+','.join(j.dumps(x) for x in row)+'}' for row in source_rows)+'}; static final String[][] CLASSES={'+','.join('{'+','.join(j.dumps(x) for x in row)+'}' for row in class_rows)+'}; static final String DEX1='+j.dumps(expected['dex_sha256'])+',DEX2='+j.dumps(expected['fresh_dex_sha256'])+';}')
 key=root/'ephemeral.p12';run('key',[keytool,'-genkeypair','-alias','synthetic','-keyalg','RSA','-keysize','2048','-validity','1','-dname','CN=Bob synthetic only','-keystore',key,'-storetype','PKCS12','-storepass:env','BOB_QA_EPHEMERAL_PASS','-keypass:env','BOB_QA_EPHEMERAL_PASS'])
 sign=[java,'-jar',tools/'lib/apksigner.jar','sign','--ks',key,'--ks-key-alias','synthetic','--ks-pass','env:BOB_QA_EPHEMERAL_PASS','--v1-signing-enabled','false','--v2-signing-enabled','true','--v3-signing-enabled','true','--v4-signing-enabled','false']
 d8=[java,'-Xmx768m','-cp',tools/'lib/d8.jar','com.android.tools.r8.D8','--thread-count','2']
 run('probe_compile_android',javac+['-cp',str(android)+os.pathsep+cp,'-d',root/'app',src/'CoreCompile.java',src/'CoreDex.java',src/'ProbeActivity.java',pinsjava])
 classes=sorted((root/'app').rglob('*.class'));assert len(classes)<=8
 run('static_ECJ_D8_and_probe',d8+['--min-api','35','--release','--lib',android,'--output',root/'outer-dex',tools/'lib/d8.jar',ecj,*classes],timeout=120)
 dex=sorted((root/'outer-dex').glob('classes*.dex'));assert 1<=len(dex)<=4 and (root/'outer-dex/classes.dex').exists()
 def type_inventory(f):
    b=f.read_bytes();u=lambda p:struct.unpack_from('<I',b,p)[0];assert b[:4]==b'dex\n' and u(32)==len(b) and u(36)==112 and u(40)==0x12345678
    def string(i):
       t=u(u(60)+4*i)
       for _ in range(5):
          q=b[t];t+=1
          if q<128:break
       return b[t:b.index(0,t)].decode('utf-8','replace')
    types=[string(u(u(68)+4*i)) for i in range(u(64))];defs={types[u(u(100)+32*i)] for i in range(u(96))};return set(types),defs
 union_type=set();union_defs=set()
 for f in dex:
    t,c=type_inventory(f);union_type.update(t);union_defs.update(c)
 with zipfile.ZipFile(android) as z: public={'L'+n[:-6]+';' for n in z.namelist() if n.endswith('.class')}
 absent=sorted(x for x in union_type-union_defs-public if x.startswith(('Ljava/','Ljavax/','Ljdk/','Lsun/','Lcom/sun/')))
 assert 'Ljava/lang/Runtime$Version;' not in union_type and 'Lorg/eclipse/jdt/internal/compiler/Compiler;' in union_defs and 'Lcom/android/tools/r8/D8;' in union_defs
 dex_inventory={'defined_total':len(union_defs),'type_total':len(union_type),'missing_public_java_type_ids':absent,'runtime_version_type_present':False,'interpretation':'Static possible references; no proof of actual ART reachability.'}

 run('probe_resources',[tools/'aapt2','link','-I',android,'--manifest',src/'AndroidManifest.xml','-A',root/'assets','-o',root/'probe-unsigned.apk'])
 # Preserve exact library resource bytes: service and API database are classpath
 # root entries, not Android assets. No raw JAR, SDK stubs or duplicate manifest.
 resources={}
 resource_pins=json.loads((base/'resource-pins.json').read_text());assert len(resource_pins)==110 and sum(r['bytes'] for r in resource_pins.values())==7527120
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
 badges=run('probe_badging',[tools/'aapt2','dump','badging',probe],expected=b"package: name='pl.bob.ecjcoreqa' versionCode='1' versionName='1.0'")
 assert b'minSdkVersion:\'35\'' in badges and b'targetSdkVersion:\'35\'' in badges and b'uses-permission:' not in badges
 run('probe_align_check',[tools/'zipalign','-c','4',probe])
 member={}
 with zipfile.ZipFile(probe) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    exact={'AndroidManifest.xml','resources.arsc','assets/bootstrap/java/lang/Object.class'}|{'assets/'+row[2] for row in source_rows}|{f.name for f in dex}|set(resources)
    assert set(z.namelist())==exact,(z.namelist(),exact)
    member={n:{'sha256':sha(z.read(n)),'bytes':len(z.read(n))} for n in sorted(z.namelist())}
    assert all(member[n]['sha256']==sha(data) for n,data in resources.items())
 assert all(sha((src/n).read_bytes())==h for n,h in source.items())
 raw=probe.read_bytes()
 if a.native_qa_output:
    assert not a.native_qa_output.exists() and a.native_qa_output.name=='fixed-ecjcore-probe074.apk'
    with a.native_qa_output.open('xb') as f:f.write(raw)
 proof={'status':'PASS_HOST_STATIC_NATIVE_PROBE_BUILD_ONLY','source_sha256':source,'sdk_pins':{f.name:h for f,h in pins.items()},'host_reference':expected,'probe':{'sha256':sha(raw),'bytes':len(raw),'member_proof':member,'permissions':[]},'records':records,'native_APK_retained_for_authorized_emulator':bool(a.native_qa_output),'sdk_stub_in_probe':False,'raw_compiler_jar_in_probe':False,'native_ART_tested':False,'generated_code_loaded':False,'user_key_used':False,'ecj_sha256':sha(ecj.read_bytes()),'synthetic_bootstrap_only':True,'dex_inventory':dex_inventory}
assert not root.exists()
with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps({'status':proof['status'],'probe_sha256':proof['probe']['sha256'],'probe_bytes':proof['probe']['bytes'],'reference':expected,'native_ART_tested':False},sort_keys=True))
