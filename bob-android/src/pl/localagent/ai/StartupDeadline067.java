package pl.localagent.ai;
import java.io.IOException;
import java.util.function.LongSupplier;
/** Absolute monotonic cold-load deadline; never used during active inference. */
final class StartupDeadline067 {
    static final long LIMIT_MS=180000L;
    static final String MESSAGE="Silnik lokalny nie potwierdził gotowości w wyznaczonym czasie. Przerwałem ładowanie; wybór modelu pozostaje bez zmian.";
    static final String UNCERTAIN="Silnik lokalny nie potwierdził gotowości w wyznaczonym czasie. Nie potwierdziłem zwolnienia procesu; nie uruchamiam drugiego modelu.";
    static final class Timeout extends IOException{Timeout(){super(MESSAGE);}}
    interface Check{void run()throws Exception;}
    private final long end;private final LongSupplier now;
    StartupDeadline067(){this(LIMIT_MS);}
    StartupDeadline067(long ms){this(ms,android.os.SystemClock::elapsedRealtime);}
    StartupDeadline067(long ms,LongSupplier clock){
        if(ms<=0||ms>LIMIT_MS)throw new IllegalArgumentException("startup deadline");
        now=clock;end=clock.getAsLong()+ms;
    }
    long remaining(){return Math.max(0,end-now.getAsLong());}
    void check()throws Timeout{if(remaining()<=0)throw new Timeout();}
    void waitFor(long ms,Check checkpoint)throws Exception{
        long until=Math.min(end,now.getAsLong()+ms);
        while(now.getAsLong()<until){
            checkpoint.run();check();long wait=Math.min(100,Math.max(0,until-now.getAsLong()));
            if(wait>0)Thread.sleep(wait);
        }
        checkpoint.run();check();
    }
}
