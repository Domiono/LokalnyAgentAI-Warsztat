package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;import static pl.localagent.ai.Portable070.*;
/** Actual synthetic native parser/provider with existing files. JVM/ART runner. */
public class TestNativeReadPilot070{
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),storage=Paths.get(args[1]);Files.createDirectories(storage);
  String project=digestBytes(utf8(root.toString()));
  final int[] reads={0};
  NativeReadPilot070 host=new NativeReadPilot070(project,new NativeReadPilot070.Source(){
   public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
   public byte[] read(String p)throws Exception{if(!available(p))throw new IOException("scope");reads[0]++;return Files.readAllBytes(root.resolve(p));}
  });
  String read="Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.";
  String crit="Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?";
  NativeReadPilot070.Prepared p=host.prepare(read,crit);
  if(reads[0]!=0||Runner070.steps(p.plan).size()!=6)throw new AssertionError("preview");
  try{host.prepare(read,crit.replace("8000 Hz",""));throw new AssertionError("incomplete accepted");}catch(IOException expected){}
  byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Auth auth=new Auth(key,NativeReadPilot070.RUN_DOMAIN);
  Runner070.Store store=new Runner070.Store(storage);final boolean[] cancel={false};
  Map<String,Object> first=Runner070.run(p.plan,p.plan,p.reg,store,auth,false,()->cancel[0],e->{if("s2".equals(e.get("id"))&&"verified".equals(e.get("event")))cancel[0]=true;},()->System.nanoTime()/1000000);
  Map<String,Object> v=NativeReadPilot070.view(first,false);if(!"paused".equals(v.get("status"))||n(v,"verified_count")!=2)throw new AssertionError("pause");
  List<String> started=new ArrayList<>();NativeReadPilot070.Prepared restored=host.prepare(read,crit);
  Map<String,Object> result=Runner070.run(restored.plan,restored.plan,restored.reg,store,auth,true,()->false,e->{if("started".equals(e.get("event")))started.add(s(e,"id"));},()->System.nanoTime()/1000000);
  v=NativeReadPilot070.view(result,true);
  if(!"verified".equals(v.get("status"))||n(v,"verified_count")!=6||!Boolean.FALSE.equals(v.get("criterion_met"))||!started.equals(Arrays.asList("s3","s4","s5","s6")))throw new AssertionError("resume "+canonical(v));
  if(!s(v,"answer").contains("Warunki: 2 spełnionych, 1 niespełnionych."))throw new AssertionError("criteria");
  System.out.println("PLAN "+canonical(p.plan));System.out.println("RESULT "+canonical(result));
  System.out.println("PASS actual native parser/provider 6 steps, preview zero reads, incomplete held, cancellation and authenticated unfinished-only resume");
 }
}
