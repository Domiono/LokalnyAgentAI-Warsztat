package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.io.*;import static pl.localagent.ai.Portable070.*;
/** Actual JVM native binder/provider with independent byte recheck and synthetic HMAC keys. */
public final class TestRepeatedMethods070{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static NativeReadPilot070.Prepared prepare(NativeReadPilot070 h,String a,String b,String c,int channels)throws Exception{
  return h.prepare("Podaj liczbę kanałów "+a+", a w "+b+" rozdzielczość i liczbę kolumn "+c+".","Czy te wyniki spełniają warunki: "+a+" ma dokładnie "+channels+(channels==1?" kanał":" kanały")+" i "+b+" ma dokładnie 400 x 220 i "+c+" ma dokładnie 2 kolumny?");
 }
 static ExperienceBank070.AtomicText at(Runner070.Store s){return new ExperienceBank070.AtomicText(){public String load()throws Exception{return s.load();}public boolean cas(String old,String next)throws Exception{return s.cas(old,next);}};}
 static byte[] key(){byte[] x=new byte[32];new java.security.SecureRandom().nextBytes(x);return x;}
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),dir=Paths.get(args[1]);String project=digestBytes(utf8(root.toString()));
  Files.createDirectories(dir.resolve("cp"));Files.createDirectories(dir.resolve("bank"));Runner070.Store cp=new Runner070.Store(dir.resolve("cp")),db=new Runner070.Store(dir.resolve("bank"));
  final int[] reads={0};final String[] scope={project};final long[] t={100000};
  NativeReadPilot070 host=new NativeReadPilot070(project,new NativeReadPilot070.Source(){
   public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
   public byte[] read(String p)throws Exception{if(!available(p))throw new IOException("scope");reads[0]++;return Files.readAllBytes(root.resolve(p));}
  });
  NativeReadPilot070.Prepared one=prepare(host,"Lektor.wav","Plansza.png","Dane.csv",1),two=prepare(host,"Tlo.wav","Ikona.png","Cennik.csv",1),three=prepare(host,"Dzwiek.wav","Baner.png","Spis.csv",1),different=prepare(host,"Proba.wav","Karta.png","Sklad.csv",2);
  Auth auth=new Auth(key(),NativeReadPilot070.RUN_DOMAIN);byte[] bankKey=key();
  ExperienceBank070.Fresh fresh=(b,row)->{
   List<Object> steps=Runner070.steps(b.plan),rs=arr(row.get("steps"));
   for(int i=0;i<steps.size();i++){Map<String,Object>s=obj(steps.get(i));if("inspect_receipt".equals(s.get("tool")))continue;
    byte[] raw=host.source.read(s(obj(s.get("args")),"path"));Map<String,Object>r=obj(obj(rs.get(i)).get("result"));Map<String,Object>e=obj(r.get("evidence"));
    String msg=NativeReadPilot070.report(s(s,"tool"),raw);
    if(!digestBytes(raw).equals(e.get("source_sha"))||!msg.equals(r.get("message"))||!digest(msg).equals(e.get("report_sha")))return false;
   }return true;
  };
  ExperienceBank070 bank=new ExperienceBank070(at(db),auth,bankKey,()->t[0],fresh,()->scope[0]);String[] rid=new String[2];ExperienceBank070.Preview old=null;
  NativeReadPilot070.Prepared[] seeds={one,two};
  ExperienceBank070.Bound target=ExperienceBank070.Bound.host(three.plan,three.plan,three.reg,()->scope[0],at(cp),true);
  for(int i=0;i<seeds.length;i++){
   NativeReadPilot070.Prepared p=seeds[i];Map<String,Object>r=Runner070.run(p.plan,p.plan,p.reg,cp,auth,false,()->false,e->{},()->System.nanoTime()/1000000);
   check(s(NativeReadPilot070.view(r,true),"answer").contains("Warunki: 3 spełnionych, 0 niespełnionych."),"real seed");
   ExperienceBank070.Bound b=ExperienceBank070.Bound.host(p.plan,p.plan,p.reg,()->scope[0],at(cp),true);
   String raw=cp.load();ExperienceBank070.TeachApproval a=new ExperienceBank070.TeachApproval(project,b.execution(),ExperienceBank070.rawSha(raw));rid[i]=bank.teach(b,raw,a);check(rid[i]!=null,"fresh explicit verified teach");
   check(bank.teach(b,raw,a)==null,"no replay");
   if(i==0){old=bank.preview(target);check(old!=null,"initial advisory");}
   t[0]++;
  }
  check(!rid[0].equals(rid[1]),"separate receipts");check(bank.listCurrent().size()==1,"coalesced exact role");
  int after=reads[0];ExperienceBank070.Preview preview=bank.preview(target);check(preview!=null&&preview.receipt.equals(rid[1])&&reads[0]==after,"current target advisory no source read");
  check(!bank.confirm(target,old,new ExperienceBank070.SelectApproval(old.receipt,old.project,old.execution)),"old preview superseded by bank CAS");
  check(bank.confirm(target,preview,new ExperienceBank070.SelectApproval(preview.receipt,preview.project,preview.execution)),"explicit current advisory only");
  ExperienceBank070.Bound other=ExperienceBank070.Bound.host(different.plan,different.plan,different.reg,()->scope[0],at(cp),true);
  check(bank.preview(other)==null,"different threshold");scope[0]=digestBytes(utf8("foreign synthetic"));check(bank.preview(target)==null,"foreign");scope[0]=project;
  t[0]=1;check(bank.preview(target)==null,"clock rollback");t[0]=100002;
  bank=new ExperienceBank070(at(db),auth,bankKey,()->t[0],fresh,()->scope[0]);check(bank.preview(target)!=null,"same authenticated restart");
  ExperienceBank070 bad=new ExperienceBank070(at(db),auth,key(),()->t[0],fresh,()->scope[0]);check(bad.preview(target)==null,"foreign bank key");
  check(bank.revoke(rid[1],true)&&bank.preview(target)==null,"user revocation holds");
  Map<String,Object>r=Runner070.run(three.plan,three.plan,three.reg,cp,auth,false,()->false,e->{},()->System.nanoTime()/1000000);
  check(s(NativeReadPilot070.view(r,true),"answer").contains("Warunki: 1 spełnionych, 2 niespełnionych."),"fresh current provider result not memory");
  String raw=cp.load();check(bank.teach(target,raw,new ExperienceBank070.TeachApproval(project,target.execution(),ExperienceBank070.rawSha(raw)))==null,"revoked role not revived");
  check(bank.listCurrent().size()==1,"no new record for revoked role");
  System.out.println("PASS JVM actual typed provider + independent byte checks: coalesced repeat, replay/preview-CAS/current-scope/threshold/clock/foreign key/revoke; fresh 3/3→1/3, no preview reads");
 }
}
