"""Portable actual JVM compile/runtime gate. No device claim."""
import os,subprocess
from pathlib import Path
import proof,direct_reader_proof
ROOT=Path(__file__).resolve().parents[1]
def main():
 sdk=Path(os.environ['ANDROID_HOME']).resolve(strict=True)
 jar=sdk/'platforms'/'android-35'/'android.jar';json_jar=Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True)
 classes=ROOT/'classes-portable';classes.mkdir(exist_ok=True)
 java=Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java') if os.environ.get('JAVA_HOME') else 'java'
 subprocess.run([str(java),'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',os.pathsep.join(map(str,(jar,json_jar))),'-d',str(classes),*map(str,sorted((ROOT/'template').glob('*.java'))),str(ROOT/'tests/DocumentFlowProbe.java')],check=True)
 proof.CP=os.pathsep.join(map(str,(classes,json_jar)))
 proof.main();direct_reader_proof.main()
if __name__=='__main__':main()
