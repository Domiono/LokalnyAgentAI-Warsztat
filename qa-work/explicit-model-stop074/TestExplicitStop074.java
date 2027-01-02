package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.concurrent.*;
public final class TestExplicitStop074 {
 static final class Owner {
  volatile Process engine;volatile boolean engineReady=true;volatile String apiKey="synthetic";
  private void stopEngine(){engineReady=false;apiKey=null;java.lang.Process p=engine;if(p!=null){p.destroy();if(!p.isAlive()&&engine==p)engine=null;}}
  private void stopEngineAndWait()throws InterruptedException,IOException{
      java.lang.Process p=engine;engineReady=false;apiKey=null;
      if(p==null)return;
      p.destroy();
      if(!p.waitFor(5,java.util.concurrent.TimeUnit.SECONDS)){p.destroyForcibly();if(!p.waitFor(5,java.util.concurrent.TimeUnit.SECONDS))throw new IOException("Nie zwolniono poprzedniego silnika.");}
      if(engine==p)engine=null;
  }
 }
 static Process spawn()throws Exception{
  Process p=new ProcessBuilder(System.getProperty("java.home")+"/bin/java","-Xmx96m","-cp",System.getProperty("java.class.path"),SlowOwnedChild074.class.getName()).redirectErrorStream(true).start();
  BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream()));require("READY".equals(r.readLine()),"child ready");return p;
 }
 static long rss(Process p)throws Exception{
  for(String l:Files.readAllLines(Path.of("/proc/"+p.pid()+"/status")))if(l.startsWith("VmRSS:"))return Long.parseLong(l.trim().split("\\s+")[1])*1024L;
  throw new AssertionError("RSS missing");
 }
 static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Process old=spawn(),foreign=spawn();ExecutorService ex=Executors.newSingleThreadExecutor();
  try{
   Owner o=new Owner();o.engine=old;long bytes=rss(old);require(bytes>=64L*1024*1024,"real resident child");
   long before=System.nanoTime();o.stopEngine();long immediate=TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-before);
   require(o.engine==old&&old.isAlive()&&!o.engineReady&&o.apiKey==null,"old false confirmation reproduced");
   require(IdleRelease065.delay(false,false,false,true,60000,true,60000)<0,"unready owner not scheduled");
   // Controlled boundary of existing RAM law, not physical free-memory measurement.
   long need=ModelProfiles.estimatedRam(ModelProfiles.BIELIK_SMALL.size);
   long controlledFreeBefore=need-1;require(!ModelProfiles.fitsRam(controlledFreeBefore,ModelProfiles.BIELIK_SMALL.size),"old guard holds");
   Path dir=Files.createTempDirectory("explicit-stop074-");
   File chosen=dir.resolve("model.gguf").toFile(),other=dir.resolve("other.gguf").toFile();
   Files.write(chosen.toPath(),new byte[]{71,71,85,70,1});Files.write(other.toPath(),new byte[]{71,71,85,70,2});
   final java.util.concurrent.atomic.AtomicReference<File> selected=new java.util.concurrent.atomic.AtomicReference<>(chosen);
   final java.util.concurrent.atomic.AtomicBoolean busyOther=new java.util.concurrent.atomic.AtomicBoolean(false);
   ExplicitModelStop074.Current current=new ExplicitModelStop074.Current(){
    public Process owner(){return o.engine;}public File selected(){return selected.get();}public boolean unavailable(){return busyOther.get();}
   };
   final java.util.concurrent.atomic.AtomicInteger calls=new java.util.concurrent.atomic.AtomicInteger();
   ExplicitModelStop074.Stop stop=()->{calls.incrementAndGet();o.stopEngineAndWait();};
   // Negative stale/wrong owner/selection/active checks must never signal a child.
   try{ExplicitModelStop074.confirm(foreign,chosen,current,stop);throw new AssertionError("foreign owner accepted");}catch(IOException expected){}
   selected.set(other);try{ExplicitModelStop074.confirm(old,chosen,current,stop);throw new AssertionError("wrong selection accepted");}catch(IOException expected){}selected.set(chosen);
   busyOther.set(true);try{ExplicitModelStop074.confirm(old,chosen,current,stop);throw new AssertionError("active task accepted");}catch(IOException expected){}busyOther.set(false);
   require(calls.get()==0&&foreign.isAlive()&&old.isAlive(),"preflight zero signals");
   // Real still-live old process demonstrates no false stopped claim on unconfirmed stop.
   try{ExplicitModelStop074.confirm(old,chosen,current,()->{});throw new AssertionError("unconfirmed stop accepted");}catch(IOException expected){}
   require(old.isAlive()&&o.engine==old,"unconfirmed owner retained");
   long start=System.nanoTime();Future<?> f=ex.submit(()->{try{ExplicitModelStop074.confirm(old,chosen,current,stop);}catch(Exception e){throw new RuntimeException(e);}});f.get(12,TimeUnit.SECONDS);
   long elapsed=TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-start);
   require(!old.isAlive()&&o.engine==null&&foreign.isAlive(),"reap exact owner only");
   require(!Files.exists(Path.of("/proc/"+old.pid())),"owned process gone");
   long controlledFreeAfter=controlledFreeBefore+bytes;require(ModelProfiles.fitsRam(controlledFreeAfter,ModelProfiles.BIELIK_SMALL.size),"reapply unchanged RAM gate");
   System.out.println("BASELINE immediate_ms="+immediate+" actual_alive=true actual_rss_bytes="+bytes+" idle_unready=-1 controlled_ram=HOLD");
   System.out.println("PASS existing wait cleanup_ms="+elapsed+" exact_child_reaped=true foreign_alive=true controlled_fresh_ram=PASS; no physical free-memory or inference claim");
   require(calls.get()==1&&ExplicitModelStop074.retryFresh(false,false,9,9,chosen,chosen),"fresh explicit activation");
   require(!ExplicitModelStop074.retryFresh(false,true,9,9,chosen,chosen)&&!ExplicitModelStop074.retryFresh(true,false,9,9,chosen,chosen)&&!ExplicitModelStop074.retryFresh(false,false,9,10,chosen,chosen)&&!ExplicitModelStop074.retryFresh(false,false,9,9,chosen,other),"stale explicit activation held");
   // Actual ready owner explicit stop via new boundary, then no automatic spawn.
   Process ready=spawn();o.engine=ready;o.engineReady=true;o.apiKey="synthetic";
   try{
    long readyRss=rss(ready);require(readyRss>=64L*1024*1024,"ready resident");
    Future<?> g=ex.submit(()->{try{ExplicitModelStop074.confirm(ready,chosen,current,stop);}catch(Exception e){throw new RuntimeException(e);}});g.get(12,TimeUnit.SECONDS);
    require(!ready.isAlive()&&o.engine==null&&!o.engineReady&&foreign.isAlive()&&calls.get()==2,"explicit ready stop reaped no auto spawn");
    require(java.util.Arrays.equals(Files.readAllBytes(chosen.toPath()),new byte[]{71,71,85,70,1})&&java.util.Arrays.equals(Files.readAllBytes(other.toPath()),new byte[]{71,71,85,70,2})&&selected.get().equals(chosen),"model bytes and selection unchanged");
    System.out.println("PASS actual ready owner stopped/reaped, resident_bytes="+readyRss+" wrong/active/stale/uncertain held, no automatic spawn, selected bytes unchanged");
   }finally{if(ready.isAlive())ready.destroyForcibly();ready.waitFor(5,TimeUnit.SECONDS);Files.delete(chosen.toPath());Files.delete(other.toPath());Files.delete(dir);}

  }finally{ex.shutdownNow();if(old.isAlive())old.destroyForcibly();if(foreign.isAlive())foreign.destroyForcibly();old.waitFor(5,TimeUnit.SECONDS);foreign.waitFor(5,TimeUnit.SECONDS);}
 }
}
