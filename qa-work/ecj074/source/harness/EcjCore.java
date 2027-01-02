package pl.bob.ecjqa;
import org.eclipse.jdt.core.compiler.batch.BatchCompiler;
import com.android.tools.r8.*;
import com.android.tools.r8.origin.Origin;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import java.security.*;
import java.util.concurrent.*;
/** A fixed invented source-only QA, independent of SDK stubs and no source execution. */
public final class EcjCore {
 public static String sha(byte[] b)throws Exception{StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();}
 public static final class Result {public boolean compiled;public String diagnostics;public SortedMap<String,String> classHashes=new TreeMap<>();public byte[] dex;}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Path regular(Path scope,String name)throws Exception{Path p=scope.resolve(name).toRealPath();need(p.startsWith(scope)&&Files.isRegularFile(p),"source path");return p;}
 public static Result check(Path root,boolean bad)throws Exception{
  root=root.toRealPath();Path boot=root.resolve("bootstrap").toRealPath(),empty=root.resolve("empty").toRealPath(),source=root.resolve(bad?"bad":"good").toRealPath(),output=root.resolve(bad?"bad-out":"good-out");
  need(boot.startsWith(root)&&empty.startsWith(root)&&source.startsWith(root)&&!Files.exists(output),"private scope");Files.createDirectory(output);
  need(sha(Files.readAllBytes(regular(boot,"java/lang/Object.class"))).equals("54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f"),"synthetic bootstrap identity");
  Path rate=regular(source,"Rate.java"),invoice=regular(source,"Invoice.java");
  StringWriter out=new StringWriter(),err=new StringWriter();Result r=new Result();
  String[] args={"-1.8","-proc:none","-encoding","UTF-8","-bootclasspath",boot.toString(),"-classpath",empty.toString(),"-sourcepath",empty.toString(),"-extdirs",empty.toString(),"-endorseddirs",empty.toString(),"-d",output.toString(),rate.toString(),invoice.toString()};
  r.compiled=BatchCompiler.compile(args,new PrintWriter(out),new PrintWriter(err),null);r.diagnostics=out.toString()+err.toString();
  need(r.diagnostics.length()<=8192,"diagnostics bound");
  if(bad){need(!r.compiled&&r.diagnostics.contains("Invoice.java")&&r.diagnostics.contains("The method total")&&r.diagnostics.contains("not applicable"),"wrong-arity negative not proven");
    // Discard all partial class outputs, including otherwise valid Rate.
    try(java.util.stream.Stream<Path> files=Files.walk(output)){Iterator<Path> it=files.sorted(Comparator.reverseOrder()).iterator();while(it.hasNext()){Path f=it.next();need(f.startsWith(output)&&!Files.isSymbolicLink(f),"scratch only");Files.delete(f);}}
    need(!Files.exists(output),"partial output cleanup");return r;
  }
  need(r.compiled,"compile failure");
  List<byte[]> classes=new ArrayList<>();
  try(java.util.stream.Stream<Path> walk=Files.walk(output)){Iterator<Path> it=walk.filter(Files::isRegularFile).sorted().iterator();while(it.hasNext()){Path f=it.next();need(f.startsWith(output)&&!Files.isSymbolicLink(f)&&f.toString().endsWith(".class"),"class scope");byte[] b=Files.readAllBytes(f);need(b.length>=10&&b.length<8192&&b[0]==(byte)0xca&&b[1]==(byte)0xfe&&b[2]==(byte)0xba&&b[3]==(byte)0xbe&&b[6]==0&&b[7]==52,"class version");classes.add(b);r.classHashes.put(output.relativize(f).toString().replace(File.separatorChar,'/'),sha(b));}}
  need(r.classHashes.keySet().equals(new TreeSet<>(Arrays.asList("pl/bob/ecjfixture/Invoice.class","pl/bob/ecjfixture/Rate.class"))),"exact class outputs");
  byte[][] result={null};boolean[] finished={false};
  D8Command.Builder builder=D8Command.builder().setMinApiLevel(35).setMode(CompilationMode.DEBUG).setProgramConsumer(new DexIndexedConsumer(){
    public void accept(int index,ByteDataView data,Set<String> descriptors,DiagnosticsHandler d){need(index==0&&result[0]==null&&data.getLength()<=65536&&descriptors.equals(new HashSet<>(Arrays.asList("Lpl/bob/ecjfixture/Invoice;","Lpl/bob/ecjfixture/Rate;"))),"exact DEX scope");result[0]=data.copyByteData();}
    public void finished(DiagnosticsHandler d){finished[0]=true;}
  });
  for(byte[] b:classes)builder.addClassProgramData(b,Origin.unknown());
  ExecutorService pool=Executors.newFixedThreadPool(2);try{D8.run(builder.build(),pool);}finally{pool.shutdownNow();}
  byte[] dex=result[0];need(finished[0]&&dex!=null&&dex.length>=112&&dex[0]=='d'&&dex[1]=='e'&&dex[2]=='x'&&dex[3]==10,"DEX output");r.dex=dex;
  return r;
 }
}
