package pl.localagent.ai;
import java.io.*;
import java.util.concurrent.TimeUnit;
public final class TestEngineCleanup070{
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    static Process start(boolean stubborn)throws Exception{
        String script=stubborn?"trap '' TERM; echo READY; exec sleep 60":"echo READY; exec sleep 60";
        File a=new File("/system/bin/sh");
        Process p=new ProcessBuilder(a.exists()?a.toString():"/bin/sh","-c",script).redirectErrorStream(true).start();
        BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream()));
        if(!"READY".equals(r.readLine())){p.destroyForcibly();throw new IOException("child setup");}
        return p;
    }
    static long elapsed(long before){return TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-before);}
    public static void main(String[] args)throws Exception{
        Process old=start(true),current=start(false),normal=start(false),cancelled=start(true),uiOwner=start(true);
        try{
            old.destroy();Thread.sleep(300);need(old.isAlive(),"fixture must resist legacy TERM");
            long t=System.nanoTime();EngineCleanup070.reap(old,300,2000);long forced=elapsed(t);
            need(!old.isAlive(),"old child not reaped");need(current.isAlive(),"unrelated live child killed");
            need(EngineCleanup070.deadOwner(old,old),"exact dead child should normalize");
            need(!EngineCleanup070.deadOwner(old,current)&&!EngineCleanup070.deadOwner(current,current)&&!EngineCleanup070.deadOwner(null,null),"stale or live owner must not normalize");
            t=System.nanoTime();EngineCleanup070.reap(normal,300,2000);long ordinary=elapsed(t);need(!normal.isAlive(),"normal child not reaped");
            Thread.currentThread().interrupt();t=System.nanoTime();EngineCleanup070.reap(cancelled,300,2000);long interrupted=elapsed(t);
            need(!cancelled.isAlive(),"interrupted worker child remains");need(Thread.interrupted(),"interrupt status lost");
            t=System.nanoTime();EngineCleanup070.signalForce(uiOwner);long signal=elapsed(t);
            need(uiOwner.waitFor(2,TimeUnit.SECONDS)&&!uiOwner.isAlive(),"UI force did not terminate exact child");
            EngineCleanup070.reap(old,300,2000);need(current.isAlive(),"stale cleanup killed new child");
            Process outgoing=start(true);Process replacement=null;
            java.util.concurrent.FutureTask<Void> cleanup=new java.util.concurrent.FutureTask<>(()->{EngineCleanup070.reap(outgoing,500,2000);return null;});
            Thread thread=new Thread(cleanup,"cleanup-test");thread.start();
            try{
                Thread.sleep(100);need(outgoing.isAlive(),"stale-owner race not exercised");
                replacement=start(false);cleanup.get(3,TimeUnit.SECONDS);
                need(!outgoing.isAlive()&&replacement.isAlive()&&current.isAlive(),"replacement killed during stale cleanup");
            }finally{outgoing.destroyForcibly();outgoing.waitFor(2,TimeUnit.SECONDS);if(replacement!=null){replacement.destroyForcibly();replacement.waitFor(2,TimeUnit.SECONDS);}thread.join(3000);need(!thread.isAlive(),"cleanup thread not reaped");}
            System.out.printf("PASS actual owned stubborn child: legacy TERM alive 300ms; force reap %dms; normal %dms; interrupted %dms; non-wait signal %dms; stale/replacement untouched%n",forced,ordinary,interrupted,signal);
        }finally{for(Process p:new Process[]{old,current,normal,cancelled,uiOwner}){p.destroyForcibly();p.waitFor(2,TimeUnit.SECONDS);}}
    }
}
