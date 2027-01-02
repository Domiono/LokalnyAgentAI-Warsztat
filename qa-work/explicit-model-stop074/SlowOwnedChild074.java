package pl.localagent.ai;
import java.util.Arrays;
public final class SlowOwnedChild074 {
 public static void main(String[] args)throws Exception{
  byte[] memory=new byte[64*1024*1024];Arrays.fill(memory,(byte)7);
  Runtime.getRuntime().addShutdownHook(new Thread(()->{try{Thread.sleep(1500);}catch(InterruptedException ignored){}if(memory[0]!=7)throw new AssertionError();}));
  System.out.println("READY");System.out.flush();Thread.sleep(60000);
 }
}
