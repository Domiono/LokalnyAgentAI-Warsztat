package pl.localagent.ai;
import java.io.IOException;
import java.util.concurrent.TimeUnit;
public final class TestStartupCancel066{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Process sleep()throws Exception{return new ProcessBuilder("/system/bin/sleep","60").start();}
 static void killed(Process p)throws Exception{need(p.waitFor(3,TimeUnit.SECONDS)&&!p.isAlive(),"process left resident");}
 public static void main(String[] args)throws Exception{
    Process p=sleep(),other=sleep();
    try{
       StartupCancel066 before=new StartupCancel066();
       need(before.request(null),"before spawn cancellation");
       try{before.bind(p);throw new AssertionError("late process should be killed");}catch(IOException expected){}
       killed(p);need(before.finish()&&other.isAlive(),"unexpected owner");
       StartupCancel066 active=new StartupCancel066();Process target=sleep();
       try{
         active.bind(target);need(!active.request(other)&&other.isAlive(),"wrong owner touched");
         need(active.request(target),"cancel active");killed(target);need(active.finish(),"cancel not retained");
       }finally{target.destroyForcibly();}
       StartupCancel066 finished=new StartupCancel066();finished.bind(other);need(!finished.finish()&&!finished.request(other)&&other.isAlive(),"late cancel hit live model");
       System.out.println("PASS: real Android child processes; cancel before spawn/while loading, wrong owner and late click protected");
    }finally{p.destroyForcibly();other.destroyForcibly();}
 }
}
