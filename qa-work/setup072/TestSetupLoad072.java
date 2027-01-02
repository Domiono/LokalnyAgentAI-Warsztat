package pl.localagent.ai;
import java.io.*;import java.util.concurrent.*;
/** Actual normal direct Linux child, no model weights, no inference, no physical measurements. */
public class TestSetupLoad072 {
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Process child()throws IOException{return new ProcessBuilder("/bin/sleep","30").start();}
 static void reap(Process p)throws Exception{p.destroy();if(!p.waitFor(5,TimeUnit.SECONDS))throw new IOException("normal child cleanup failed");}
 static void cancelled(StartupCancel066 t)throws Exception{try{t.check();throw new AssertionError("not cancelled");}catch(IOException expected){}}
 static long run(boolean pressure)throws Exception{
  Process p=child(),other=child();StartupCancel066 t=new StartupCancel066();t.bind(p);
  ExecutorService worker=Executors.newSingleThreadExecutor();CountDownLatch signal=new CountDownLatch(1);
  try{
   Future<Long> result=worker.submit(()->{try{
    signal.countDown();StartupDeadline067 deadline=new StartupDeadline067(10000L,()->System.nanoTime()/1000000);
    try{deadline.waitFor(9000,t::check);throw new AssertionError("not interrupted");}
    catch(IOException expected){need(t.finish(),"cancel finish");reap(p);return System.nanoTime()/1000000;}
   }catch(Exception e){throw new RuntimeException(e);}});
   need(signal.await(2,TimeUnit.SECONDS),"worker not started");
   need(!SetupLoad072.hiddenPressure(t,other,true,true),"foreign owner accepted");
   need(!SetupLoad072.hiddenPressure(t,p,true,false)&&!SetupLoad072.hiddenPressure(t,p,false,true),"ordinary hidden/foreground critical cancelled");
   need(p.isAlive()&&other.isAlive(),"unexpected kill");
   long before=System.nanoTime()/1000000;
   boolean accepted=pressure?SetupLoad072.hiddenPressure(t,p,true,true):t.requestCooperative(p);
   need(accepted,"request failed");
   // Cooperative signal alone does not call destroy. Worker may already have reaped normal child by scheduling.
   long ms=result.get(5,TimeUnit.SECONDS)-before;
   need(!p.isAlive()&&other.isAlive()&&ms<5000,"exact child/reap");
   need(!t.requestCooperative(other)&&!SetupLoad072.hiddenPressure(t,other,true,true),"stale ticket accepted");
   return ms;
  }finally{if(p.isAlive())reap(p);if(other.isAlive())reap(other);worker.shutdownNow();need(worker.awaitTermination(5,TimeUnit.SECONDS),"worker unjoined");}
 }
 public static void main(String[] args)throws Exception{
  need(IdleRelease065.delay(false,true,false,true,60000,true,0)==-1,"old not-ready idle gap");
  StartupCancel066 pre=new StartupCancel066();need(pre.requestCooperative(null),"before process denied");cancelled(pre);
  // A bind race must not kill from the calling thread; exact owner is only cleaned by worker.
  Process late=child();try{try{pre.bind(late);throw new AssertionError("late bind accepted");}catch(IOException expected){}need(late.isAlive(),"cooperative bind killed child");need(pre.finish(),"late cancel");}finally{reap(late);}
  long explicit=run(false),hidden=run(true);
  need(!SetupLoad072.hiddenPressure(null,null,true,true),"active nonsetup impacted");
  need(SetupLoad072.mayReplay(true,false,false,4,4)&&!SetupLoad072.mayReplay(false,false,false,4,4)&&!SetupLoad072.mayReplay(true,false,true,4,4)&&!SetupLoad072.mayReplay(true,false,false,4,5)&&!SetupLoad072.mayReplay(true,true,false,4,4),"replay guard");
  System.out.println("PASS baseline not-ready idle critical delay=-1; actual cooperative direct normal child explicit cancel "+explicit+"ms and hidden+critical "+hidden+"ms, foreign child alive, old ticket/prebind/late bind/replay protected, no weights. Linux JVM synthetic signal, no Android/physical measurements.");
 }
}
