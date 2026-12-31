package pl.localagent.ai;
import java.io.*;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.FutureTask;
import java.util.regex.*;
public final class TestEngineCleanup070{
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    static String field(String proc,String key)throws Exception{
        try(BufferedReader r=new BufferedReader(new FileReader(proc))){String s;while((s=r.readLine())!=null)if(s.startsWith(key+":"))return s.substring(key.length()+1).trim();}
        throw new IOException("Missing "+key);
    }
    static final String SELF=self();
    static String self(){try{return field("/proc/self/status","Pid");}catch(Exception e){throw new ExceptionInInitializerError(e);}}
    static void phase(String p){System.out.println("QA_PHASE "+p+" self="+SELF);System.out.flush();}
    static Process start(boolean stubborn)throws Exception{
        String script=stubborn?"trap '' TERM; echo READY $$; exec sleep 60":"echo READY $$; exec sleep 60";
        File a=new File("/system/bin/sh");
        Process p=new ProcessBuilder(a.exists()?a.toString():"/bin/sh","-c",script).redirectErrorStream(true).start();
        try{
            // The one pipe reader consumes only an available byte at a time,
            // including the newline. A partial write cannot block readLine.
            InputStream in=p.getInputStream();StringBuilder ready=new StringBuilder();boolean complete=false;
            long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);
            while(System.nanoTime()<until&&ready.length()<64){
                if(in.available()==0){if(!p.isAlive())break;Thread.sleep(10);continue;}
                int c=in.read();if(c<0)break;if(c=='\n'){complete=true;break;}
                need(c>=32&&c<=126,"invalid child readiness byte");ready.append((char)c);
            }
            need(complete,"child readiness timed out or truncated");
            String line=ready.toString();Matcher m=Pattern.compile("READY ([1-9][0-9]*)").matcher(line);
            need(m.matches(),"child setup: "+line);String pid=m.group(1);
            need(!pid.equals(SELF)&&field("/proc/"+pid+"/status","PPid").equals(SELF)&&p.isAlive(),"fixture must be actual distinct owned live child");
            System.out.println("QA_CHILD pid="+pid+" ppid="+SELF+" stubborn="+stubborn+" process="+p);System.out.flush();return p;
        }catch(Exception|AssertionError e){p.destroyForcibly();p.waitFor(2,TimeUnit.SECONDS);throw e;}
    }
    static long elapsed(long before){return TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-before);}
    static void finish(Process p)throws Exception{
        if(p==null)return;
        if(p.isAlive())p.destroyForcibly();
        need(p.waitFor(2,TimeUnit.SECONDS)&&!p.isAlive(),"fixture child cleanup failed");
    }
    public static void main(String[] args)throws Exception{
        phase("start");
        long forced,ordinary,interrupted,signal;
        // Exact same ownership, termination and normalization assertions, but
        // no five simultaneous shell children. Keep only the actual peer.
        Process old=null,current=null;
        try{
          try{
            phase("stubborn-peer-start");old=start(true);current=start(false);
            phase("legacy-term");old.destroy();Thread.sleep(300);need(old.isAlive(),"fixture must resist legacy TERM");
            phase("force-reap");long t=System.nanoTime();EngineCleanup070.reap(old,300,2000);forced=elapsed(t);
            need(!old.isAlive(),"old child not reaped");need(current.isAlive(),"unrelated live child killed");
            need(EngineCleanup070.deadOwner(old,old),"exact dead child should normalize");
            need(!EngineCleanup070.deadOwner(old,current)&&!EngineCleanup070.deadOwner(current,current)&&!EngineCleanup070.deadOwner(null,null),"stale or live owner must not normalize");
            EngineCleanup070.reap(old,300,2000);need(current.isAlive(),"stale cleanup killed new child");
          }finally{finish(old);}
        Process normal=null;
        try{phase("normal-start");normal=start(false);long t=System.nanoTime();EngineCleanup070.reap(normal,300,2000);ordinary=elapsed(t);need(!normal.isAlive(),"normal child not reaped");}
        finally{finish(normal);}
        Process cancelled=null;
        try{
            phase("interrupted-start");cancelled=start(true);
            Thread.currentThread().interrupt();long t=System.nanoTime();EngineCleanup070.reap(cancelled,300,2000);interrupted=elapsed(t);
            need(!cancelled.isAlive(),"interrupted worker child remains");need(Thread.interrupted(),"interrupt status lost");
        }finally{Thread.interrupted();finish(cancelled);}
        Process uiOwner=null;
        try{phase("ui-signal-start");uiOwner=start(true);long t=System.nanoTime();EngineCleanup070.signalForce(uiOwner);signal=elapsed(t);need(uiOwner.waitFor(2,TimeUnit.SECONDS)&&!uiOwner.isAlive(),"UI force did not terminate exact child");}
        finally{finish(uiOwner);}
        phase("concurrent-replacement-start");
        Process outgoing=start(true),replacement=null;
        FutureTask<Void> cleanup=new FutureTask<>(()->{EngineCleanup070.reap(outgoing,500,2000);return null;});
        Thread thread=new Thread(cleanup,"cleanup-test");thread.start();
        try{
            Thread.sleep(100);need(outgoing.isAlive(),"stale-owner race not exercised");
            replacement=start(false);cleanup.get(3,TimeUnit.SECONDS);
            need(!outgoing.isAlive()&&replacement.isAlive()&&current.isAlive(),"replacement or unrelated peer killed during stale cleanup");
        }finally{finish(outgoing);finish(replacement);thread.join(3000);need(!thread.isAlive(),"cleanup thread not reaped");}
        }finally{finish(current);}
        phase("all-reaped");
        System.out.printf("PASS actual owned stubborn child: legacy TERM alive 300ms; force reap %dms; normal %dms; interrupted %dms; non-wait signal %dms; stale/replacement untouched%n",forced,ordinary,interrupted,signal);
    }
}
