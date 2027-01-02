package pl.localagent.ai;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
public class TestDocxPickerIngress076 {
 static void ok(boolean b){if(!b)throw new AssertionError();}
 static String n(char c){return new String(new char[64]).replace('\0',c);}
 public static void main(String[] args)throws Exception{
  DocxPickerIngress076<String> a=new DocxPickerIngress076<>();String old=n('a'),fresh=n('b');
  ok(!a.offer(old,1,1,"stale"));a.issue(old,1);
  ok(!a.offer(fresh,1,1,"foreign")&&!a.offer(old,2,1,"wrong generation")&&!a.offer(old,1,1,null));
  ok(a.offer(old,1,1,"selected"));ok(!a.offer(old,1,0,"duplicate"));ok(a.take(1,false)==null&&a.take(2,true)==null);
  DocxPickerIngress076.Result<String> r=a.take(1,true);ok(r!=null&&r.data.equals("selected")&&r.nonce.equals(old)&&r.code==1);
  ok(a.take(1,true)==null&&!a.offer(old,1,1,"replay"));
  a.issue(old,2);ok(a.offer(old,2,1,"queued"));a.issue(fresh,3);
  ok(a.take(3,true)==null&&!a.offer(old,2,1,"old callback")&&a.offer(fresh,3,0,"cancel"));ok(a.take(3,true).code==0);
  a.issue(old,4);ok(a.offer(old,4,1,"old activity"));a.clear();ok(a.take(4,true)==null&&!a.offer(old,4,1,"late"));
  DocxPickerIngress076<String> restarted=new DocxPickerIngress076<>();ok(!restarted.offer(old,4,1,"old process"));restarted.issue(fresh,0);ok(!restarted.offer(old,0,1,"stale request code"));
  CountDownLatch start=new CountDownLatch(1);AtomicInteger wins=new AtomicInteger();ExecutorService pool=Executors.newFixedThreadPool(2);
  try{
   Future<?> x=pool.submit(()->{try{start.await();if(restarted.offer(fresh,0,1,"one"))wins.incrementAndGet();}catch(InterruptedException e){Thread.currentThread().interrupt();}});
   Future<?> y=pool.submit(()->{try{start.await();if(restarted.offer(fresh,0,0,"two"))wins.incrementAndGet();}catch(InterruptedException e){Thread.currentThread().interrupt();}});
   start.countDown();x.get(5,TimeUnit.SECONDS);y.get(5,TimeUnit.SECONDS);ok(wins.get()==1&&restarted.take(0,true)!=null&&restarted.take(0,true)==null);
  }finally{pool.shutdownNow();ok(pool.awaitTermination(5,TimeUnit.SECONDS));}
  System.out.println("PASS JVM actual opaque nonce/current generation mailbox: foreign, duplicate, background deferred, stale supersession, canceled result, restart and concurrent one-use.");
 }
}
