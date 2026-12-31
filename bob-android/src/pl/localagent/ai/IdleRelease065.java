package pl.localagent.ai;

/** Delay to next safe idle release; no stopping useful work or temporary coder. */
final class IdleRelease065 {
    static final long FOREGROUND_GRACE_MS=180_000L;
    static final long BUSY_RECHECK_MS=5_000L;
    static long delay(boolean running,boolean busy,boolean coding,boolean hidden,long hiddenFor,boolean critical,long idleFor){
        if(!running)return -1;
        if(busy||coding)return BUSY_RECHECK_MS;
        if(IdleRelease051.shouldRelease(false,true,false,hidden,hiddenFor,critical))return 0;
        long remaining=Math.max(0,FOREGROUND_GRACE_MS-Math.max(0,idleFor));
        if(hidden)remaining=Math.min(remaining,Math.max(0,IdleRelease051.BACKGROUND_GRACE_MS-Math.max(0,hiddenFor)));
        return remaining;
    }
}
