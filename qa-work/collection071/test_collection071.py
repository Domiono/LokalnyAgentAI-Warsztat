"""Actual classifiers, exact pinned generated source, Java runtime and offline SDK. No native device claim."""
from pathlib import Path
import copy,subprocess,sys,os,json,tempfile,zipfile,io,base64,hashlib
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
import collection_graph071 as g
from heldout071 import CASES,UNSUPPORTED
import app_intent069 as app,native_form_intent069 as form,native_compose_intent069 as compose,native_calc_intent069 as calc,native_timer_intent069 as timer
from docx_program069 import toolchain
from app_build069 import build_verified
def hold(f):
 try:f()
 except (ValueError,TypeError,KeyError):return
 raise AssertionError('not held')
def main():
 tc=toolchain();assert tc is not None
 jar=Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True)
 for q in [x[0] for x in CASES]+UNSUPPORTED:
  results=[m.request(q) for m in (form,compose,calc,timer)]
  print('0.70 direct',q,results,app.classify(q),flush=True)
 assert [app.classify(q) for q in [x[0] for x in CASES]+UNSUPPORTED]==['hold','hold','hold','other','other','other']
 assert form.request(CASES[2][0])==('ask','create',None)
 with tempfile.TemporaryDirectory() as d:
  w=Path(d).resolve()
  for i,(prompt,spec,rows,params,previews,exports) in enumerate(CASES,1):
   raw=g.source_archive(spec);assert g.source_goal(raw)==spec
   folder=w/str(i);folder.mkdir();src=folder/'src';src.mkdir();classes=folder/'classes';classes.mkdir();fix=folder/'fixture.json';fix.write_bytes(g.canonical({'rows':rows,'parameters':params}));before=fix.read_bytes()
   with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert set(z.namelist())==g.NAMES
    for n in z.namelist():
     p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
   java=str(tc['java']);cp=os.pathsep.join(map(str,(tc['android'],jar)))
   subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',cp,'-d',str(classes),*map(str,sorted((src/'src').rglob('*.java'))),str(Path(__file__).resolve().parent/'CollectionProbe071.java')],check=True,capture_output=True,timeout=60)
   def run(goal=src/'assets/goal.json',data=fix):
    return subprocess.run([java,'-Dstdout.encoding=windows-1252','-cp',os.pathsep.join(map(str,(classes,jar))),'pl.bob.collection.CollectionProbe071',str(goal),str(data)],capture_output=True,timeout=20)
   p=run();assert p.returncode==0,p.stderr;output=json.loads(p.stdout)
   assert [v['preview'] for v in output]==previews,output
   assert [(base64.b64decode(v['export']).decode() if v['export'] is not None else None) for v in output]==exports,output
   assert fix.read_bytes()==before
   # At least one malformed value, unknown parameter, wrong source schema held by actual runtime.
   bad=folder/'bad.json';bad.write_bytes(g.canonical({'rows':rows,'parameters':{}}));assert run(data=bad).returncode==2
   broken=copy.deepcopy(spec);broken['nodes'][0]['op']='exec';hold(lambda:g.compile_goal(broken))
   badgoal=folder/'badgoal.json';badgoal.write_bytes(g.canonical(broken));assert run(goal=badgoal).returncode==2
   # Trim one dependency or supply mismatched parameter type; both compile independently hold.
   broken=copy.deepcopy(spec);broken['parameters'][0]['type']='liczba';hold(lambda:g.compile_goal(broken));badgoal.write_bytes(g.canonical(broken));assert run(goal=badgoal).returncode==2
   malformed=bytearray(raw);malformed[100]^=1;assert g.source_goal(bytes(malformed)) is None
   built=build_verified(raw,g.NAMES,g.package_for(spec),g.KIND,g.STEM,tc)
   with zipfile.ZipFile(io.BytesIO(built)) as z:
    proof=json.loads(z.read('build-proof.json'));apk=z.read(g.STEM+'.apk');assert z.read(g.STEM+'-source.zip')==raw
    assert proof['permissions']==[] and proof['signature_verified'] and proof['test_key_ephemeral'] and not proof['installed'] and not proof['device_tested']
    assert proof['source_sha']==g.sha(raw) and proof['apk_sha']==g.sha(apk)
    with zipfile.ZipFile(io.BytesIO(apk)) as az:assert az.read('assets/goal.json')==g.canonical(spec)
   print(f'PASS unseen {i}: real generated source runtime exact expected views and UTF8 export; wrong param/op/type/source held; local SDK signed APK, 0 permissions, no install; source {g.sha(raw)}',flush=True)
 # Unsupported goals have no compiler authority; they cannot be silently converted.
 for q in UNSUPPORTED:hold(lambda:g.compile_goal({'objective':q}))
 print('PASS 3 distinct typed compositions; 3 unsupported objectives (no artifact/dispatch); natural-to-plan model NOT tested',flush=True)
if __name__=='__main__':main()
