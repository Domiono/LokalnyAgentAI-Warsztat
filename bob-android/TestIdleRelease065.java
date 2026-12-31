package pl.localagent.ai;
public final class TestIdleRelease065{
    static void delay(long expected,boolean running,boolean busy,boolean coding,boolean hidden,long hiddenFor,boolean critical,long idle){
        long got=IdleRelease065.delay(running,busy,coding,hidden,hiddenFor,critical,idle);
        if(got!=expected)throw new AssertionError("delay "+got+" should be "+expected);
    }
    public static void main(String[] args){
        delay(-1,false,false,false,false,0,false,300000);
        delay(1,true,false,false,false,0,false,179999);
        delay(0,true,false,false,false,0,false,180000);
        delay(5000,true,true,false,false,0,false,180000);
        delay(5000,true,false,true,false,0,true,180000);
        delay(5000,true,true,false,true,300000,true,300000);
        delay(1,true,false,false,true,29999,false,0);
        delay(0,true,false,false,true,30000,false,0);
        delay(0,true,false,false,false,0,true,0);
        delay(1,true,false,false,true,500,false,179999);
        System.out.println("PASS: foreground 180s, background 30s and critical release; busy/coder never stopped, inactive no timer");
    }
}
