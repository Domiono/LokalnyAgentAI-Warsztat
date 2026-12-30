package pl.localagent.ai;
public final class TestIdleRelease051{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  check(!IdleRelease051.shouldRelease(false,true,false,false,100000,false));
  check(!IdleRelease051.shouldRelease(false,true,false,true,29999,false));
  check(IdleRelease051.shouldRelease(false,true,false,true,30000,false));
  check(!IdleRelease051.shouldRelease(true,true,false,true,100000,true));
  check(!IdleRelease051.shouldRelease(false,true,true,true,100000,true));
  check(!IdleRelease051.shouldRelease(false,false,false,true,100000,true));
  check(IdleRelease051.shouldRelease(false,true,false,false,0,true));
  System.out.println("PASS: release only idle model after grace or critical pressure, never active work or coding.");
 }
}
