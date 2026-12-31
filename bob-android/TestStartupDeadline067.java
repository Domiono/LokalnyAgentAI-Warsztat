package pl.localagent.ai;
import java.util.concurrent.TimeUnit;
public final class TestStartupDeadline067{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args)throws Exception{
  long[] now={0};StartupDeadline067 fake=new StartupDeadline067(1000,()->now[0]);
  check(fake.remaining()==1000,"initial");now[0]=999;fake.check();now[0]=1000;
  try{fake.check();throw new AssertionError("overshot accepted");}catch(StartupDeadline067.Timeout expected){}
  long begin=android.os.SystemClock.elapsedRealtime();
  Process child=new ProcessBuilder("/system/bin/sleep","120").start();
  StartupDeadline067 real=new StartupDeadline067(550);
  try{
   real.waitFor(2000,()->{check(child.isAlive(),"premature child exit");});
   throw new AssertionError("deadline did not stop wait");
  }catch(StartupDeadline067.Timeout expected){
   child.destroy();if(!child.waitFor(2,TimeUnit.SECONDS)){child.destroyForcibly();check(child.waitFor(2,TimeUnit.SECONDS),"cleanup");}
  }
  long elapsed=android.os.SystemClock.elapsedRealtime()-begin;
  check(!child.isAlive()&&elapsed>=550&&elapsed<3500,"actual scaled deadline/child cleanup");
  System.out.println("PASS actual Android elapsedRealtime deadline "+elapsed+" ms, real QA child reaped. Scaled synthetic timeout; not physical model benchmark.");
 }
}
