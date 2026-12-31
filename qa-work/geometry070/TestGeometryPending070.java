package pl.localagent.ai;
import java.nio.file.*;
final class TestGeometryPending070 {
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String a="a".repeat(64),b="b".repeat(64);long[] now={1L};byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);
  GeometryReviewState070 s=new GeometryReviewState070(true,key,()->now[0]);
  GeometryTypedPlan070 plan=TestGeometryTyped070.plan("ring-after");
  byte[] receipt=TestGeometryTyped070.node(Paths.get(args[0]),plan);
  need(!s.pending(a));GeometryReviewState070.Draft d=s.offer(plan,a,true);need(s.pending(a)&&!s.pending(b));
  GeometryReviewState070.Work w=s.select(d.token,a,true,true);need(s.pending(a)&&w.verify(receipt));GeometryReviewState070.Review r=s.finish(w,receipt,a);
  need(s.pending(a)&&!s.pending(b));
  String t=s.beginExport(r.token,r.sha,a,true);need(s.pending(a));need(GeometryReviewState070.sha(s.consumeExport(t,a,true)).equals(r.sha));need(!s.pending(a));
  GeometryReviewState070.Draft old=s.offer(plan,a,true);now[0]+=30001;need(!s.pending(a));
  GeometryReviewState070.Draft fresh=s.offer(plan,a,true);need(s.pending(a));boolean held=false;try{s.discard(old.token,a,true);}catch(Exception x){held=true;}
  need(held&&s.pending(a));GeometryReviewState070.Work w2=s.select(fresh.token,a,true,true);need(w2.verify(receipt));GeometryReviewState070.Review r2=s.finish(w2,receipt,a);need(r2.sha.equals(r.sha));
  System.out.println("PASS JVM actual pending ownership exact scope and phase, expiry read-only, stale discard preserves new model/token, exact original geometry");
 }
}
