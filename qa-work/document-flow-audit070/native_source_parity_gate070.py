"""Actual JVM generation using exact Android host source, then independent Python parity."""
import os,subprocess,sys,zipfile,io,json,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent;REPO=ROOT.parents[1]
import document_graph070 as g
def main():
 sdk=Path(os.environ['ANDROID_HOME']).resolve(strict=True);android=sdk/'platforms/android-35/android.jar';j=Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True);js=REPO/'bob-android/vendor/jsoup-1.24.1.jar'
 java=Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java') if os.environ.get('JAVA_HOME') else 'java'
 classes=ROOT/'native-generator/classes';classes.mkdir(exist_ok=True)
 sources=sorted((REPO/'bob-android/src/pl/localagent/ai').rglob('*.java'))+[ROOT/'template/DocumentFlow.java',*sorted((ROOT/'native-generator').glob('*.java'))]
 cp=os.pathsep.join(map(lambda p:p.as_posix(),(android,j,js)))
 def quoted(x):
  s=str(x).replace('\\','/');assert '"' not in s and '\n' not in s;return '"'+s+'"'
 # Use response file: full exact Android source list exceeds Windows argv.
 args=['-source','8','-target','8','-encoding','UTF-8','-cp',cp,'-d',classes.as_posix(),*map(lambda p:p.as_posix(),sources)]
 response=ROOT/'native-generator/javac.args';response.write_text('\n'.join(quoted(x) for x in args),encoding='utf-8')
 subprocess.run([str(java),'-m','jdk.compiler/com.sun.tools.javac.Main','@'+str(response)],check=True)
 runtime=os.pathsep.join(map(str,(classes,j,android,js)))
 args=[str(ROOT/'native-generator/document-flow-template070.zip')]
 for i in range(1,6):args.extend(map(str,(ROOT/f'artifacts/app{i}-goal.json',ROOT/f'artifacts/app{i}-source.zip',ROOT/f'artifacts/app{i}-native-source.zip')))
 subprocess.run([str(java),'-cp',runtime,'pl.localagent.ai.DocumentFlowSourceProbe070',*args],check=True)
 for i in range(1,6):
  host=(ROOT/f'artifacts/app{i}-source.zip').read_bytes();native=(ROOT/f'artifacts/app{i}-native-source.zip').read_bytes();goal=json.loads((ROOT/f'goals/app{i}.json').read_bytes())
  assert g.source_goal(native)==goal
  with zipfile.ZipFile(io.BytesIO(host)) as a,zipfile.ZipFile(io.BytesIO(native)) as b:assert a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist())
 print('PASS actual Android generator five JVM source outputs and Python exact member parity, including direct reader',flush=True)
if __name__=='__main__':main()
