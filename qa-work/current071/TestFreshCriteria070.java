package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;import java.lang.reflect.Proxy;import org.json.*;import android.content.SharedPreferences;
import static pl.localagent.ai.Portable070.*;
/** Synthetic JVM actual source/runner proof; Android preference bridge is a test double only. */
public class TestFreshCriteria070 {
 static void ok(boolean b,String label){if(!b)throw new AssertionError(label);}
 static class Src implements NativeReadPilot070.Source{
  final Path root;final List<String> reads=new ArrayList<>();Src(Path r){root=r;}
  public boolean available(String p)throws Exception{Path f=root.resolve(p).normalize();return f.startsWith(root)&&Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&f.toRealPath().equals(f);}
  public byte[] read(String p)throws Exception{if(!available(p))throw new IOException("scope");reads.add(p);return Files.readAllBytes(root.resolve(p));}
 }
 interface Work{void run()throws Exception;}
 static void held(Work f)throws Exception{try{f.run();throw new AssertionError("unexpected acceptance");}catch(IOException expected){}}
 static List<Object> criteria(Map<String,Object> row){List<Object> out=new ArrayList<>();for(Object o:arr(row.get("steps"))){Map<String,Object>r=obj(o);if(!"verified".equals(r.get("status")))throw new AssertionError("unverified");Map<String,Object>e=obj(obj(r.get("result")).get("evidence"));if(e.containsKey("criterion_met"))out.add(e.get("criterion_met"));}return out;}
 static SharedPreferences prefs(Map<String,Object> data){final SharedPreferences.Editor[] self={null};Map<String,Object> edits=new HashMap<>();Set<String> removals=new HashSet<>();self[0]=(SharedPreferences.Editor)Proxy.newProxyInstance(TestFreshCriteria070.class.getClassLoader(),new Class[]{SharedPreferences.Editor.class},(p,m,a)->{
  switch(m.getName()){case "putString":case "putBoolean":edits.put((String)a[0],a[1]);removals.remove(a[0]);return self[0];case "remove":removals.add((String)a[0]);edits.remove(a[0]);return self[0];case "commit":for(String k:removals)data.remove(k);data.putAll(edits);edits.clear();removals.clear();return true;default:throw new UnsupportedOperationException(m.getName());}
 });return (SharedPreferences)Proxy.newProxyInstance(TestFreshCriteria070.class.getClassLoader(),new Class[]{SharedPreferences.class},(p,m,a)->{
  switch(m.getName()){case "contains":return data.containsKey(a[0]);case "getString":case "getBoolean":return data.getOrDefault(a[0],a[1]);case "edit":return self[0];default:throw new UnsupportedOperationException(m.getName());}
 });}
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]).toRealPath(),storeRoot=Paths.get(args[1]);Files.createDirectories(storeRoot);
  List<Object> rows=arr(parse(Files.readString(Paths.get(args[2]))));Src src=new Src(root);NativeReadPilot070 host=new NativeReadPilot070(digestBytes(utf8(root.toString())),src);
  byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Auth auth=new Auth(key,NativeReadPilot070.RUN_DOMAIN);
  int positives=0,negatives=0,totalReads=0;
  for(Object raw:rows){Map<String,Object>x=obj(raw);String id=s(x,"id"),body=s(x,"text");src.reads.clear();Object expected=x.get("expected");
   if(expected==null){held(()->host.prepareCurrent(body,true));ok(src.reads.isEmpty(),id);negatives++;System.out.println("CASE "+canonical(map("id",id,"held",true,"snapshots",0L)));continue;}
   Map<String,Object>w=obj(expected);NativeReadPilot070.Prepared p=host.prepareCurrent(body,true);ok(p.fresh&&src.reads.isEmpty(),id+" preview");
   Path dir=Files.createDirectory(storeRoot.resolve(id));Runner070.Store store=new Runner070.Store(dir);Map<String,Object>r=Runner070.run(p.plan,p.plan,p.reg,store,auth,false,()->false,e->{},()->System.nanoTime()/1000000);
   ok(same(Runner070.read(store.load(),p.plan,p.reg,auth),r)&&criteria(r).equals(w.get("criteria")),id+" result");
   ok(src.reads.size()==3*n(w,"reads")&&new ArrayList<>(new LinkedHashSet<>(src.reads)).equals(w.get("sources")),id+" snapshots "+src.reads);
   positives++;totalReads+=src.reads.size();System.out.println("CASE "+canonical(map("id",id,"plan",p.plan,"result",r,"snapshots",(long)src.reads.size())));
  }
  ok(positives==7&&negatives==5&&totalReads==36,"locked counts");
  String body=s(obj(rows.get(0)),"text");src.reads.clear();held(()->host.prepareCurrent(body,false));held(()->host.prepareCurrent("Czy te wyniki spełniają warunki: "+body,true));ok(src.reads.isEmpty(),"implicit or historical");
  NativeReadPilot070.Prepared p=host.prepareCurrent(body,true);Path alias=root.resolve("Alias.wav");Files.createSymbolicLink(alias,root.resolve("Glos.wav"));held(()->host.prepareCurrent("Alias.wav ma dokładnie 1 kanał",true));Files.delete(alias);ok(src.reads.isEmpty(),"alias");
  // Signed app-state scope, actual controller and on-disk checkpoint separately. Preference proxy is only a JVM adapter fixture.
  Map<String,Object>data=new HashMap<>();data.put(NativeReadPilot070.ENABLED,true);SharedPreferences sp=prefs(data);Auth live=new Auth(key,NativeReadPilot070.LIVE_DOMAIN);AndroidReadState070 state=new AndroidReadState070(sp,live,auth);
  JSONArray history=state.begin(new JSONArray(),p);Map<String,Object>scope=state.load();ok("fresh_criteria".equals(scope.get("mode"))&&body.equals(history.getJSONObject(0).getString("content")),"one exact body");
  held(()->state.current(history,new NativeReadPilot070(digest("foreign"),src),scope));held(()->state.current(ChatProtocol.append(history,"user","inne pytanie"),host,scope));
  byte[] original=Files.readAllBytes(root.resolve("Glos.wav"));Files.delete(root.resolve("Glos.wav"));held(()->state.current(history,host,scope));Files.write(root.resolve("Glos.wav"),original);ok(src.reads.isEmpty(),"scope no reads");
  Runner070.Storage slot=state.store(scope);Map<String,Object>paused=Runner070.run(p.plan,p.plan,p.reg,slot,auth,false,()->true,e->{},()->System.nanoTime()/1000000);ok("paused".equals(paused.get("phase"))&&src.reads.isEmpty(),"cancel before read");
  AndroidReadState070 restarted=new AndroidReadState070(prefs(new HashMap<>(data)),live,auth);NativeReadPilot070.Prepared q=restarted.current(history,host,restarted.load());ok(same(p.plan,q.plan),"restart plan");
  Map<String,Object>done=Runner070.run(q.plan,q.plan,q.reg,restarted.store(scope),auth,true,()->false,e->{},()->System.nanoTime()/1000000);ok(criteria(done).equals(Arrays.asList(true,false)),"restart actual result");JSONArray published=restarted.publish(history,host,scope,done);ok(published.length()==2&&"verified".equals(published.getJSONObject(1).getJSONObject("anchor").getString("status")),"publish proof");
  // Fresh acceptance after mutation uses new bytes, not historical values.
  byte[] changed=Files.readAllBytes(root.resolve("Changed.wav"));Files.write(root.resolve("Glos.wav"),changed);src.reads.clear();q=host.prepareCurrent(body,true);Path d=Files.createDirectory(storeRoot.resolve("fresh-change"));Map<String,Object>v=Runner070.run(q.plan,q.plan,q.reg,new Runner070.Store(d),auth,false,()->false,e->{},()->System.nanoTime()/1000000);ok(criteria(v).equals(Arrays.asList(true,true))&&src.reads.size()==3,"fresh mutation");Files.write(root.resolve("Glos.wav"),original);
  // Actual filesystem-backed signed pause/resume with one observed source retained.
  Map<String,Object>four=obj(rows.get(3));q=host.prepareCurrent(s(four,"text"),true);Path mid=Files.createDirectory(storeRoot.resolve("mid-pause"));Runner070.Store disk=new Runner070.Store(mid);boolean[] stop={false};src.reads.clear();
  Map<String,Object>partial=Runner070.run(q.plan,q.plan,q.reg,disk,auth,false,()->stop[0],e->{if("s1".equals(e.get("id"))&&"verified".equals(e.get("event")))stop[0]=true;},()->System.nanoTime()/1000000);ok("paused".equals(partial.get("phase"))&&src.reads.size()==3,"disk pause");
  NativeReadPilot070.Prepared resumed=host.prepareCurrent(s(four,"text"),true);List<String>started=new ArrayList<>();
  Map<String,Object>finalRow=Runner070.run(resumed.plan,resumed.plan,resumed.reg,new Runner070.Store(mid),auth,true,()->false,e->{if("started".equals(e.get("event")))started.add(s(e,"id"));},()->System.nanoTime()/1000000);ok(criteria(finalRow).equals(Arrays.asList(true,false,true))&&started.equals(Arrays.asList("s2","s3","s4","s5","s6"))&&src.reads.size()==9,"disk resume only unfinished");
  Auth foreignAuth=new Auth(new byte[32],NativeReadPilot070.RUN_DOMAIN);held(()->Runner070.read(disk.load(),resumed.plan,resumed.reg,foreignAuth));
  // Old two-field cases stay supported exactly where previously supported.
  for(Object raw:rows){Map<String,Object>x=obj(raw);src.reads.clear();NativeReadPilot070.Prepared legacy;try{legacy=host.prepare(s(x,"baseline_read"),"Czy te wyniki spełniają warunki: "+s(x,"text"));}catch(IOException expected){System.out.println("LEGACY "+canonical(map("id",s(x,"id"),"held",true)));continue;}
   ok(!legacy.fresh&&src.reads.isEmpty(),"legacy preview");Map<String,Object>ls=AndroidReadState070.scope(legacy);ok(!ls.containsKey("mode")&&AndroidReadState070.request(legacy).equals(legacy.read+"\n"+legacy.criteria)&&same(ls,AndroidReadState070.parseScope(live,live.seal(ls))),"legacy exact signed scope");
   Runner070.Store lstore=new Runner070.Store(Files.createDirectory(storeRoot.resolve("legacy-"+s(x,"id"))));Map<String,Object>lr=Runner070.run(legacy.plan,legacy.plan,legacy.reg,lstore,auth,false,()->false,e->{},()->System.nanoTime()/1000000);System.out.println("LEGACY "+canonical(map("id",s(x,"id"),"plan",legacy.plan,"result",lr)));
  }
  System.out.println("PASS locked7+5 actual JVM signed provider, 36 snapshots, explicit fresh mode, scope/delete/alias, cancel, signed State fixture restart/publish, filesystem pause/resume, foreign key hold, fresh mutation");
 }
}
