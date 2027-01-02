package pl.bob.ecjcoreqa;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;
import org.eclipse.jdt.internal.compiler.*;
import org.eclipse.jdt.internal.compiler.Compiler;
import org.eclipse.jdt.internal.compiler.env.*;
import org.eclipse.jdt.internal.compiler.batch.CompilationUnit;
import org.eclipse.jdt.internal.compiler.classfmt.ClassFileReader;
import org.eclipse.jdt.internal.compiler.impl.CompilerOptions;
import org.eclipse.jdt.internal.compiler.problem.DefaultProblemFactory;
import org.eclipse.jdt.core.compiler.CategorizedProblem;
/** Fixed offline synthetic compilation only; all references are preselected byte arrays. */
public final class CoreCompile {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 public static String sha(byte[] b)throws Exception{StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();}
 static String dots(char[][] v){StringJoiner out=new StringJoiner(".");if(v!=null)for(char[] e:v)out.add(new String(e));return out.toString();}
 static String join(String p,String n){return p.isEmpty()?n:p+"."+n;}
 private static final class Scope implements INameEnvironment {
  final Map<String,ICompilationUnit> src;final Map<String,ClassFileReader> bin;final Set<String> pkg=new HashSet<>();int calls=0;
  Scope(Map<String,ICompilationUnit> s,Map<String,ClassFileReader> b){src=new TreeMap<>(s);bin=new TreeMap<>(b);for(String n:src.keySet())add(n);for(String n:bin.keySet())add(n);}
  void add(String n){for(int dot=n.indexOf('.');dot>=0;dot=n.indexOf('.',dot+1))pkg.add(n.substring(0,dot));}
  NameEnvironmentAnswer find(String n){need(++calls<=8192,"scope lookup bound");if(src.containsKey(n))return new NameEnvironmentAnswer(src.get(n),null);if(bin.containsKey(n))return new NameEnvironmentAnswer(bin.get(n),null);return null;}
  public NameEnvironmentAnswer findType(char[][] n){return find(dots(n));}
  public NameEnvironmentAnswer findType(char[] n,char[][] p){return find(join(dots(p),new String(n)));}
  public boolean isPackage(char[][] parent,char[] n){need(++calls<=8192,"scope lookup bound");return pkg.contains(join(dots(parent),new String(n)));}
  public void cleanup(){/* maps hold only bounded explicit input and no file handles */}
 }
 public static final class Result {public boolean ok;public int seen,lookups,discarded;public final List<String> diagnostics=new ArrayList<>();public final SortedMap<String,byte[]> classes=new TreeMap<>();}
 public static Result check(SortedMap<String,String> sources,byte[] bootstrap)throws Exception{
  need(sources.size()>=2&&sources.size()<=4&&sha(bootstrap).equals("54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f"),"fixed synthetic API floor");
  Map<String,ICompilationUnit> units=new TreeMap<>();Set<String> names=new TreeSet<>();for(Map.Entry<String,String> e:sources.entrySet()){
    String n=e.getKey();need(n.matches("[A-Za-z][A-Za-z0-9]*(?:\\.[A-Za-z][A-Za-z0-9]*){2,6}")&&n.startsWith("pl.bob.")&&e.getValue().length()<=4096,"fixed bounded file");String p=n.replace('.','/')+".java";need(names.add(p),"duplicate unit");units.put(n,new CompilationUnit(e.getValue().toCharArray(),p,"UTF-8"));}
  Map<String,ClassFileReader> binaries=new TreeMap<>();binaries.put("java.lang.Object",new ClassFileReader(bootstrap,"java/lang/Object.class".toCharArray()));Scope scope=new Scope(units,binaries);
  Result r=new Result();Set<String> seen=new HashSet<>();Map<String,String> settings=new HashMap<>();for(String key:Arrays.asList(CompilerOptions.OPTION_Source,CompilerOptions.OPTION_TargetPlatform,CompilerOptions.OPTION_Compliance))settings.put(key,CompilerOptions.VERSION_1_8);
  settings.put(CompilerOptions.OPTION_Process_Annotations,CompilerOptions.DISABLED);settings.put(CompilerOptions.OPTION_GenerateClassFiles,CompilerOptions.ENABLED);settings.put(CompilerOptions.OPTION_LineNumberAttribute,CompilerOptions.GENERATE);settings.put(CompilerOptions.OPTION_SourceFileAttribute,CompilerOptions.GENERATE);
  Compiler compiler=new Compiler(scope,DefaultErrorHandlingPolicies.proceedWithAllProblems(),new CompilerOptions(settings),result->{
   String file=new String(result.getFileName());need(names.contains(file)&&seen.add(file),"exact result identity");
   CategorizedProblem[] errors=result.getErrors();if(errors!=null)for(CategorizedProblem p:errors){need(p.isError()&&r.diagnostics.size()<32&&p.getMessage().length()<=512,"diagnostics bound");r.diagnostics.add(file+":"+p.getSourceLineNumber()+":"+p.getID()+":"+p.getMessage());}
   for(ClassFile c:result.getClassFiles()){String key=new String(c.fileName())+".class";byte[] b=c.getBytes();need(key.startsWith("pl/bob/")&&key.matches("pl/bob/[A-Za-z0-9/]+\\.class")&&b.length>=10&&b.length<=8192&&b[0]==(byte)0xca&&b[1]==(byte)0xfe&&b[2]==(byte)0xba&&b[3]==(byte)0xbe&&b[6]==0&&b[7]==52&&r.classes.size()<8,"class output boundary");need(r.classes.put(key,b)==null,"duplicate class");}
  },new DefaultProblemFactory(Locale.ROOT));
  need(compiler.annotationProcessorManager==null,"unexpected annotation processor");compiler.compile(units.values().toArray(new ICompilationUnit[0]));need(compiler.annotationProcessorManager==null,"unexpected annotation processor after compile");r.seen=seen.size();r.lookups=scope.calls;need(seen.equals(names),"missing compiler result");r.ok=r.diagnostics.isEmpty();if(!r.ok){r.discarded=r.classes.size();r.classes.clear();}else{Set<String> expected=new TreeSet<>();for(String n:sources.keySet())expected.add(n.replace('.','/')+".class");need(r.classes.keySet().equals(expected),"exact classes");}return r;
 }
}
