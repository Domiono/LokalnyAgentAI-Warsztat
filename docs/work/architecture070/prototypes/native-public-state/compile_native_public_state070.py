from pathlib import Path
import os,runpy
here=Path(__file__).resolve().parent
previous=Path(os.environ.get('BOB_ANDROID_DIRECT_CAPTURE_DIR',str(here.parent/'android-direct-capture')))
CORE=(previous/'PublicCaptureBridge070.java').read_text(encoding='utf-8').replace('package pl.localagent.ai;\n','',1)
STATE=(here/'NativePublicState070.java').read_text(encoding='utf-8')
KEYS=(here/'PublicPilotKeys070.java').read_text(encoding='utf-8')
WRAPPER=(here/'AndroidPublicState070.java').read_text(encoding='utf-8')
propose=runpy.run_path(str(previous/'propose_public_web_java070.py'))['propose']
from pathlib import Path
import os,subprocess,sys
root=Path('recovery070/candidate70/bob-android/src').resolve()
import json,hashlib
manifest=json.loads(Path('recovery070/candidate70-hashes-stage4.json').read_text());paths=[p for p in manifest if p.startswith('bob-android/src/') and p.endswith('.java')];assert len(paths)==630 and all(hashlib.sha256((Path('recovery070/candidate70')/p).read_bytes()).hexdigest()==manifest[p] for p in paths);print('STAGE4 EXACT JAVA BASELINE',len(paths),flush=True)
sdk=Path('recovery070-programming/sdk/platforms/android-35/android.jar').resolve()
jsoup=Path('recovery069/exact-source/bob-android/vendor/jsoup-1.24.1.jar').resolve()
base=root/'pl/localagent/ai/PublicWeb.java'
names=['PublicWeb.java','PublicCaptureBridge070.java','NativePublicState070.java','PublicPilotKeys070.java','AndroidPublicState070.java']
files=[propose(base.read_text()),'package pl.localagent.ai;\n'+CORE,STATE,KEYS,WRAPPER]
fds=[]
for n,v in zip(names,files):
 fd=os.memfd_create(n,0);os.write(fd,v.encode('utf-8'));os.lseek(fd,0,0);fds.append(fd)
java=r'''
import javax.tools.*;
import java.util.*;
import java.net.*;
import java.io.*;
import java.nio.file.*;
class CompileAndroid070 {
 static void run()throws Exception{
  JavaCompiler compiler=ToolProvider.getSystemJavaCompiler();
  DiagnosticCollector<JavaFileObject> diagnostics=new DiagnosticCollector<>();
  StandardJavaFileManager standard=compiler.getStandardFileManager(diagnostics,null,null);
  List<File> fs=new ArrayList<>();try(java.util.stream.Stream<Path> paths=Files.walk(Paths.get(System.getProperty("bob.root")))){paths.filter(p->p.toString().endsWith(".java")&&!p.getFileName().toString().equals("PublicWeb.java")).forEach(p->fs.add(p.toFile()));}
  List<JavaFileObject> units=new ArrayList<>();for(JavaFileObject u:standard.getJavaFileObjectsFromFiles(fs))units.add(u);
  String[] names=System.getProperty("bob.names").split(",");
  for(int i=0;i<names.length;i++){String code=new String(Files.readAllBytes(Paths.get(System.getProperty("bob.fd"+i))),java.nio.charset.StandardCharsets.UTF_8);units.add(new SimpleJavaFileObject(URI.create("string:///pl/localagent/ai/"+names[i]),JavaFileObject.Kind.SOURCE){public CharSequence getCharContent(boolean ignore){return code;}});}
  final int[] classes={0};
  JavaFileManager fm=new ForwardingJavaFileManager<StandardJavaFileManager>(standard){public JavaFileObject getJavaFileForOutput(Location l,String name,JavaFileObject.Kind kind,FileObject sibling){return new SimpleJavaFileObject(URI.create("mem:///"+name.replace('.','/')+kind.extension),kind){public OutputStream openOutputStream(){classes[0]++;return new OutputStream(){public void write(int b){} public void write(byte[] b,int off,int len){}};}};}};
  String cp=System.getProperty("bob.cp");boolean ok=compiler.getTask(null,fm,diagnostics,Arrays.asList("-source","8","-target","8","-classpath",cp,"-encoding","UTF-8","-proc:none"),null,units).call();
  for(Diagnostic<?> d:diagnostics.getDiagnostics())System.out.println(d.getKind()+":"+d.getMessage(Locale.ROOT));
  if(!ok||classes[0]<600){System.out.println("ANDROID SDK COMPILE FAILED");System.exit(1);}
  System.out.println("NATIVE PUBLIC STATE SDK35 JAVAC SOURCE8 PASS "+units.size()+" sources "+classes[0]+" classes");System.exit(0);
 }
}
CompileAndroid070.run();
/exit
'''
try:
 cmd=['java','-Xmx768m','-Dbob.root='+str(root),'-Dbob.cp='+str(sdk)+':'+str(jsoup),'-Dbob.names='+','.join(names)]+['-Dbob.fd'+str(i)+'=/proc/self/fd/'+str(f) for i,f in enumerate(fds)]+['-m','jdk.jshell/jdk.internal.jshell.tool.JShellToolProvider','--execution','local']
 r=subprocess.run(cmd,input=java.encode(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=150,pass_fds=tuple(fds));out=r.stdout.decode(errors='replace');print(out);sys.exit(0 if r.returncode==0 and 'NATIVE PUBLIC STATE SDK35 JAVAC SOURCE8 PASS' in out else 1)
except subprocess.TimeoutExpired as e:
 print((e.output or b'').decode(errors='replace'));sys.exit(1)
finally:
 for f in fds:os.close(f)
