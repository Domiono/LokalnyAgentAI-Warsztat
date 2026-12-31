package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.io.*;import static pl.localagent.ai.Portable070.*;
/** Actual native read binder/provider with heldout method roles on JVM; not Android runtime. */
public final class TestNativeMethodsPlan070{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static NativeReadPilot070.Prepared prepare(NativeReadPilot070 host,String a,String b,String c)throws Exception{
  return host.prepare("Podaj liczbe kanalow "+a+", a w "+b+" rozdzielczosc i liczbe kolumn "+c+".","Czy te wyniki spelniaja warunki: "+a+" ma dokladnie 1 kanal i "+b+" ma dokladnie 400 x 220 i "+c+" ma dokladnie 2 kolumny?");
 }
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),dir=Paths.get(args[1]);Files.createDirectories(dir);String project=digestBytes(utf8(root.toString()));
  int[] count={0};NativeReadPilot070 host=new NativeReadPilot070(project,new NativeReadPilot070.Source(){
   public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
   public byte[] read(String p)throws Exception{if(!available(p))throw new IOException("scope");count[0]++;return Files.readAllBytes(root.resolve(p));}
  });
  NativeReadPilot070.Prepared one=prepare(host,"Glos.wav","Widok.png","Rejestr.csv"),two=prepare(host,"Echo.wav","Kadr.png","Wiersze.csv");
  byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Auth auth=new Auth(key,NativeReadPilot070.RUN_DOMAIN);
  Runner070.Store cp=new Runner070.Store(dir);ExperienceBank070.AtomicText at=new ExperienceBank070.AtomicText(){public String load()throws Exception{return cp.load();}public boolean cas(String old,String next)throws Exception{return cp.cas(old,next);}};
  ExperienceBank070.Bound b=ExperienceBank070.Bound.host(one.plan,one.plan,one.reg,()->project,at,true),c=ExperienceBank070.Bound.host(two.plan,two.plan,two.reg,()->project,at,true);
  check(b!=null&&c!=null&&count[0]==0&&ExperienceBank070.role(b).equals(ExperienceBank070.role(c)),"exact role and no preview source read");
  Map<String,Object> r=Runner070.run(one.plan,one.plan,one.reg,cp,auth,false,()->false,e->{},()->System.nanoTime()/1000000);
  check(s(NativeReadPilot070.view(r,true),"answer").contains("Warunki: 3 spełnionych, 0 niespełnionych."),"first actual provider");
  int after=count[0];check(after>0,"actual reads");String raw=cp.load();
  Map<String,Object> second=Runner070.run(two.plan,two.plan,two.reg,cp,auth,false,()->false,e->{},()->System.nanoTime()/1000000);
  String msg=s(NativeReadPilot070.view(second,true),"answer");check(msg.contains("Warunki: 1 spełnionych, 2 niespełnionych.")&&msg.contains("600 × 450")&&!raw.equals(cp.load()),"new provider independent");
  System.out.println("PASS JVM actual native binder heldout same role, preview no content reads, 3/3 -> 1/3 independent current provider");
 }
}
