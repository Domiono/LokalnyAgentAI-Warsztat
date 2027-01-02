"""Future disposable emulator fixture only; no release signer or source code inference."""
from pathlib import Path
import hashlib,io,json,os,secrets,subprocess,sys,tempfile,zipfile
H=Path(__file__).resolve().parent;source=Path(sys.argv[1]).resolve(strict=True);result=Path(sys.argv[2]).resolve(strict=True);dest=Path(sys.argv[3]).resolve(strict=True);assert os.environ.get('BOB_COMPUTED075_DISPOSABLE')=='1' and dest.is_dir() and not list(dest.iterdir());sys.path.insert(0,str(source/'bob-python'));import computed_record075 as c,collection_graph071 as old
sha=lambda x:hashlib.sha256(x).hexdigest();sdk=Path(os.environ['ANDROID_HOME']);tools=sdk/'build-tools/36.0.0';api=sdk/'platforms/android-35/android.jar';java=Path(os.environ['JAVA_HOME'])/'bin/java';keytool=java.with_name('keytool')
for p,h in [(api,'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b'),(tools/'lib/d8.jar','4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240'),(tools/'lib/apksigner.jar','3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec'),(tools/'aapt2','1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7'),(tools/'zipalign','c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a')]:assert sha(p.read_bytes())==h
records=[]
for i,expected_source in enumerate(('8da5fca60529e19388b541e95880490d0eee7d2fb6cf7a799277933191727097','efb4b651d1253e16a0e9f887922fd16c986b78ff86fe67c28958d8fab897ff85'),1):
 f=json.loads((H/f'fixture{i}.json').read_bytes());g=f['goal'];raw=c.source_archive(g);assert sha(raw)==expected_source and c.source_goal(raw)==g
 try:old.source_archive(g);raise AssertionError('legacy accepted unsupported schema')
 except ValueError:pass
 with tempfile.TemporaryDirectory(prefix='computed075-build-',dir=dest) as td:
  p=Path(td);src=p/'src';src.mkdir();classes=p/'classes';classes.mkdir();dex=p/'dex';dex.mkdir();runs=[]
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert set(z.namelist())==c.NAMES
   for n in c.NAMES:q=src/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(z.read(n))
  # Commands not printed, credential only generated from ephemeral random bytes.
  def run(stage,args,env=None):
   r=subprocess.run([str(x) for x in args],cwd=p,capture_output=True,timeout=120,env=env);runs.append({'stage':stage,'exit':r.returncode,'out_sha':sha(r.stdout),'err_sha':sha(r.stderr)});assert r.returncode==0,(stage,r.returncode);return r.stdout
  files=sorted((src/'src').rglob('*.java'));run('javac',[java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','8','-target','8','-encoding','UTF-8','-cp',api,'-d',classes,*files]);cls=sorted(classes.rglob('*.class'));assert len(cls)==11
  run('d8',[java,'-cp',tools/'lib/d8.jar','com.android.tools.r8.D8','--min-api','28','--lib',api,'--output',dex,*cls]);unsigned=p/'unsigned.apk';run('link',[tools/'aapt2','link','-I',api,'--manifest',src/'AndroidManifest.xml','-o',unsigned,'-A',src/'assets'])
  with zipfile.ZipFile(unsigned,'a',zipfile.ZIP_DEFLATED) as z:z.write(dex/'classes.dex','classes.dex')
  aligned=p/'aligned.apk';run('align',[tools/'zipalign','-f','4',unsigned,aligned]);run('alignment_check',[tools/'zipalign','-c','4',aligned]);ks=p/'qa.p12';env=dict(os.environ,BOB_COMPUTED_QA_PASS=secrets.token_urlsafe(24));run('keytool',[keytool,'-genkeypair','-alias','computed','-keyalg','RSA','-keysize','2048','-validity','1','-dname','CN=Bob synthetic computed records QA','-keystore',ks,'-storetype','PKCS12','-storepass:env','BOB_COMPUTED_QA_PASS','-keypass:env','BOB_COMPUTED_QA_PASS'],env)
  apk=dest/f'app{i}.apk';run('sign',[java,'-jar',tools/'lib/apksigner.jar','sign','--ks',ks,'--ks-key-alias','computed','--ks-pass','env:BOB_COMPUTED_QA_PASS','--out',apk,aligned],env);del env
  sig=run('verify',[java,'-jar',tools/'lib/apksigner.jar','verify','--print-certs',apk]).decode();cert=next(x.split(':',1)[1].strip() for x in sig.splitlines() if x.startswith('Signer #1 certificate SHA-256 digest:'));assert len(cert)==64
  badging=run('badging',[tools/'aapt2','dump','badging',apk]).decode();package=c.package_for(g);assert f"package: name='{package}' versionCode='1' versionName='1.0'" in badging and 'uses-permission:' not in badging and 'application-debuggable' not in badging and 'launchable-activity: name=\'pl.bob.collection.CollectionActivity\'' in badging
  with zipfile.ZipFile(apk) as z:assert z.testzip() is None and z.read('assets/goal.json')==c.canonical(c.compile_goal(g)[1]) and z.read('classes.dex')==(dex/'classes.dex').read_bytes();members={n:sha(z.read(n)) for n in z.namelist()}
  records.append({'case':i,'package':package,'source_sha':sha(raw),'apk_sha':sha(apk.read_bytes()),'apk_bytes':apk.stat().st_size,'certificate_sha':cert,'permissions':[],'disposable_test_cert_only':True,'signed':True,'installed':False,'runs':runs,'members':members})
 assert not p.exists()
assert {p.name for p in dest.iterdir()}<={'app1.apk','app2.apk','app1.apk.idsig','app2.apk.idsig'};assert all(r['source_sha'] and r['apk_sha'] for r in records)
(result/'host-proof.json').write_text(json.dumps({'status':'PASS_EXACT_FIXED_SOURCE_TEST_APK_BUILD','cases':records,'ephemeral_key_scratch_removed':True,'phone_compilation':False,'native_ui_tested':False},ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8');print('PASS exact reviewed two generated synthetic Android source artifacts and disposable test APKs',flush=True)
