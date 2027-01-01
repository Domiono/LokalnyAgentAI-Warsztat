package pl.localagent.ai;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
/** Host-only test of actual scope nesting used by Android callback. No UI claim. */
public final class QueueCeilingProof071 {
 static void eq(Object expected,Object actual){if(!expected.equals(actual))throw new AssertionError(expected+" != "+actual);}
 public static void main(String[] args)throws Exception{
  ExecutorService worker=Executors.newSingleThreadExecutor();
  AtomicReference<Runnable> callback=new AtomicReference<>();AtomicInteger publicCalls=new AtomicInteger();
  try{
   for(TurnCeiling071.Mode old:TurnCeiling071.Mode.values()){
    TurnCeiling071.Mode next=old==TurnCeiling071.Mode.STANDARD?TurnCeiling071.Mode.LOCAL_ONLY:TurnCeiling071.Mode.STANDARD;
    try(TurnCeiling071.Scope s=TurnCeiling071.enter(old)){
     worker.submit(TurnCeiling071.bind(()->{
      eq(old,TurnCeiling071.current());callback.set(TurnCeiling071.bind(()->{
       eq(old,TurnCeiling071.current());
       // Actual nested helper remains local for either cross-mode transition.
       try(TurnCeiling071.Scope n=TurnCeiling071.enter(next)){
        eq(TurnCeiling071.Mode.LOCAL_ONLY,TurnCeiling071.current());
        try{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);publicCalls.incrementAndGet();throw new AssertionError("old scope widened");}catch(TurnCeiling071.Blocked expected){}
       }
      }));
     })).get(5,TimeUnit.SECONDS);
    }
    callback.get().run();eq(TurnCeiling071.Mode.STANDARD,TurnCeiling071.current());eq(0,publicCalls.get());
   }
   // A genuine new standard event after old callback completed.
   worker.submit(TurnCeiling071.bind(()->{try{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);publicCalls.incrementAndGet();}catch(Exception e){throw new AssertionError(e);}})).get(5,TimeUnit.SECONDS);
   eq(1,publicCalls.get());System.out.println("PASS actual TurnCeiling071 worker and bound callback cross-mode intersection, both local, fresh standard exactly once");
  }finally{worker.shutdownNow();}
 }
}
