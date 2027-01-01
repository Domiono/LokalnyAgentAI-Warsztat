package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
import java.io.*;
public final class TestGeometryAssemblyOwnership071{
 static void yes(boolean b){if(!b)throw new AssertionError();}
 interface Try{void run()throws Exception;}
 static void hold(String label,Try t)throws Exception{try{t.run();throw new AssertionError("accepted "+label);}catch(IOException|IllegalArgumentException e){System.out.println("HOLD "+label);}}
 static double[] a(double... x){return x;}
 static GeometryTypedPlan070.Part part(GeometryTypedPlan070.Form f,GeometryTypedPlan070.Op op,double[] d)throws Exception{return new GeometryTypedPlan070.Part(f,op,d,a(0,0,0));}
 static GeometryTypedPlan070 plan(List<GeometryTypedPlan070.Part> p,double[] m,double[] lo,double[] hi,int holes,GeometryTypedPlan070.Check... r)throws Exception{return new GeometryTypedPlan070(p,m,lo,hi,holes,Arrays.asList(r));}
 static GeometryAssemblyTyped071 fresh()throws Exception{
  GeometryTypedPlan070 base=plan(Arrays.asList(part(GeometryTypedPlan070.Form.BOX,GeometryTypedPlan070.Op.BASE,a(30,22,4))),a(.17,.31,.52,.1,.7),a(-15,-11,-2),a(15,11,2),0,new GeometryTypedPlan070.Check(0,0,20,false,18));
  GeometryTypedPlan070 cap=plan(Arrays.asList(part(GeometryTypedPlan070.Form.BOX,GeometryTypedPlan070.Op.BASE,a(22,16,12)),part(GeometryTypedPlan070.Form.CYLINDER,GeometryTypedPlan070.Op.DIFFERENCE,a(16,4,4))),a(.6,.65,.7,.8,.25),a(-11,-8,-6),a(11,8,6),1,new GeometryTypedPlan070.Check(0,0,20,true,0),new GeometryTypedPlan070.Check(8,0,20,false,14));
  return new GeometryAssemblyTyped071(Arrays.asList(new GeometryAssemblyTyped071.Component("pedestal",base,a(0,0,2),a(0,0,-2)),new GeometryAssemblyTyped071.Component("bored_cap",cap,a(0,0,10),a(0,0,-6))),Arrays.asList(new GeometryAssemblyTyped071.Contact("pedestal","bored_cap",new double[][]{a(-8,0,4),a(8,0,4),a(0,6,4)})));
 }
 static byte[] actual(GeometryAssemblyWork071.PartWork q,String node,String script)throws Exception{
  ProcessBuilder pb=new ProcessBuilder(node,"--max-old-space-size=96",script,"--binary");pb.redirectError(ProcessBuilder.Redirect.INHERIT);pb.environment().keySet().removeIf(k->k.toUpperCase(Locale.ROOT).startsWith("NODE_")||k.toUpperCase(Locale.ROOT).startsWith("NPM_"));
  Process c=pb.start();try{try(OutputStream o=c.getOutputStream()){o.write(q.source.getBytes(java.nio.charset.StandardCharsets.UTF_8));}byte[] b=c.getInputStream().readNBytes(480129);yes(c.waitFor(12,java.util.concurrent.TimeUnit.SECONDS)&&c.exitValue()==0&&b.length<=480128);return b;}finally{if(c.isAlive())c.destroyForcibly();}
 }
 static GeometryAssemblyWork071.Verified complete(GeometryAssemblyWork071 w,String node,String script,List<String> names)throws Exception{
  GeometryAssemblyWork071.PartWork p;while((p=w.next())!=null){final GeometryAssemblyWork071.PartWork q=p;hold("parallel/duplicate part",()->w.next());byte[] r=actual(q,node,script);yes(q.verify(r));w.accept(q,r);hold("duplicate receipt callback",()->w.accept(q,r));names.add(q.name);}
  return w.build();
 }
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);String node=args[1],script=args[2],scope="a".repeat(64),other="b".repeat(64);
  byte[] key=new byte[32];long[] now={1000};GeometryReviewState070 s=new GeometryReviewState070(true,key,()->now[0]);
  GeometryAssemblyTyped071 original=fresh();
  GeometryReviewState070.Draft d0=s.offerAssembly(original,scope,true);
  hold("foreign stale select",()->s.selectAssembly("f".repeat(64),scope,true,true));yes(s.pending(scope));
  GeometryAssemblyWork071 cancelled=s.selectAssembly(d0.token,scope,true,true);GeometryAssemblyWork071.PartWork late=cancelled.next();byte[] lateBytes=actual(late,node,script);s.cancel();
  hold("late canceled part verifier",()->late.verify(lateBytes));hold("late canceled accept",()->cancelled.accept(late,lateBytes));yes(!s.pending(scope));
  GeometryReviewState070.Draft d1=s.offerAssembly(original,scope,true);GeometryAssemblyWork071 w=s.selectAssembly(d1.token,scope,true,true);List<String> names=new ArrayList<>();
  GeometryAssemblyWork071.Verified full=complete(w,node,script,names);yes(names.equals(Arrays.asList("pedestal","bored_cap")));
  GeometryReviewState070.Review r=s.finishAssembly(w,full,scope);Files.write(d.resolve("bored_pedestal.glb"),r.previewGlb());
  yes(s.assemblyParts(r,scope).size()==2);
  hold("old work finish",()->s.finishAssembly(w,full,scope));yes(s.pending(scope));
  hold("foreign revision",()->s.reviseAssembly(r.token,scope,"missing",a(90,40,20,0,50),a(1,1,0),true));yes(s.pending(scope));
  hold("stale revision",()->s.reviseAssembly(d0.token,scope,"bored_cap",a(90,40,20,0,50),a(1,1,0),true));yes(s.pending(scope));
  GeometryReviewState070.Draft d2=s.reviseAssembly(r.token,scope,"bored_cap",a(90,40,20,0,50),a(1,1,0),true);
  hold("old review export cannot erase revision",()->s.beginExport(r.token,r.sha,scope,true));yes(s.pending(scope));
  GeometryAssemblyWork071 w2=s.selectAssembly(d2.token,scope,true,true);names.clear();GeometryAssemblyWork071.Verified second=complete(w2,node,script,names);yes(names.equals(Arrays.asList("bored_cap")));
  hold("foreign assembled result",()->s.finishAssembly(w,second,scope));yes(s.pending(scope));
  GeometryReviewState070.Review r2=s.finishAssembly(w2,second,scope);Files.write(d.resolve("bored_pedestal_revision.glb"),r2.previewGlb());
  GeometryReviewState070.Draft d3=s.reviseAssembly(r2.token,scope,"bored_cap",null,a(2,1,-1),true);GeometryAssemblyWork071 w3=s.selectAssembly(d3.token,scope,true,true);names.clear();
  GeometryAssemblyWork071.Verified third=complete(w3,node,script,names);yes(names.isEmpty());
  GeometryReviewState070.Review r3=s.finishAssembly(w3,third,scope);Files.write(d.resolve("bored_pedestal_pivot.glb"),r3.previewGlb());
  String ticket=s.beginExport(r3.token,r3.sha,scope,true);GeometrySafTickets070 picker=new GeometrySafTickets070();int code=picker.issue(ticket);
  yes(picker.take(code+1)==null&&picker.pending());String once=picker.take(code);yes(ticket.equals(once)&&picker.take(code)==null);
  byte[] glb=s.consumeExport(once,scope,true);yes(Arrays.equals(glb,r3.previewGlb()));hold("duplicate SAF export",()->s.consumeExport(once,scope,true));
  GeometryReviewState070.Draft d4=s.offerAssembly(original,scope,true);hold("wrong current scope",()->s.selectAssembly(d4.token,other,true,true));yes(!s.pending(scope));
  GeometryReviewState070.Draft d5=s.offerAssembly(original,scope,true);GeometryAssemblyWork071 stale=s.selectAssembly(d5.token,scope,true,true);now[0]+=76000;yes(!s.assemblyAlive(stale,scope));s.cancel();
  System.out.println("PASS JVM actual assembly owner/receipt sequential, cancellation/late callback, foreign scope, stale/SAF duplicates, material revision computes only cap, pivot-only no compute. GLBs "+r.sha+" "+r2.sha+" "+r3.sha);
 }
}
