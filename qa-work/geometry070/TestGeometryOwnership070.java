package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
final class TestGeometryOwnership070 {
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface T{void run()throws Exception;}
 static void held(T t)throws Exception{boolean h=false;try{t.run();}catch(Exception e){h=true;}need(h,"expected hold");}
 static final String S="a".repeat(64),FOREIGN="f".repeat(64);
 static GeometryReviewState070.Review compute(GeometryReviewState070 v,GeometryTypedPlan070 p,byte[] receipt)throws Exception{
  GeometryReviewState070.Draft d=v.offer(p,S,true);GeometryReviewState070.Work w=v.select(d.token,S,true,true);need(w.verify(receipt),"verify");return v.finish(w,receipt,S);
 }
 public static void main(String[] args)throws Exception{
  Path p=Paths.get(args[0]);GeometryTypedPlan070 a=TestGeometryTyped070.plan("ring-before"),b=TestGeometryTyped070.plan("ring-after");
  byte[] ar=TestGeometryTyped070.node(p,a),br=TestGeometryTyped070.node(p,b),key=new byte[32];new java.security.SecureRandom().nextBytes(key);
  GeometryReviewState070 v=new GeometryReviewState070(true,key,()->1L);
  GeometryReviewState070.Draft old=v.offer(a,S,true),fresh=v.offer(b,S,true);held(()->v.offer(null,S,true));held(()->v.offer(a,"bad",true));held(()->v.select(old.token,S,true,true));held(()->v.discard(old.token,S,true));
  GeometryReviewState070.Work w=v.select(fresh.token,S,true,true);need(w.verify(br),"fresh preserved");GeometryReviewState070.Review r=v.finish(w,br,S);need(r.sha.equals("59c3743a0364d7aaaa993fb7da033621a02753ad5598300c5e37c57906b39cec"),"actual exact");
  GeometryReviewState070.Review newer=compute(v,a,ar);held(()->v.beginExport(r.token,r.sha,S,true));held(()->v.discard(r.token,S,true));
  String oldTicket=v.beginExport(newer.token,newer.sha,S,true);byte[] first=v.consumeExport(oldTicket,S,true);
  GeometryReviewState070.Review next=compute(v,b,br);String t=v.beginExport(next.token,next.sha,S,true);held(()->v.consumeExport(oldTicket,S,true));held(()->v.discard(oldTicket,S,true));need(GeometryReviewState070.sha(v.consumeExport(t,S,true)).equals(next.sha),"new export preserved");
  GeometryReviewState070.Draft d1=v.offer(a,S,true);GeometryReviewState070.Work w1=v.select(d1.token,S,true,true);need(w1.verify(ar),"real old verifier");GeometryReviewState070.Draft d2=v.offer(b,S,true);GeometryReviewState070.Work w2=v.select(d2.token,S,true,true);need(w2.verify(br),"real newer verifier");held(()->v.finish(w1,ar,S));GeometryReviewState070.Review rr=v.finish(w2,br,S);
  held(()->v.beginExport(rr.token,FOREIGN,S,true));held(()->v.beginExport(rr.token,rr.sha,S,true));
  GeometryReviewState070.Draft d3=v.offer(a,S,true);GeometryReviewState070.Work w3=v.select(d3.token,S,true,true);need(w3.verify(ar),"real verifier");byte[] tampered=ar.clone();tampered[8]^=1;held(()->v.finish(w3,tampered,S));held(()->v.finish(w3,ar,S));
  GeometryReviewState070.Review discard=compute(v,b,br);v.discard(discard.token,S,true);held(()->v.beginExport(discard.token,discard.sha,S,true));
  // Reentrant callback replaces the slot while old current() is checking its clock.
  final GeometryReviewState070[] box={null};final boolean[] fire={false};final GeometryReviewState070.Draft[] replacement={null};
  box[0]=new GeometryReviewState070(true,key,()->{if(fire[0]){fire[0]=false;try{replacement[0]=box[0].offer(b,S,true);}catch(Exception e){throw new AssertionError(e);}}return 1L;});
  GeometryReviewState070.Draft reentrant=box[0].offer(a,S,true);fire[0]=true;held(()->box[0].select(reentrant.token,S,true,true));need(replacement[0]!=null,"replacement");
  GeometryReviewState070.Work ok=box[0].select(replacement[0].token,S,true,true);need(ok.verify(br),"reentrant new");GeometryReviewState070.Review finalR=box[0].finish(ok,br,S);need(finalR.sha.equals(next.sha),"reentrant exact");
  GeometrySafTickets070 picker=new GeometrySafTickets070();int q1=picker.issue(oldTicket);need(picker.take(q1).equals(oldTicket),"first");int q2=picker.issue(t);need(q1!=q2&&picker.take(q1)==null&&picker.pending(),"old SAF result must not consume new picker");need(picker.take(q2).equals(t)&&picker.take(q2)==null,"exact one-use SAF");
  java.util.concurrent.atomic.AtomicInteger persisted=new java.util.concurrent.atomic.AtomicInteger(GeometrySafTickets070.LOW);GeometrySafTickets070 freshProcess=new GeometrySafTickets070(()->persisted.getAndIncrement());int oldCode=freshProcess.issue(oldTicket);
  GeometrySafTickets070 recreated=new GeometrySafTickets070(()->persisted.getAndIncrement());int newCode=recreated.issue(t);need(oldCode!=newCode&&recreated.take(oldCode)==null&&recreated.take(newCode).equals(t),"persisted allocator cross-instance");
  System.out.println("PASS JVM actual ring before/after Node receipts/GLBs; old draft/review/Work/discard/export + malformed offer preserve newest; owned SHA/receipt tamper clears; reentrant replacement preserved; old/duplicate SAF result cannot consume newer picker; no project writes.");
 }
}
