"""Actual full Java compile and three provider/advisory/source parity gates (not device QA)."""
import os,sys,subprocess,tempfile,zipfile,io,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'bob-python'))
from collection_advisory_cases071 import COL_TEXT,COL_FORM,collection,cases,SELECTED
from collection_graph071 import canonical,source_archive,source_goal
from document_form071 import manual as doc
from flow_program_fixture070 import TRIP
def main():
 sdk=Path(os.environ['ANDROID_HOME']);jar=Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True)
 java=str(Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java')) if os.environ.get('JAVA_HOME') else 'java'
 a=ROOT/'bob-android';qa=ROOT/'qa-work';android=sdk/'platforms/android-35/android.jar';assets=a/'assets'
 with tempfile.TemporaryDirectory() as td:
  w=Path(td).resolve();classes=w/'classes';classes.mkdir();g=collection()['graph']
  for name,raw in [('form.json',canonical(COL_FORM)),('goal.json',canonical(g)),('numeric.json',canonical(TRIP)),('doc-goal.json',canonical(doc(json.loads((qa/'document-host-form071.json').read_text(encoding='utf-8')))))]:(w/name).write_bytes(raw)
  records=[{'profile':p,'objective':t,'response':r,'ok':ok,'operations':SELECTED[p]} for p,t,r,ok in cases()]
  records.append({'profile':'collection','objective':COL_TEXT,'response':collection(),'ok':False,'operations':['where','sum']});(w/'advisory-cases.json').write_bytes(canonical(records))
  args=w/'compile.args';paths=[*sorted((a/'src').rglob('*.java')),qa/'ProgramPilotProbe070.java',qa/'DocumentProgramHostProbe071.java',qa/'CollectionHostProbe071.java']
  args.write_text('\n'.join('"'+p.as_posix().replace('"','\\"')+'"' for p in paths),encoding='utf-8')
  subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',os.pathsep.join(map(str,(android,a/'vendor/jsoup-1.24.1.jar'))),'-d',str(classes),'@'+str(args)],check=True,timeout=240)
  cp=os.pathsep.join(map(str,(classes,jar,android)))
  def run(name,*paths):subprocess.run([java,'-cp',cp,'pl.localagent.ai.'+name,*map(str,paths)],check=True,timeout=30)
  run('ProgramPilotProbe070',assets/'flow-program-template070.zip',w/'numeric.json')
  run('DocumentProgramHostProbe071',assets/'document-flow-template070.zip',assets/'flow-program-template070.zip',qa/'document-host-form071.json',w/'doc-goal.json',w/'doc.zip')
  run('CollectionHostProbe071',assets/'collection-template071.zip',assets/'document-flow-template070.zip',assets/'flow-program-template070.zip',w/'form.json',w/'goal.json',w/'advisory-cases.json',w/'java.zip')
  with zipfile.ZipFile(w/'java.zip') as ja,zipfile.ZipFile(io.BytesIO(source_archive(g))) as py:
   assert set(ja.namelist())==set(py.namelist()) and all(ja.read(n)==py.read(n) for n in ja.namelist())
  assert source_goal((w/'java.zip').read_bytes())==g
  print('PASS exact member parity and Python source validation for Java generated fresh collection goal',flush=True)
if __name__=='__main__':main()
