package pl.localagent.ai;
import java.nio.file.*;import java.util.concurrent.atomic.AtomicLong;import org.json.*;
final class TestInlineDraftExpiry074 {
 static final String scope="c".repeat(64);
 static void expect(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  GeometryAssemblyTyped071 plan=TestInlineTyped073.plan(new JSONObject(Files.readString(Path.of(args[0]))));
  for(long elapsed:new long[]{29999,30000,30001,45000}){
   AtomicLong clock=new AtomicLong(1000);GeometryReviewState070 s=new GeometryReviewState070(true,new byte[32],clock::get);
   GeometryReviewState070.Draft d=s.offerAssembly(plan,scope,true);clock.addAndGet(elapsed);
   GeometryAssemblyWork071 w=null;boolean held=false;try{w=s.selectAssembly(d.token,scope,true,true);}catch(Exception e){expect(GeometryReviewState070.HOLD.equals(e.getMessage()),"exact hold");held=true;}
   expect(held==(elapsed>30000),"draft boundary "+elapsed);
   if(held){expect(!s.pending(scope),"owned expired draft cleared");System.out.println("HOLD exact assembly draft age "+elapsed+"ms, no dispatch");}
   else{expect(s.assemblyAlive(w,scope),"selected same owner");s.cancel();System.out.println("PASS select exact reviewed draft age "+elapsed+"ms");}
  }
  // Old expired offer never creates work; re-offer fresh explicit original plan at real same state and execute two pinned Node receipts.
  AtomicLong clock=new AtomicLong(0);GeometryReviewState070 s=new GeometryReviewState070(true,new byte[32],clock::get);GeometryReviewState070.Draft old=s.offerAssembly(plan,scope,true);clock.set(30001);
  try{s.selectAssembly(old.token,scope,true,true);throw new AssertionError("expired accepted");}catch(java.io.IOException expected){}
  GeometryReviewState070.Draft fresh=s.offerAssembly(plan,scope,true);GeometryAssemblyWork071 w=s.selectAssembly(fresh.token,scope,true,true);int count=0;
  for(GeometryAssemblyWork071.PartWork q;(q=w.next())!=null;){byte[] r=TestInlineTyped073.compute(args[1],args[2],q.source.getBytes(java.nio.charset.StandardCharsets.UTF_8));expect(q.verify(r),"valid receipt");w.accept(q,r);count++;}
  GeometryReviewState070.Review r=s.finishAssembly(w,w.build(),scope);expect(count==2&&r.sha.equals("23382865dc5d29669f0681c8cb1c5b3947745d68eddd29565b8067e047825bfc"),"fresh golden");System.out.println("PASS explicit fresh same-state actual two Node receipts and exact verified GLB "+r.sha);
 }
}
