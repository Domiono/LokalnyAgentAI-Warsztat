package pl.bob.timer;
import java.util.Locale;
/** Pure bounded elapsed-time state machine: injected monotonic milliseconds, no ticking counters. */
public final class TimerRules {
 public static final long MAX=86400000L;
 public final long limit;
 public long accrued,origin; public boolean running;
 public TimerRules(long limit){if(limit<1000||limit>MAX)throw new IllegalArgumentException();this.limit=limit;}
 public long elapsed(long now){long delta=running&&now>=origin?Math.min(limit,now-origin):0;return Math.min(limit,accrued+delta);}
 public void start(long now){if(!running&&elapsed(now)<limit&&now>=0){origin=now;running=true;}}
 public void pause(long now){accrued=elapsed(now);origin=0;running=false;}
 public void reset(){accrued=0;origin=0;running=false;}
 public void restore(long saved,long origin,boolean run,long now,boolean sameBoot){
  if(saved<0||saved>limit||origin<0||now<0)throw new IllegalArgumentException();
  accrued=saved;this.origin=origin;running=run&&sameBoot&&origin<=now;
  if(!running)this.origin=0;
  if(elapsed(now)==limit)pause(now);
 }
 public String display(long now,boolean countdown){
  long e=elapsed(now), seconds=countdown?(limit-e+999)/1000:e/1000;
  return String.format(Locale.ROOT,"%02d:%02d:%02d",seconds/3600,(seconds/60)%60,seconds%60);
 }
}
