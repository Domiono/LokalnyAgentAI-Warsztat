package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
final class GeometryUiProbes070 {
 static double[] a(double... x){return x;}
 static GeometryTypedPlan070 plan(String name)throws Exception{
  boolean bored=name.equals("bored-box");
  GeometryTypedPlan070.Part base=new GeometryTypedPlan070.Part(GeometryTypedPlan070.Form.BOX,GeometryTypedPlan070.Op.BASE,a(40,40,40),a(0,0,0));
  GeometryTypedPlan070.Part next=bored?
   new GeometryTypedPlan070.Part(GeometryTypedPlan070.Form.CYLINDER,GeometryTypedPlan070.Op.DIFFERENCE,a(50,7,7),a(0,0,0)):
   new GeometryTypedPlan070.Part(GeometryTypedPlan070.Form.SPHERE,GeometryTypedPlan070.Op.UNION,a(12,0,0),a(18,0,0));
  return new GeometryTypedPlan070(Arrays.asList(base,next),a(.37,.52,.63,.12,.70),a(-20,-20,-20),a(bored?20:30,20,20),bored?1:0,Arrays.asList(new GeometryTypedPlan070.Check(0,0,50,bored,bored?0:30)));
 }
 public static void main(String[] args)throws Exception{
  Path engine=Paths.get(args[0]),out=Paths.get(args[1]);Files.createDirectories(out);
  for(String name:Arrays.asList("bored-box","offset-ball")){
   GeometryTypedPlan070 p=plan(name);Process child=new ProcessBuilder(args[2],engine.toString(),"--binary").start();
   byte[] receipt;try{try(java.io.OutputStream o=child.getOutputStream()){o.write(p.source());}try(java.io.InputStream i=child.getInputStream()){receipt=i.readAllBytes();}if(!child.waitFor(12,java.util.concurrent.TimeUnit.SECONDS)||child.exitValue()!=0)throw new java.io.IOException("held");}finally{if(child.isAlive())child.destroyForcibly();}
   String scope="a".repeat(64);byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);GeometryReviewState070 s=new GeometryReviewState070(true,key,()->1L);
   GeometryReviewState070.Draft d=s.offer(p,scope,true);GeometryReviewState070.Work w=s.select(d.token,scope,true,true);if(!w.verify(receipt))throw new AssertionError("verify");GeometryReviewState070.Review r=s.finish(w,receipt,scope);String t=s.beginExport(r.token,r.sha,scope,true);byte[] raw=s.consumeExport(t,scope,true);Files.write(out.resolve(name+".glb"),raw);
   System.out.println(name+" "+r.sha+" source="+GeometryReviewState070.sha(p.source()));
  }
 }
}
