package pl.localagent.ai;

import java.io.IOException;
import java.util.concurrent.TimeUnit;

/** Bounded cleanup of a Process object already owned by this activity.
 * No PID lookup, shell, other process or automatic model launch. Worker only. */
final class EngineCleanup070 {
    static final long GRACE_MS=5000, FORCE_MS=5000;
    private static boolean await(Process owner,long deadline)throws InterruptedException{
        long remaining=deadline-System.nanoTime();
        return !owner.isAlive()||(remaining>0&&owner.waitFor(remaining,TimeUnit.NANOSECONDS));
    }
    static void reap(Process owner)throws IOException{
        reap(owner,GRACE_MS,FORCE_MS);
    }
    static void reap(Process owner,long graceful,long forced)throws IOException{
        if(owner==null||!owner.isAlive())return;
        if(graceful<0||forced<=0)throw new IllegalArgumentException("Invalid bounded cleanup");
        boolean interrupted=Thread.interrupted();
        try{
            if(!interrupted){
                owner.destroy();
                long deadline=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(graceful);
                try{if(await(owner,deadline))return;}
                catch(InterruptedException e){interrupted=true;}
            }
            if(owner.isAlive())owner.destroyForcibly();
            long deadline=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(forced);
            while(owner.isAlive()){
                try{if(await(owner,deadline))return;break;}
                catch(InterruptedException e){interrupted=true;if(deadline-System.nanoTime()<=0)break;}
            }
            if(owner.isAlive())throw new IOException("Nie potwierdziłem zwolnienia poprzedniego silnika.");
        }finally{if(interrupted)Thread.currentThread().interrupt();}
    }
    static boolean deadOwner(Process observed,Process current){
        return observed!=null&&observed==current&&!observed.isAlive();
    }
    /** UI teardown may signal but never wait. Late worker cleanup still owns its Process. */
    static void signalForce(Process owner){
        if(owner==null||!owner.isAlive())return;
        try{owner.destroyForcibly();}catch(RuntimeException e){try{owner.destroy();}catch(RuntimeException ignored){}}
    }
}
