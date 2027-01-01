package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
import static pl.localagent.ai.Portable070.*;
/** Actual Runner070, native source parsers, durable HMAC/CAS receipt; lifecycle signal synthetic. */
public final class TestReadForeground071 {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final String READ="Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.";
 static final String CRIT="Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?";
 static final class Fixture{
  final AtomicBoolean hidden=new AtomicBoolean(),cancelled=new AtomicBoolean();final ReadForeground071 gate=new ReadForeground071();
  final AtomicInteger reads=new AtomicInteger();final AtomicLong bytes=new AtomicLong();
  final CountDownLatch first=new CountDownLatch(1),release=new CountDownLatch(1);
  final Map<String,Integer> paths=new HashMap<>();
  final NativeReadPilot070 host;final Runner070.Store store;final Auth auth;final Path root,storage;
  Fixture(Path root,Path storage)throws Exception{
   this.root=root;this.storage=storage;Files.createDirectories(storage);store=new Runner070.Store(storage);
   byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);auth=new Auth(key,NativeReadPilot070.RUN_DOMAIN);
   host=new NativeReadPilot070(digestBytes(utf8(root.toString())),new NativeReadPilot070.Source(){
    public boolean available(String p){return p.matches("[A-Za-z0-9_.-]+")&&Files.isRegularFile(root.resolve(p));}
    public byte[] read(String p)throws Exception{
     if(!available(p))throw new IOException("scope");
     byte[] b=Files.readAllBytes(root.resolve(p));paths.put(p,paths.getOrDefault(p,0)+1);bytes.addAndGet(b.length);
     if(reads.incrementAndGet()==1){first.countDown();need(release.await(5,TimeUnit.SECONDS),"synthetic provider release timeout");}
     return b;
    }
   });
  }
  NativeReadPilot070.Prepared plan()throws Exception{return host.prepare(READ,CRIT);}
  Map<String,Object> run(boolean resume,boolean gated,long ticket,Runner070.Progress event)throws Exception{
   NativeReadPilot070.Prepared p=plan();
   return Runner070.run(p.plan,p.plan,p.reg,store,auth,resume,()->cancelled.get()||(gated?!gate.current(ticket,hidden.get()):hidden.get()),event,()->System.nanoTime()/1000000);
  }
  Map<String,Object> interrupted(boolean gated)throws Exception{
   final long ticket=gate.capture();
   ExecutorService worker=Executors.newSingleThreadExecutor();
   try{
    Future<Map<String,Object>> h=worker.submit(()->run(false,gated,ticket,e->{}));
    need(first.await(5,TimeUnit.SECONDS),"actual first source read not reached");
    hidden.set(true);gate.revoke();need(!gate.current(ticket,true),"background ticket still valid");
    // Simulated quick return BEFORE blocked actual read returns; appHidden no longer enough.
    hidden.set(false);need(!gate.current(ticket,false),"old ticket resurrected");
    release.countDown();
    Map<String,Object> done=h.get(10,TimeUnit.SECONDS);
    need(!gate.current(ticket,false),"stale queued callback/publish still valid");
    return done;
   }finally{release.countDown();worker.shutdownNow();need(worker.awaitTermination(5,TimeUnit.SECONDS),"worker not reaped");}
  }
 }
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),storage=Paths.get(args[1]);Map<String,String> before=new HashMap<>();
  for(String p:Arrays.asList("Mono.wav","Logo.png","Tabela.csv"))before.put(p,digestBytes(Files.readAllBytes(root.resolve(p))));
  Fixture old=new Fixture(root,storage.resolve("old"));need(old.plan()!=null&&old.reads.get()==0,"preview old");
  long t=System.nanoTime();Map<String,Object> baseline=old.interrupted(false);long legacyMs=(System.nanoTime()-t)/1000000;
  need("done".equals(baseline.get("phase"))&&old.reads.get()==9,"legacy transient background did not reproduce");
  Fixture f=new Fixture(root,storage.resolve("gated"));need(f.plan()!=null&&f.reads.get()==0,"preview new");
  t=System.nanoTime();Map<String,Object> first=f.interrupted(true);long pauseMs=(System.nanoTime()-t)/1000000;
  need("paused".equals(first.get("phase"))&&n(NativeReadPilot070.view(first,false),"verified_count")==1&&f.reads.get()==3,"paused after first complete verified receipt");
  Map<String,Object> prefix=obj(arr(first.get("steps")).get(0));String firstSha=s(prefix,"sha");
  String prefixFile=f.paths.keySet().iterator().next();long firstBytes=f.bytes.get();
  need(n(obj(arr(first.get("steps")).get(1)),"attempts")==0,"next attempt consumed");
  String paused=f.store.load();need(same(Runner070.read(paused,f.plan().plan,f.plan().reg,f.auth),first),"signed readback");
  Thread.sleep(100);need(paused.equals(f.store.load())&&f.reads.get()==3,"automatic replay");
  long explicit=f.gate.capture();need(f.gate.current(explicit,false),"fresh explicit ticket held");
  List<String> started=new ArrayList<>();t=System.nanoTime();
  Map<String,Object> done=f.run(true,true,explicit,e->{if("started".equals(e.get("event")))started.add(s(e,"id"));});long resumedMs=(System.nanoTime()-t)/1000000;
  need(same(baseline,done)&&f.reads.get()==9&&f.paths.get(prefixFile)==3&&s(obj(arr(done.get("steps")).get(0)),"sha").equals(firstSha),"verified prefix replay or final differs");
  need(started.equals(Arrays.asList("s2","s3","s4","s5","s6")),"exact resume steps");
  need(same(Runner070.read(f.store.load(),f.plan().plan,f.plan().reg,f.auth),done),"signed final readback");
  // Second resume completes no new calls; an epoch on hidden invalidates only the old ticket.
  need(same(f.run(true,true,explicit,e->{}),done)&&f.reads.get()==9,"completed replay read");
  f.gate.revoke();need(!f.gate.current(explicit,false)&&!f.gate.current(f.gate.capture(),true),"revoked or hidden delivery");
  // Explicit cancellation is independent of foreground generation and remains sticky for its owner.
  Fixture c=new Fixture(root,storage.resolve("explicit-stop"));long owner=c.gate.capture();
  ExecutorService cancellation=Executors.newSingleThreadExecutor();
  Map<String,Object> stopped;
  try{
   Future<Map<String,Object>> h=cancellation.submit(()->c.run(false,true,owner,e->{}));
   need(c.first.await(5,TimeUnit.SECONDS),"cancel first read not reached");
   c.cancelled.set(true);need(c.gate.current(owner,false),"explicit cancel must not revoke unrelated generation");
   c.release.countDown();stopped=h.get(10,TimeUnit.SECONDS);
   need("paused".equals(stopped.get("phase"))&&c.reads.get()==3&&n(obj(arr(stopped.get("steps")).get(1)),"attempts")==0,"explicit stop receipt");
   need(same(Runner070.read(c.store.load(),c.plan().plan,c.plan().reg,c.auth),stopped),"explicit cancel signed receipt");
  }finally{c.release.countDown();cancellation.shutdownNow();need(cancellation.awaitTermination(5,TimeUnit.SECONDS),"cancel worker not reaped");}
  String priorStop=c.store.load();Thread.sleep(100);
  need(priorStop.equals(c.store.load())&&c.reads.get()==3,"explicit stop automatic replay");
  // A stale captured generation cannot resume a paused plan after quick return; no new adapter read.
  c.gate.revoke();long newOwner=c.gate.capture();c.cancelled.set(false);
  need(!c.gate.current(owner,false)&&c.gate.current(newOwner,false),"replacement generation");
  need(same(c.run(true,true,owner,e->{}),stopped)&&c.reads.get()==3,"stale worker additional adapter read");
  List<String> resumed=new ArrayList<>();
  need(same(c.run(true,true,newOwner,e->{if("started".equals(e.get("event")))resumed.add(s(e,"id"));}),baseline)&&c.reads.get()==9,"fresh resume after explicit cancel");
  need(resumed.equals(Arrays.asList("s2","s3","s4","s5","s6")),"fresh explicit resume prefix replay");
  CountDownLatch staleChecked=new CountDownLatch(1);
  ExecutorService concurrent=Executors.newSingleThreadExecutor();
  try{
   Future<Boolean> h=concurrent.submit(()->{boolean invalid=!c.gate.current(owner,false);staleChecked.countDown();return invalid;});
   need(staleChecked.await(5,TimeUnit.SECONDS)&&h.get(5,TimeUnit.SECONDS)&&c.gate.current(newOwner,false),"concurrent stale callback token");
  }finally{concurrent.shutdownNow();need(concurrent.awaitTermination(5,TimeUnit.SECONDS),"stale callback worker not reaped");}
  System.out.println("PASS explicit cancellation and concurrent old/new generation: signed partial preserved, stale worker reads zero, fresh explicit resume exact, stale callback rejected (JVM synthetic lifecycle)");
  for(String p:before.keySet())need(before.get(p).equals(digestBytes(Files.readAllBytes(root.resolve(p)))),"source changed");
  System.out.println("PASS baseline fast hide/show: "+old.reads+" actual reads "+old.bytes+" bytes, "+legacyMs+"ms (synthetic lifecycle)");
  System.out.println("PASS gated pause: 3 actual reads "+firstBytes+" bytes, "+pauseMs+"ms; defers "+(old.bytes.get()-firstBytes)+" bytes /6 reads until explicit resume");
  System.out.println("PASS fresh explicit resume exact final, no prefix replay, "+resumedMs+"ms; old callback token rejected, no automatic read, original SHA unchanged");
 }
}
