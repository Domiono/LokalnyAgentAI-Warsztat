package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.nio.file.attribute.*;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
import org.json.*;import android.content.SharedPreferences;
import static pl.localagent.ai.Portable070.*;
/** Actual typed signed host and new two-phase publication; synthetic provider and preference proxy only. */
public class TestReadPublication072{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Work{void run()throws Exception;}
 static void held(Work f)throws Exception{try{f.run();throw new AssertionError("unexpected publication");}catch(IOException expected){}}
 static final class Src implements NativeReadPilot070.Source{
  final Path root;final AtomicInteger availability=new AtomicInteger(),identity=new AtomicInteger(),reads=new AtomicInteger();final CountDownLatch first=new CountDownLatch(1);final AtomicBoolean delayed=new AtomicBoolean(),barrier=new AtomicBoolean();
  Src(Path r){root=r;}
  public boolean available(String p)throws Exception{
   if(delayed.get()){availability.incrementAndGet();first.countDown();Thread.sleep(100);}
   return Files.isRegularFile(root.resolve(p),LinkOption.NOFOLLOW_LINKS);
  }
  public String publicationIdentity(String p)throws Exception{
   if(delayed.get()){identity.incrementAndGet();Thread.sleep(100);}
   Path f=root.resolve(p);if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS))return null;
   BasicFileAttributes a=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(a.fileKey()==null)return null;return f.toRealPath()+":"+a.fileKey();
  }
  public byte[] read(String p)throws Exception{reads.incrementAndGet();return Files.readAllBytes(root.resolve(p));}
 }
 static class Fixture{
  final Src source;final NativeReadPilot070 host;final Map<String,Object> data=new HashMap<>();
  final Auth scopeAuth=new Auth(new byte[32],NativeReadPilot070.LIVE_DOMAIN),runAuth=new Auth(new byte[32],NativeReadPilot070.RUN_DOMAIN);
  final SharedPreferences prefs;final AndroidReadState070 state;final JSONArray history;final Map<String,Object> scope,done;
  Fixture(Path root)throws Exception{
   source=new Src(root);host=new NativeReadPilot070(digest("synthetic-project"),source);data.put(NativeReadPilot070.ENABLED,true);
   prefs=TestFreshCriteria070.prefs(data);state=new AndroidReadState070(prefs,scopeAuth,runAuth);
   String read="Podaj czestotliwosc probkowania Mono.wav, a w Logo.png rozdzielczosc i liczbe rekordow Tabela.csv.";
   String crit="Czy te wyniki spelniaja warunki: Mono.wav ma dokladnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokladnie 2 rekordy?";
   NativeReadPilot070.Prepared plan=host.prepare(read,crit);history=state.begin(new JSONArray(),plan);scope=state.load();
   done=Runner070.run(plan.plan,plan.plan,plan.reg,state.store(scope),runAuth,false,()->false,e->{},()->System.nanoTime()/1000000);
   need("done".equals(done.get("phase"))&&source.reads.get()==9,"actual verified result");
  }
  AndroidReadState070.Publication prepare()throws Exception{return state.preparePublication(history,host,scope,done);}
  void unchanged(){need(history.toString().equals(data.get("chat_history"))&&source.reads.get()==9,"unpublished exact state");}
 }
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),scratch=Paths.get(args[1]);Files.createDirectory(scratch);
  for(String name:Arrays.asList("Mono.wav","Logo.png","Tabela.csv"))Files.copy(root.resolve(name),scratch.resolve(name));
  ExecutorService worker=Executors.newSingleThreadExecutor();
  try{
   Fixture f=new Fixture(scratch);f.source.delayed.set(true);
   long t=System.nanoTime();AndroidReadState070.Publication proof=worker.submit(f::prepare).get(10,TimeUnit.SECONDS);long workerMs=(System.nanoTime()-t)/1000000;
   int before=f.source.availability.get(),ident=f.source.identity.get();need(before==18&&ident==3,"all old calls + exact identity worker");
   t=System.nanoTime();JSONArray published=f.state.commitPublication(f.history,proof);long uiMs=(System.nanoTime()-t)/1000000;
   need(f.source.availability.get()==before&&f.source.identity.get()-ident==3&&f.source.reads.get()==9,"UI 3 fresh identity, zero old avail, no reread");
   need(published.length()==2&&published.getJSONObject(1).getJSONObject("anchor").getString("receipt_sha").equals(digest(f.done)),"exact signed result");
   held(()->f.state.commitPublication(f.history,proof));
   need(uiMs>=300&&uiMs<workerMs,"controlled delay gain");
   System.out.println("PASS worker full validation "+before+" availability + "+ident+" identities "+workerMs+"ms; UI 3 fresh identities "+uiMs+"ms, exact receipt/no reread, duplicate held; synthetic100ms/call JVM only");
   Fixture deletion=new Fixture(scratch);AndroidReadState070.Publication deleted=worker.submit(deletion::prepare).get(5,TimeUnit.SECONDS);
   Path logo=scratch.resolve("Logo.png"),backup=scratch.resolve("old.png");Files.move(logo,backup);
   held(()->deletion.state.commitPublication(deletion.history,deleted));deletion.unchanged();Files.copy(backup,logo);
   held(()->deletion.state.commitPublication(deletion.history,deleted));deletion.unchanged();Files.delete(logo);Files.move(backup,logo);
   Fixture stale=new Fixture(scratch);AndroidReadState070.Publication staleProof=worker.submit(stale::prepare).get(5,TimeUnit.SECONDS);
   JSONArray altered=ChatProtocol.append(stale.history,"user","Nowa wiadomość");
   held(()->stale.state.commitPublication(altered,staleProof));stale.unchanged();
   stale.prefs.edit().putString("chat_history",altered.toString()).commit();
   held(()->stale.state.commitPublication(stale.history,staleProof));
   need(altered.toString().equals(stale.data.get("chat_history")),"no overwrite altered persisted history");
   Fixture scope=new Fixture(scratch);AndroidReadState070.Publication scopeProof=worker.submit(scope::prepare).get(5,TimeUnit.SECONDS);
   Map<String,Object> foreign=copy(scope.scope);foreign.put("session","b".repeat(32));scope.prefs.edit().putString(NativeReadPilot070.ACTIVE,scope.scopeAuth.seal(foreign)).commit();
   held(()->scope.state.commitPublication(scope.history,scopeProof));scope.unchanged();
   Fixture receipt=new Fixture(scratch);AndroidReadState070.Publication rproof=worker.submit(receipt::prepare).get(5,TimeUnit.SECONDS);
   receipt.prefs.edit().putString(NativeReadPilot070.CHECKPOINT,"tampered").commit();
   held(()->receipt.state.commitPublication(receipt.history,rproof));receipt.unchanged();
   Fixture cancelled=new Fixture(scratch);AndroidReadState070.Publication cproof=worker.submit(cancelled::prepare).get(5,TimeUnit.SECONDS);
   need(AndroidReadState070.revoke(cancelled.prefs),"same owner queued revoke");
   held(()->cancelled.state.commitPublication(cancelled.history,cproof));cancelled.unchanged();
   Fixture race=new Fixture(scratch);race.source.delayed.set(true);Future<AndroidReadState070.Publication> job=worker.submit(race::prepare);
   need(race.source.first.await(5,TimeUnit.SECONDS),"actual worker provider query");
   t=System.nanoTime();need(AndroidReadState070.revoke(race.prefs),"concurrent queue revoke");long revokeMs=(System.nanoTime()-t)/1000000;
   need(revokeMs<200,"prefs monitor held during provider query");
   // Worker may finish proof from historical snapshot, but revoked state can never commit.
   try{AndroidReadState070.Publication raced=job.get(10,TimeUnit.SECONDS);held(()->race.state.commitPublication(race.history,raced));}
   catch(ExecutionException e){need(e.getCause() instanceof IOException,"unexpected worker failure");}
   race.unchanged();
   System.out.println("PASS deletion/rebound exact identity, changed in-memory/persisted history, signed different scope, tampered receipt, queue revoke between proof and commit held; concurrent revoke during provider proof "+revokeMs+"ms; no new publication/reads");
  }finally{worker.shutdownNow();need(worker.awaitTermination(5,TimeUnit.SECONDS),"worker not reaped");}
 }
}
