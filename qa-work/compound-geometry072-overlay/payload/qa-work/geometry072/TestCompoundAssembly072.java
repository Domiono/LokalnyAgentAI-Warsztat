package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
import java.io.*;
public final class TestCompoundAssembly072{
 static void yes(boolean b){if(!b)throw new AssertionError();}
 interface Try{void run()throws Exception;}
 static void hold(String label,Try t)throws Exception{boolean held=false;try{t.run();}catch(IOException|IllegalArgumentException ex){held=true;}yes(held);System.out.println("HOLD "+label);}
 static double[] a(double... x){return x;}
 static GeometryTypedPlan070 shape(GeometryTypedPlan070.Form f,double[] d,double[] m,double[] lo,double[] hi,double distance)throws Exception{return new GeometryTypedPlan070(Arrays.asList(new GeometryTypedPlan070.Part(f,GeometryTypedPlan070.Op.BASE,d,a(0,0,0))),m,lo,hi,0,Arrays.asList(new GeometryTypedPlan070.Check(0,0,30,false,distance)));}
 static GeometryAssemblyTyped071.Component part(String n,GeometryTypedPlan070 s,double[] o,double[] p)throws Exception{return new GeometryAssemblyTyped071.Component(n,s,o,p);}
 static GeometryAssemblyTyped071.Contact contact(String l,String u,double[] x,double[] y,double[] z)throws Exception{return new GeometryAssemblyTyped071.Contact(l,u,new double[][]{x,y,z});}
 static GeometryAssemblyTyped071 source()throws Exception{
  return new GeometryAssemblyTyped071(Arrays.asList(
   part("deck",shape(GeometryTypedPlan070.Form.BOX,a(60,40,4),a(.24,.28,.3,0,.85),a(-30,-20,-2),a(30,20,2),28),a(0,0,2),a(2,-3,-2)),
   part("central",shape(GeometryTypedPlan070.Form.CYLINDER,a(8,9,9),a(.6,.43,.22,.1,.75),a(-9,-9,-4),a(9,9,4),26),a(0,0,8),a(-1,1,-4)),
   part("left",shape(GeometryTypedPlan070.Form.BOX,a(8,10,8),a(.3,.4,.5,.1,.6),a(-4,-5,-4),a(4,5,4),26),a(-20,0,8),a(1,1,-4))),
   Arrays.asList(contact("deck","central",a(-5,-4,4),a(5,-4,4),a(0,5,4)),contact("deck","left",a(-22,-3,4),a(-18,-3,4),a(-20,3,4))));
 }
 static GeometryCompoundEdit072.Change change(boolean bad)throws Exception{
  Map<String,double[]> mats=new LinkedHashMap<>();mats.put("left",a(48,53,60,90,35));
  Map<String,GeometryTypedPlan070> rep=new LinkedHashMap<>();rep.put("central",shape(GeometryTypedPlan070.Form.BOX,a(16,16,8),a(.48,.53,.6,.9,.35),a(-8,-8,-4),a(8,8,4),26));
  return new GeometryCompoundEdit072.Change(mats,rep,Arrays.asList(part("right",shape(GeometryTypedPlan070.Form.BOX,a(8,10,8),a(.48,.53,.6,.9,.35),a(-4,-5,-4),a(4,5,4),26),a(20,0,8),a(1,1,-4))),Arrays.asList(bad?contact("deck","right",a(0,0,4),a(1,0,4),a(0,1,4)):contact("deck","right",a(18,-3,4),a(22,-3,4),a(20,3,4))));
 }
 static byte[] actual(GeometryAssemblyWork071.PartWork q,String node,String script)throws Exception{
  ProcessBuilder pb=new ProcessBuilder(node,"--max-old-space-size=96",script,"--binary");pb.redirectError(ProcessBuilder.Redirect.INHERIT);pb.environment().keySet().removeIf(k->k.toUpperCase(Locale.ROOT).startsWith("NODE_")||k.toUpperCase(Locale.ROOT).startsWith("NPM_"));
  Process c=pb.start();try{try(OutputStream o=c.getOutputStream()){o.write(q.source.getBytes(java.nio.charset.StandardCharsets.UTF_8));}byte[] b=c.getInputStream().readNBytes(480129);yes(c.waitFor(12,java.util.concurrent.TimeUnit.SECONDS)&&c.exitValue()==0&&b.length<=480128);return b;}finally{if(c.isAlive())c.destroyForcibly();}
 }
 static GeometryAssemblyWork071.Verified complete(GeometryAssemblyWork071 w,String node,String script,List<String> names)throws Exception{
  GeometryAssemblyWork071.PartWork p;while((p=w.next())!=null){byte[] r=actual(p,node,script);yes(p.verify(r));w.accept(p,r);names.add(p.name);}return w.build();
 }
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);String node=args[1],script=args[2],scope="a".repeat(64),other="b".repeat(64);
  byte[] key=new byte[32];long[] now={1000};GeometryReviewState070 s=new GeometryReviewState070(true,key,()->now[0]);List<String> names=new ArrayList<>();
  GeometryReviewState070.Draft initial=s.offerAssembly(source(),scope,true);GeometryAssemblyWork071 w0=s.selectAssembly(initial.token,scope,true,true);GeometryReviewState070.Review initialReview=s.finishAssembly(w0,complete(w0,node,script,names),scope);GeometryReviewState070.Review old=s.openCompound(initialReview.token,scope,true);yes(!old.token.equals(initialReview.token)&&old.sha.equals(initialReview.sha));now[0]+=90000;yes(s.openCompound(old.token,scope,true).token.equals(old.token));hold("rotated source token",()->s.openCompound(initialReview.token,scope,true));byte[] original=old.previewGlb();Files.write(d.resolve("java-source.glb"),original);yes(names.equals(Arrays.asList("deck","central","left")));
  hold("foreign source",()->s.offerCompound("f".repeat(64),scope,change(false),true));
  GeometryReviewState070.Draft bad=s.offerCompound(old.token,scope,change(true),true);GeometryAssemblyWork071 wb=s.selectAssembly(bad.token,scope,true,true);
  hold("actual missed contact",()->complete(wb,node,script,new ArrayList<>()));s.discard(wb.token,scope,true);yes(Arrays.equals(s.retainedAssembly(scope).previewGlb(),original));
  GeometryReviewState070.Draft first=s.offerCompound(old.token,scope,change(false),true),second=s.offerCompound(old.token,scope,change(false),true);
  hold("stale draft",()->s.selectAssembly(first.token,scope,true,true));hold("source export pending",()->s.beginExport(old.token,old.sha,scope,true));
  GeometryAssemblyWork071 w=s.selectAssembly(second.token,scope,true,true);names.clear();GeometryAssemblyWork071.Verified v=complete(w,node,script,names);yes(names.equals(Arrays.asList("central","left","right")));s.verifyAssemblyEdit(w,v,scope);GeometryReviewState070.Review candidate=s.finishAssembly(w,v,scope);
  hold("candidate export before keep",()->s.beginExport(candidate.token,candidate.sha,scope,true));hold("foreign keep",()->s.keepCompound("f".repeat(64),scope,true));hold("unapproved keep",()->s.keepCompound(candidate.token,scope,false));yes(s.compoundReview(candidate,scope));
  s.discard(candidate.token,scope,true);yes(Arrays.equals(s.retainedAssembly(scope).previewGlb(),original));
  GeometryReviewState070.Draft third=s.offerCompound(old.token,scope,change(false),true);GeometryAssemblyWork071 work=s.selectAssembly(third.token,scope,true,true);names.clear();GeometryAssemblyWork071.Verified result=complete(work,node,script,names);s.verifyAssemblyEdit(work,result,scope);GeometryReviewState070.Review next=s.finishAssembly(work,result,scope);
  GeometryReviewState070.Review kept=s.keepCompound(next.token,scope,true);yes(Arrays.equals(kept.previewGlb(),next.previewGlb())&&s.assemblyParts(kept,scope).size()==4);hold("retired old",()->s.beginExport(old.token,old.sha,scope,true));
  String ticket=s.beginExport(kept.token,kept.sha,scope,true);byte[] raw=s.consumeExport(ticket,scope,true);yes(Arrays.equals(raw,kept.previewGlb()));hold("duplicate export",()->s.consumeExport(ticket,scope,true));Files.write(d.resolve("java-edited.glb"),raw);
  System.out.println("PASS JVM actual compound replacement + material + append, unchanged receipt, actual failed contact rollback, exact ownership/keep/export "+old.sha+" -> "+kept.sha+" reused deck; no ART/device claim");
 }
}
