package pl.localagent.ai;
import android.content.SharedPreferences;
import org.json.*;
import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import static pl.localagent.ai.Portable070.*;

/** Actual native parser/runner/receipt against JVM file-backed SharedPreferences test double. */
public final class TestNativeTurnFrame070 {
 static final String READ="Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.";
 static final String CRIT="Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?";
 static final String DRAFT="Czy poprzednie pomiary wystarczają do oceny?";
 static final byte[] KEY=new byte[32]; // explicitly nonsecret synthetic fixture only
 interface Throwing{void run()throws Exception;}
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void held(Throwing f)throws Exception{try{f.run();throw new AssertionError("expected HOLD");}catch(IOException|IllegalArgumentException expected){}}
 static final class DiskPrefs {
  final Path file;Map<String,Object> data;boolean failNext=false;
  final SharedPreferences prefs;
  DiskPrefs(Path path)throws Exception{
   file=path;data=Files.exists(file)?obj(parse(new String(Files.readAllBytes(file),java.nio.charset.StandardCharsets.UTF_8))):map();
   prefs=(SharedPreferences)Proxy.newProxyInstance(SharedPreferences.class.getClassLoader(),new Class<?>[]{SharedPreferences.class},this::call);
  }
  Object call(Object p,Method m,Object[] a)throws Exception {
   switch(m.getName()){
    case "getString":case "getBoolean":return data.getOrDefault(a[0],a[1]);
    case "contains":return data.containsKey(a[0]);
    case "edit":return editor();
    case "getAll":return new HashMap<>(data);
    default:throw new UnsupportedOperationException(m.getName());
   }
  }
  SharedPreferences.Editor editor(){
   Map<String,Object> updates=map();Set<String> deletes=new HashSet<>();
   return (SharedPreferences.Editor)Proxy.newProxyInstance(SharedPreferences.Editor.class.getClassLoader(),new Class<?>[]{SharedPreferences.Editor.class},(p,m,a)->{
    switch(m.getName()){
     case "putString":case "putBoolean":updates.put((String)a[0],a[1]);deletes.remove(a[0]);return p;
     case "remove":deletes.add((String)a[0]);updates.remove(a[0]);return p;
     case "commit":{
      if(failNext){failNext=false;return false;}
      Map<String,Object> n=new LinkedHashMap<>(data);for(String k:deletes)n.remove(k);n.putAll(updates);
      Path tmp=file.resolveSibling(file.getFileName()+".tmp");Files.write(tmp,utf8(canonical(n)));
      Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);data=n;return true;
     }
     default:throw new UnsupportedOperationException(m.getName());
    }
   });
  }
 }
 static class H{
  final DiskPrefs db;final AndroidReadState070 state;final NativeReadPilot070 host;final NativeTurnFrame070 frame;final int[] reads={0};long clock=1000;boolean denyRead=false;
  H(Path root,Path store)throws Exception{
   db=new DiskPrefs(store);
   state=new AndroidReadState070(db.prefs,new Auth(KEY,NativeReadPilot070.LIVE_DOMAIN),new Auth(KEY,NativeReadPilot070.RUN_DOMAIN));
   host=new NativeReadPilot070(digestBytes(utf8(root.toString())),new NativeReadPilot070.Source(){
    public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
    public byte[] read(String p)throws Exception{if(denyRead)throw new AssertionError("unexpected source acquisition");reads[0]++;return Files.readAllBytes(root.resolve(p));}
   });
   frame=new NativeTurnFrame070(state,host,new Auth(KEY,NativeTurnFrame070.DOMAIN),()->clock);
  }
  JSONArray history()throws Exception{return new JSONArray(db.prefs.getString("chat_history","[]"));}
  void init()throws Exception{
   check(db.prefs.edit().putBoolean(NativeReadPilot070.ENABLED,true).commit(),"enabled");
   frame.enable(true);frame.rotateIngress(new JSONArray(),true);
  }
  void signed()throws Exception{
   NativeReadPilot070.Prepared p=host.prepare(READ,CRIT);
   JSONArray h=state.begin(history(),p);Map<String,Object>x=state.load();
   Runner070.Storage store=state.store(x);
   Map<String,Object> r=Runner070.run(p.plan,p.plan,p.reg,store,state.runAuth,false,()->false,e->{},()->System.nanoTime()/1000000);
   check("verified".equals(NativeReadPilot070.view(r,true).get("status")),"actual receipt");
   state.publish(h,host,x,r);
   check(reads[0]%9==0,"actual 3 source snapshots x3");
  }
 }
 static void setup(Path root,Path store)throws Exception{
  H h=new H(root,store);h.init();h.signed();h.denyRead=true;
  Map<String,Object>x=h.frame.offer(DRAFT,true);
  check("signed_local_read".equals(x.get("binding")),"binding");
  check(h.reads[0]==9,"no new read");
  System.out.println("PASS actual signed native read receipt, six verified steps, nine reads, zero new reads during frame offer");
 }
 static void consume(Path root,Path store)throws Exception{
  H h=new H(root,store);h.denyRead=true;
  Map<String,Object>x=h.frame.restore(DRAFT,true),r=h.frame.choose(s(x,"token"),DRAFT,"continue",true);
  check("historical_evidence".equals(r.get("status"))&&s(r,"answer").contains("nie sprawdzałem go ponownie")&&h.reads[0]==0,"historical no new read");
  System.out.println("PASS continued exact historical receipt without reread; claim consumed");System.out.flush();Runtime.getRuntime().halt(73);
 }
 static void replay(Path root,Path store)throws Exception{
  H h=new H(root,store);h.denyRead=true;held(()->h.frame.restore(DRAFT,true));
  check(h.reads[0]==0,"no replay reads");System.out.println("PASS actual JVM abrupt process exit and persisted no replay");
 }
 static void exercise(Path root,Path store)throws Exception{
  H h=new H(root,store);h.init();h.signed();h.denyRead=true;
  Map<String,Object>x=h.frame.offer(DRAFT,true);String raw=h.db.prefs.getString(NativeTurnFrame070.KEY,null);
  held(()->h.frame.choose(s(x,"token"),DRAFT,"continue",false));
  byte[] wrongKey=new byte[32];wrongKey[0]=1;
  NativeTurnFrame070 wrong=new NativeTurnFrame070(h.state,h.host,new Auth(wrongKey,NativeTurnFrame070.DOMAIN),()->1000);
  held(()->wrong.restore(DRAFT,true));
  check(h.db.prefs.edit().putString(NativeTurnFrame070.KEY,raw.replace("offered","consumed")).commit(),"mutate");
  held(()->h.frame.restore(DRAFT,true));
  check(h.db.prefs.edit().putString(NativeTurnFrame070.KEY,raw).commit(),"restore fixture");
  check(h.db.prefs.edit().putString(NativeTurnFrame070.KEY,raw.substring(0,1)+"\"format\":\"bad\","+raw.substring(1)).commit(),"duplicate");
  held(()->h.frame.restore(DRAFT,true));
  check(h.db.prefs.edit().putString(NativeTurnFrame070.KEY,raw).commit(),"restore duplicate");
  String hist=h.db.prefs.getString("chat_history","[]");JSONArray changed=new JSONArray(hist);
  AndroidReadState070.last(changed).put("content","Nieprawdziwy aktualny wynik");
  check(h.db.prefs.edit().putString("chat_history",changed.toString()).commit(),"forge presentation");
  held(()->h.frame.restore(DRAFT,true));
  check(h.db.prefs.edit().putString("chat_history",hist).commit(),"restore visible presentation");
  h.clock+=301;held(()->h.frame.restore(DRAFT,true));h.clock=1000;
  Path csv=root.resolve("Tabela.csv");byte[] old=Files.readAllBytes(csv);
  try{
   Files.write(csv,utf8("Nazwa,Cena\nA,1\nB,2\nC,3\n"));
   Map<String,Object> historical=h.frame.choose(s(x,"token"),DRAFT,"continue",true);
   check(s(historical,"answer").contains("rekordy danych 2")&&s(historical,"answer").contains("nie sprawdzałem go ponownie"),"historical drift not fresh");
  }finally{Files.write(csv,old);}
  Map<String,Object> newFrame=h.frame.offer(DRAFT,true);String oldFrame=h.db.prefs.getString(NativeTurnFrame070.KEY,null);
  JSONArray same=h.history();h.frame.rotateIngress(same,true);
  check(h.db.prefs.edit().putString(NativeTurnFrame070.KEY,oldFrame).commit(),"replayed old frame only");
  held(()->h.frame.restore(DRAFT,true));
  Map<String,Object> unknown=h.frame.offer(DRAFT,true);
  check("unbound".equals(unknown.get("binding")),"unsigned/stale anchor held");
  held(()->h.frame.choose(s(unknown,"token"),DRAFT,"continue",true));
  JSONArray interrupted=new JSONArray().put(new JSONObject().put("role","user").put("content","Ułóż opowiadanie o porcie.")).put(new JSONObject().put("role","assistant").put("content","Brak modelu.").put("anchor",new JSONObject().put("kind","interrupted_generation")));
  h.frame.rotateIngress(interrupted,true);
  Map<String,Object>i=h.frame.offer("Wróćmy do tego",true);Map<String,Object>r=h.frame.choose(s(i,"token"),"Wróćmy do tego","retry",true);
  check("retry_draft".equals(r.get("status"))&&"Ułóż opowiadanie o porcie.".equals(r.get("draft")),"retry inert");
  i=h.frame.offer(READ,true);String t=s(i,"token");h.frame.choose(t,READ,"new",true);
  check("new_selected".equals(h.frame.restore(READ,true).get("status")),"new restore");
  NativeReadPilot070.Prepared p=h.frame.prepareRead(t,READ,CRIT,true);held(()->h.frame.prepareRead(t,READ,CRIT,true));
  check(Runner070.steps(p.plan).size()==6&&h.reads[0]==9,"zero preview read");
  h.denyRead=false;h.signed();h.denyRead=true;
  Map<String,Object>next=h.frame.offer(READ,true);h.frame.choose(s(next,"token"),READ,"new",true);
  check(!h.db.prefs.contains(NativeReadPilot070.ACTIVE)&&!h.db.prefs.contains(NativeReadPilot070.CHECKPOINT),"new atomic retirement");
  H reopened=new H(root,store);reopened.denyRead=true;
  check("new_selected".equals(reopened.frame.restore(READ,true).get("status")),"new selected restart");
  h.denyRead=false;h.signed();h.denyRead=true;
  Map<String,Object>can=h.frame.offer("Przerwij",true);h.db.failNext=true;
  held(()->h.frame.choose(s(can,"token"),"Przerwij","cancel",true));
  check(h.db.prefs.contains(NativeReadPilot070.ACTIVE)&&h.db.prefs.contains(NativeReadPilot070.CHECKPOINT),"failed commit did not retire");
  h.frame.choose(s(can,"token"),"Przerwij","cancel",true);
  check(!h.db.prefs.contains(NativeReadPilot070.ACTIVE)&&!h.db.prefs.contains(NativeReadPilot070.CHECKPOINT),"atomic retirement");
  // Retain a real previous signed local journal while latest context is
  // unrelated/unknown. An unbound frame cancel must not erase that owner.
  h.denyRead=false;h.signed();h.denyRead=true;
  String active=h.db.prefs.getString(NativeReadPilot070.ACTIVE,null),checkpoint=h.db.prefs.getString(NativeReadPilot070.CHECKPOINT,null);
  JSONArray foreign=new JSONArray().put(new JSONObject().put("role","assistant").put("content","Niepotwierdzony").put("anchor",new JSONObject().put("kind","public_capture070_HOLD")));
  check(h.db.prefs.edit().putString("chat_history",foreign.toString()).commit(),"foreign presentation");
  Map<String,Object>heldFrame=h.frame.offer(DRAFT,true);
  check("unbound".equals(heldFrame.get("binding")),"unbound foreign");
  h.frame.choose(s(heldFrame,"token"),DRAFT,"cancel",true);
  check(active.equals(h.db.prefs.getString(NativeReadPilot070.ACTIVE,null))&&checkpoint.equals(h.db.prefs.getString(NativeReadPilot070.CHECKPOINT,null)),"unrelated journal preserved");
  System.out.println("PASS FRAME070 native core unbound cancel never clears unrelated journal");
  for(String kind:new String[]{"public_capture070_HOLD","flow_program070","project_read"}){
   h.frame.rotateIngress(new JSONArray().put(new JSONObject().put("role","assistant").put("content","Niepotwierdzony").put("anchor",new JSONObject().put("kind",kind))),true);
   check("unbound".equals(h.frame.offer(DRAFT,true).get("binding")),"unknown kind");
  }
  check(h.reads[0]==36,"no additional data reads");
  System.out.println("PASS actual source-drift historical receipt, duplicate-key/tamper/wrong key/expiry/ABA, new/retry/unknown, zero advisory source reads, atomic new/cancel and failed commit");
 }
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[1]),store=Paths.get(args[2]);
  switch(args[0]){case "setup":setup(root,store);break;case "consume":consume(root,store);break;case "replay":replay(root,store);break;case "exercise":exercise(root,store);break;default:throw new IOException("mode");}
 }
}
