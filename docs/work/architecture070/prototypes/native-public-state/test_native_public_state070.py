from pathlib import Path
import os
here=Path(__file__).resolve().parent
previous=Path(os.environ.get('BOB_ANDROID_DIRECT_CAPTURE_DIR',str(here.parent/'android-direct-capture')))
CORE=(previous/'PublicCaptureBridge070.java').read_text(encoding='utf-8')
STATE=(here/'NativePublicState070.java').read_text(encoding='utf-8')
TEST=(here/'native_public_state_fixture070.jsh').read_text(encoding='utf-8')
from pathlib import Path
import subprocess,re,sys
base=Path('recovery069/exact-source/bob-android/src/pl/localagent/ai')
def raw(name):return (base/(name+'.java')).read_text()
def snippet(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def cls(name,body):return 'final class '+name+' {\n'+body+'\n}\n'
def strip(s):return '\n'.join(l for l in s.splitlines() if not l.startswith('package ') and not l.startswith('import '))+'\n'
def line(s,needle):return next(l for l in s.splitlines() if needle in l)
imports='''import java.util.*;
import java.util.regex.*;
import java.util.function.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.io.*;
import java.net.*;
import java.nio.*;
import java.nio.charset.*;
import java.text.*;
import java.security.*;
import javax.crypto.*;
import javax.crypto.spec.*;
import org.json.*;
import org.jsoup.*;
import org.jsoup.nodes.*;
import org.jsoup.parser.Parser;
import org.jsoup.select.*;
'''
s=imports
s+=cls('ArtifactPhoto',line(raw('ArtifactPhoto'),'static String sha(byte[]'))
s+=strip(raw('GoalContract068'))
r=raw('ResearchStop059');s+=strip(r[:r.index('    private ResearchCheckpoint068')]+r[r.index('    static final class Cancelled'):])
s+=strip(raw('PublicHttpHeaders'));p=raw('PublicWeb')
s+=cls('PublicWeb',line(p,'private static final int CAP')+'\n'+line(p,'private static final Pattern DOMAIN')+'\n'+snippet(p,'    static boolean validHost','    static final class RateLimit')+snippet(p,'    private static byte[] body','    static final class Page'))
s+=cls('NaturalChat',line(raw('NaturalChat'),'static String fold('))
s+=cls('ResearchPolicy',line(raw('ResearchPolicy'),'static String fold('))
p=raw('PersonalMemory');s+=cls('PersonalMemory',snippet(p,'    private static final Pattern SENSITIVE','    private static final Pattern SPACES')+line(p,'private static final Pattern SPACES')+'\n'+line(p,'private static final Pattern FORMATTING')+'\n'+snippet(p,'    static boolean sensitive','    static boolean commandSensitive'))
p=raw('ProjectReadPolicy');s+=cls('ProjectReadPolicy',line(p,'private static final Pattern SECRET')+'\n'+line(p,'static String scrub'))
p=raw('GoalPublicResearch068');s+=cls('GoalPublicResearch068',line(p,'static final Pattern VETO')+'\n'+snippet(p,' static boolean addressLookup',' static boolean authorized'))
s+=strip(raw('PublicSearchPolicy'));p=raw('PublicResearch');s+=cls('PublicResearch',snippet(p,' static String resourceKey',' static List<JSONObject> ordered'))
p=raw('DirectCompare055');s+=strip(p[:p.index(' static PublicResearch.Result run')]+ '}')
p=raw('SectionEvidence066');s+=cls('SectionEvidence066',snippet(p,' static List<String[]> collect',' static String[] choose'))
p=raw('PublicReferences068');s+=cls('PublicReferences068',line(p,'static final Pattern CUE')+'\n'+line(p,'static String clean')+'\n'+snippet(p,' static List<String[]> raw',' static JSONArray capture'))
p=raw('InternalReferences069');s+=cls('InternalReferences069',snippet(p,' static List<String[]> raw',' static JSONArray capture'))
s+=strip(raw('VisibleEvidence'));s+=strip(raw('PageCharset059'))

t=TEST
mark=t.index('\n{\n')
t=t[:mark]+'\nfinal class BridgeTest070 { public static void main(String[] args)throws Exception {'+t[mark+3:]
t=t.replace('System.out.println("NATIVE PUBLIC STATE ACTUAL JVM PASS");System.exit(0);','System.out.println("NATIVE PUBLIC STATE ACTUAL JVM PASS");').replace('\n/exit','\n}')
s+=strip(Path('recovery070/autonomy/native-read-pilot070/bob-android/src/pl/localagent/ai/Portable070.java').read_text())+strip(CORE)+strip(STATE)+t
import os
fd=os.memfd_create('bob-bridge070-source',0);os.write(fd,s.encode('utf-8'));os.lseek(fd,0,0)
jar=str(Path('recovery069/exact-source/bob-android/vendor/jsoup-1.24.1.jar').resolve())+':'+str(Path('recovery070/images-integration/json-20240303.jar').resolve())
compiler=r'''
import javax.tools.*;
import java.util.*;
import java.net.*;
import java.io.*;
import java.nio.file.*;
class InMemory070 {
 static void run()throws Exception{
  String source=new String(Files.readAllBytes(Paths.get(System.getProperty("bob.src"))),java.nio.charset.StandardCharsets.UTF_8);
  String jar=System.getProperty("bob.jar");
  JavaCompiler compiler=ToolProvider.getSystemJavaCompiler();
  Map<String,ByteArrayOutputStream> classes=new HashMap<>();
  DiagnosticCollector<JavaFileObject> diagnostics=new DiagnosticCollector<>();
  StandardJavaFileManager standard=compiler.getStandardFileManager(diagnostics,null,null);
  JavaFileManager fm=new ForwardingJavaFileManager<StandardJavaFileManager>(standard){
   public JavaFileObject getJavaFileForOutput(Location l,String name,JavaFileObject.Kind kind,FileObject sibling){return new SimpleJavaFileObject(URI.create("mem:///"+name.replace('.','/')+kind.extension),kind){public OutputStream openOutputStream(){ByteArrayOutputStream out=new ByteArrayOutputStream();classes.put(name,out);return out;}};}
  };
  JavaFileObject unit=new SimpleJavaFileObject(URI.create("string:///BridgeTest070.java"),JavaFileObject.Kind.SOURCE){public CharSequence getCharContent(boolean ignore){return source;}};
  boolean ok=compiler.getTask(null,fm,diagnostics,Arrays.asList("-source","8","-target","8","-classpath",jar),null,Arrays.asList(unit)).call();
  for(Diagnostic<?> d:diagnostics.getDiagnostics())System.out.println(d.getKind()+":"+d.getMessage(Locale.ROOT));
  if(!ok)throw new IllegalStateException("Compile failed");
  ClassLoader loader=new ClassLoader(InMemory070.class.getClassLoader()){protected Class<?> findClass(String name)throws ClassNotFoundException{ByteArrayOutputStream b=classes.get(name);if(b==null)throw new ClassNotFoundException(name);byte[] v=b.toByteArray();return defineClass(name,v,0,v.length);}};
  Class<?> c=loader.loadClass("BridgeTest070");java.lang.reflect.Method method=c.getDeclaredMethod("main",String[].class);method.setAccessible(true);method.invoke(null,(Object)new String[0]);System.out.println("JAVAC SOURCE8 + JVM EXIT VERIFIED");System.exit(0);
 }
}
InMemory070.run();
/exit
'''
try:
 r=subprocess.run(['java','-Dbob.src=/proc/self/fd/'+str(fd),'-Dbob.jar='+jar,'-cp',jar,'-m','jdk.jshell/jdk.internal.jshell.tool.JShellToolProvider','--execution','local','--class-path',jar],input=compiler.encode(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=45,pass_fds=(fd,))
except subprocess.TimeoutExpired as e:
 print((e.output or b'').decode(errors='replace'));sys.exit(1)
finally:os.close(fd)
out=r.stdout.decode(errors='replace');print(out);sys.exit(0 if r.returncode==0 and 'NATIVE PUBLIC STATE ACTUAL JVM PASS' in out and 'JAVAC SOURCE8 + JVM EXIT VERIFIED' in out and 'Exception ' not in out and '|  Error:' not in out else 1)
