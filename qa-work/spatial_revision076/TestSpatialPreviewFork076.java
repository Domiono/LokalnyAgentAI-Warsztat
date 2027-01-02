package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.*;
public final class TestSpatialPreviewFork076 {
 static void yes(boolean b){if(!b)throw new AssertionError();}
 interface Run{void run()throws Exception;}
 static void hold(String label,Run r)throws Exception{try{r.run();throw new AssertionError("accepted "+label);}catch(IOException|IllegalArgumentException ex){System.out.println("HOLD "+label);}}
 static double[] a(double... x){return x;}
 static SpatialAssembly075.Proposal plan(String scope,boolean revised)throws Exception{
  var box=SpatialAssembly075.Shape.BOX;var circle=SpatialAssembly075.Shape.CIRCLE;var color=a(37,52,63,12,70);
  var base=new SpatialAssembly075.Part("czesc1",box,a(30,20,4),a(0,0,2),a(0,0,-2),color,List.of());
  var upper=new SpatialAssembly075.Part("czesc2",box,a(revised?26:30,20,4),a(0,0,6),a(0,0,-2),color,revised?List.of(new SpatialAssembly075.Hole(circle,a(4,4),a(0,0))):List.of());
  return SpatialAssembly075.prepare("Ręcznie zdefiniowany zestaw części",scope,List.of(base,upper),List.of(new SpatialAssembly075.Contact("czesc1","czesc2")),true);
 }
 static byte[] actual(GeometryAssemblyWork071.PartWork q,String node,String script)throws Exception{
  ProcessBuilder pb=new ProcessBuilder(node,"--max-old-space-size=96",script,"--binary");pb.redirectError(ProcessBuilder.Redirect.INHERIT);pb.environment().keySet().removeIf(k->k.toUpperCase(Locale.ROOT).startsWith("NODE_")||k.toUpperCase(Locale.ROOT).startsWith("NPM_"));
  Process c=pb.start();try{try(OutputStream o=c.getOutputStream()){o.write(q.source.getBytes(java.nio.charset.StandardCharsets.UTF_8));}byte[] b=c.getInputStream().readNBytes(480129);yes(c.waitFor(12,java.util.concurrent.TimeUnit.SECONDS)&&c.exitValue()==0&&b.length<=480128);return b;}finally{if(c.isAlive())c.destroyForcibly();}
 }
 static GeometryAssemblyWork071.Verified complete(GeometryAssemblyWork071 w,String node,String script,List<String> names)throws Exception{
  GeometryAssemblyWork071.PartWork p;while((p=w.next())!=null){byte[] r=actual(p,node,script);yes(p.verify(r));w.accept(p,r);names.add(p.name);}return w.build();
 }
 public static void main(String[] args)throws Exception{
  Path out=Path.of(args[0]);String node=args[1],script=args[2],scope="a".repeat(64),other="b".repeat(64);long[] now={1000};var old=new GeometryReviewState070(true,new byte[32],()->now[0]);
  var original=plan(scope,false);var changed=plan(scope,true);var d=old.offerSpatial(original,original.goal(),scope,true);var work=old.selectAssembly(d.token,scope,true,true);List<String> names=new ArrayList<>();var v=complete(work,node,script,names);yes(names.equals(List.of("czesc1","czesc2")));
  var review=old.finishAssembly(work,v,scope);byte[] before=review.previewGlb();yes(old.spatialEdit(review,scope)==original);Files.write(out.resolve("before.glb"),before,StandardOpenOption.CREATE_NEW);
  hold("foreign scope",()->old.forkSpatialRevision(review,other,changed,true));hold("no explicit consent",()->old.forkSpatialRevision(review,scope,changed,false));hold("same plan",()->old.forkSpatialRevision(review,scope,original,true));hold("wrong source scope",()->old.forkSpatialRevision(review,scope,plan(other,true),true));yes(old.spatialEdit(review,scope)==original);
  var cancelled=old.forkSpatialRevision(review,scope,changed,true);var cw=cancelled.candidate.selectAssembly(cancelled.draft.token,scope,true,true);var late=cw.next();yes(late.name.equals("czesc2"));byte[] receipt=actual(late,node,script);cancelled.candidate.cancel();hold("late stopped receipt",()->late.verify(receipt));hold("late stopped accept",()->cw.accept(late,receipt));yes(old.spatialEdit(review,scope)==original&&Arrays.equals(before,review.previewGlb()));
  var invalid=old.forkSpatialRevision(review,scope,changed,true);var iw=invalid.candidate.selectAssembly(invalid.draft.token,scope,true,true);var bad=iw.next();byte[] broken=receipt.clone();broken[broken.length-1]^=1;boolean held=false;try{held=!bad.verify(broken);}catch(IOException|IllegalArgumentException e){held=true;}yes(held);invalid.candidate.cancel();yes(old.spatialEdit(review,scope)==original&&Arrays.equals(before,review.previewGlb()));
  var valid=old.forkSpatialRevision(review,scope,changed,true);var vw=valid.candidate.selectAssembly(valid.draft.token,scope,true,true);names.clear();var vv=complete(vw,node,script,names);yes(names.equals(List.of("czesc2")));var newReview=valid.candidate.finishAssembly(vw,vv,scope);yes(valid.candidate.spatialEdit(newReview,scope)==changed&&old.spatialEdit(review,scope)==original);yes(!Arrays.equals(before,newReview.previewGlb()));Files.write(out.resolve("after.glb"),newReview.previewGlb(),StandardOpenOption.CREATE_NEW);
  hold("foreign old review cannot consume candidate",()->valid.candidate.beginExport(review.token,review.sha,scope,true));yes(valid.candidate.pending(scope));yes(old.pending(scope));
  // Original deadline never renewed by candidate fork or managed cancellation.
  now[0]+=60001;hold("old original expiry unchanged",()->old.spatialEdit(review,scope));yes(!old.pending(scope));old.cancel();valid.candidate.cancel();
  System.out.println("PASS JVM actual pinned Manifold fork: initial two workers, changed-only one, exact original retained on stopped/failed candidate, stale/foreign/no-consent held and original TTL unchanged. NOT Android UI Stop. old="+review.sha+" new="+newReview.sha);
 }
}
