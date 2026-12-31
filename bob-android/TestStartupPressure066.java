package pl.localagent.ai;
public final class TestStartupPressure066{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args)throws Exception{
    long floor=StartupPressure066.FLOOR;StartupPressure066 p=new StartupPressure066();
    need(!p.observe(0,floor,false),"OS didn't confirm");
    need(p.observe(10,floor,true),"first");
    need(p.observe(100,floor,true),"isolated quick repeat");
    need(!p.observe(400,floor+1,true),"free recovered");
    need(p.observe(500,0,true),"second episode");
    need(!p.observe(1000,-1,true),"unknown resets");
    need(p.observe(1100,0,true),"first of new episode");
    need(p.observe(1800,0,true),"750 ms hysteresis");
    try{p.observe(1850,0,true);throw new AssertionError("confirmed pressure not rejected");}
    catch(StartupPressure066.Pressure expected){need(expected.getMessage().equals(StartupPressure066.MESSAGE),"message");}
    System.out.println("PASS: confirmed OS low flag + 384 MiB; timed consecutive samples; transient and unknown reset");
 }
}
