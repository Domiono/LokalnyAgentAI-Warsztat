package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;import static pl.localagent.ai.Portable070.*;
/** Synthetic real WAV/PNG/CSV read, pause after concrete provider return before callback. */
public class TestPausedReceipt070 {
 static void require(boolean v,String msg){if(!v)throw new AssertionError(msg);}
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),storage=Paths.get(args[1]);Files.createDirectories(storage);
  final boolean[] cancel={false};final Map<String,Integer> reads=new HashMap<>();
  NativeReadPilot070 host=new NativeReadPilot070(digestBytes(utf8(root.toString())),new NativeReadPilot070.Source(){
   public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
   public byte[] read(String p)throws Exception{require(available(p),"scope");reads.put(p,reads.getOrDefault(p,0)+1);byte[] b=Files.readAllBytes(root.resolve(p));if(p.equals("Mono.wav"))cancel[0]=true;return b;}
  });
  String read="Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.";
  String crit="Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?";
  NativeReadPilot070.Prepared p=host.prepare(read,crit);byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Auth auth=new Auth(key,NativeReadPilot070.RUN_DOMAIN);Runner070.Store store=new Runner070.Store(storage);
  Map<String,Object> first=Runner070.run(p.plan,p.plan,p.reg,store,auth,false,()->cancel[0],e->{},()->System.nanoTime()/1000000);
  String initial=s(obj(arr(first.get("steps")).get(0)),"status");int count=reads.get("Mono.wav");cancel[0]=false;
  Map<String,Object> result=Runner070.run(p.plan,p.plan,p.reg,store,auth,true,()->false,e->{},()->System.nanoTime()/1000000);
  System.out.println("initial="+initial+" WAV reads before="+count+" after="+reads.get("Mono.wav")+" phase="+result.get("phase"));
  require("verified".equals(initial)&&count==reads.get("Mono.wav")&&"done".equals(result.get("phase")),"completed read replayed");
  require(n(NativeReadPilot070.view(result,true),"verified_count")==6,"full results");
  require(NativeReadPilot070.view(result,false).get("criterion_met")==null,"paused conclusion must not be presented");
  Path crashDir=storage.resolve("uncertain");Files.createDirectories(crashDir);Runner070.Store crashStore=new Runner070.Store(crashDir);
  Map<String,Runner070.Tool> reg=new HashMap<>(p.reg);Runner070.Tool original=reg.get("inspect_receipt");List<String> invoked=new ArrayList<>();String[] interrupted={null};
  class Crash extends Error{}
  reg.put("inspect_receipt",new Runner070.Tool(original.meta,original.auth,(s,d)->{Map<String,Object> value=original.call.run(s,d);require("verified".equals(value.get("status")),"actual criterion");interrupted[0]=s(s,"id");invoked.add(interrupted[0]);throw new Crash();},original.verify,original.saved));
  try{Runner070.run(p.plan,p.plan,reg,crashStore,auth,false,()->false,e->{},()->System.nanoTime()/1000000);throw new AssertionError("no crash");}catch(Crash expected){}
  reg.put("inspect_receipt",new Runner070.Tool(original.meta,original.auth,(s,d)->{invoked.add(s(s,"id"));return original.call.run(s,d);},original.verify,original.saved));
  Map<String,Object> after=Runner070.run(p.plan,p.plan,reg,crashStore,auth,true,()->false,e->{},()->System.nanoTime()/1000000);boolean held=false;
  for(Object e:arr(after.get("steps"))){Map<String,Object> row=obj(e);if(interrupted[0].equals(row.get("id")))held="blocked".equals(row.get("status"))&&"interrupted_unconfirmed".equals(row.get("reason"))&&row.get("result")==null;}
  require(held&&Collections.frequency(invoked,interrupted[0])==1&&n(NativeReadPilot070.view(after,true),"verified_count")==5,"uncertain nonretry replayed");
  System.out.println("PASS native uncertain nonretry held, other five verified, paused final conclusion absent");
 }
}
