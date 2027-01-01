package pl.localagent.ai;
import java.util.concurrent.atomic.AtomicLong;
/** Activity-local generation: a started read cannot revive merely because the same UI returns. */
final class ReadForeground071 {
 private final AtomicLong epoch=new AtomicLong();
 long capture(){return epoch.get();}
 void revoke(){epoch.incrementAndGet();}
 boolean current(long token,boolean hidden){return !hidden&&token==epoch.get();}
}
