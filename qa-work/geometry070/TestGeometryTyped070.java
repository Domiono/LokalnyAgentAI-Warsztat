package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.util.*;
final class TestGeometryTyped070 {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final double[] MAT={.37,.52,.63,.12,.7};static double[] a(double x,double y,double z){return new double[]{x,y,z};}
 static GeometryTypedPlan070.Part part(GeometryTypedPlan070.Form f,GeometryTypedPlan070.Op op,double[] d,double[] c)throws Exception{return new GeometryTypedPlan070.Part(f,op,d,c);}
 static GeometryTypedPlan070.Part cyl(GeometryTypedPlan070.Op op,double h,double lo,double hi,double x,double z)throws Exception{return part(GeometryTypedPlan070.Form.CYLINDER,op,a(h,lo,hi),a(x,0,z));}
 static GeometryTypedPlan070.Part sphere(GeometryTypedPlan070.Op op,double r,double x)throws Exception{return part(GeometryTypedPlan070.Form.SPHERE,op,a(r,0,0),a(x,0,0));}
 static GeometryTypedPlan070.Check ray(double x,boolean clear,double d)throws Exception{return new GeometryTypedPlan070.Check(x,0,40,clear,d);}
 static GeometryTypedPlan070 plan(String name)throws Exception{
  boolean after=name.endsWith("after");
  if(name.startsWith("ring"))return new GeometryTypedPlan070(Arrays.asList(cyl(GeometryTypedPlan070.Op.BASE,12,20,20,0,0),cyl(GeometryTypedPlan070.Op.DIFFERENCE,25,3,3,-8,0),cyl(GeometryTypedPlan070.Op.DIFFERENCE,25,after?5:3,after?5:3,8,0)),MAT,a(-20,-20,-6),a(20,20,6),2,Arrays.asList(ray(-8,true,0),ray(8,true,0),ray(12,after,34)));
  if(name.startsWith("cup"))return new GeometryTypedPlan070(Arrays.asList(cyl(GeometryTypedPlan070.Op.BASE,30,12,18,0,0),cyl(GeometryTypedPlan070.Op.DIFFERENCE,28,8.5,14,0,after?4:2.5)),MAT,a(-18,-18,-15),a(18,18,15),0,Arrays.asList(ray(0,false,after?50:51.5)));
  double[] mat=MAT.clone();if(after)mat[4]=.4;
  return new GeometryTypedPlan070(Arrays.asList(sphere(GeometryTypedPlan070.Op.BASE,15,0),sphere(GeometryTypedPlan070.Op.UNION,12,after?12:18)),mat,a(-15,-15,-15),a(after?24:30,15,15),0,after?Arrays.asList(ray(0,false,25),ray(28,true,0)):Arrays.asList(ray(0,false,25)));
 }
 static byte[] node(Path base,GeometryTypedPlan070 p)throws Exception{
  Process q=new ProcessBuilder("node",base.resolve("reference/geometry/geometry.mjs").toString(),"--binary").redirectError(ProcessBuilder.Redirect.DISCARD).start();
  try{try(OutputStream o=q.getOutputStream()){o.write(p.source());}byte[] out;try(InputStream i=q.getInputStream()){out=i.readAllBytes();}if(!q.waitFor(12,java.util.concurrent.TimeUnit.SECONDS)||q.exitValue()!=0)throw new IOException("Node held");return out;}finally{if(q.isAlive())q.destroyForcibly();}
 }
 interface Throwing{void run()throws Exception;}
 static void held(Throwing t)throws Exception{boolean held=false;try{t.run();}catch(Exception e){held=true;}need(held,"expected held");}
 public static void main(String[] args)throws Exception{
  Path base=Paths.get(args[0]);String scope="a".repeat(64),stale="b".repeat(64);byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);long[] tick={1};
  GeometryReviewState070 s=new GeometryReviewState070(true,key,()->tick[0]),off=new GeometryReviewState070(false,key,()->tick[0]);
  String[] names={"ring-before","ring-after","cup-before","cup-after","joined-before","joined-after"};
  String[] receiptHashes={"2ed57527b776d4c7f567beeba1dffb857c1c498992b13994bbb82ce87db57a9e","5e8346427ecfea0d57002b66e26dba10ba337482d02f06b2ac42e6c6793038f5","540a33f3817d617201cccec173b57abfc931ef52d5b9e5e76b1434155425f476","a4677c0fe5407a0783ded32eb9e248ba9a59770f506cc22704dfad8d04dfe3ff","0bffcd667fde3b0b69e2609799ce04eebafb26f8304de15a48c85bc7af241426","1f24b9916de22711719eaa62f126bd2d3d8100119748996859f60f43f7d38d8c"};
  String[] glbHashes={"744817272e2a6e569e1ff78f65ce253fd64ea212445a977db07d2728e202a4e9","59c3743a0364d7aaaa993fb7da033621a02753ad5598300c5e37c57906b39cec","e2af5e02b8012d4c6c5b761e2afb09330af21e8bab026ff2aa589ddccfc14203","f6e5f39c56d302fa287ab6733cc635c7ae18512e5c3d00cae12e96d71d05f03e","0f384059aca6881951152f544c5387c8924e9564f03167607a8cffdf9cc9d6c2","71c1207a5945a915e033f4e0a2dbc640b1a511c00fc80cc5b9cdce436435321d"};
  for(int j=0;j<names.length;j++){
   String name=names[j];GeometryTypedPlan070 p=plan(name);need(Arrays.equals(p.source(),Files.readAllBytes(base.resolve("reference/geometry-native/"+name+".json"))),"exact form source "+name);
   held(()->off.offer(p,scope,true));held(()->s.offer(p,scope,false));
   GeometryReviewState070.Draft d=s.offer(p,scope,true);held(()->s.select(d.token,stale,true,true));
   GeometryReviewState070.Draft polluted=s.offer(p,scope,true);held(()->s.select(polluted.token,scope,true,false));
   GeometryReviewState070.Draft good=s.offer(p,scope,true);GeometryReviewState070.Work work=s.select(good.token,scope,true,true);
   byte[] receipt=node(base,p);need(GeometryReviewState070.sha(receipt).equals(receiptHashes[j]),"Node exact receipt");
   need(work.verify(receipt),"independent geometry");
   GeometryReviewState070.Review review=s.finish(work,receipt,scope);need(review.sha.equals(glbHashes[j]),"JVM exact GLB");
   byte[] copy=review.previewGlb();copy[0]=0;need(GeometryReviewState070.sha(review.previewGlb()).equals(review.sha),"immutable preview");
   String ticket=s.beginExport(review.token,review.sha,scope,true);byte[] exported=s.consumeExport(ticket,scope,true);need(GeometryReviewState070.sha(exported).equals(review.sha),"exact export");
   held(()->s.consumeExport(ticket,scope,true));
   GeometryReviewState070.Draft late=s.offer(p,scope,true);GeometryReviewState070.Work w=s.select(late.token,scope,true,true);need(w.verify(receipt),"real receipt");s.cancel();held(()->s.finish(w,receipt,scope));
   GeometryReviewState070.Draft old=s.offer(p,scope,true);GeometryReviewState070.Work w2=s.select(old.token,scope,true,true);need(w2.verify(receipt),"real receipt");GeometryReviewState070.Review r2=s.finish(w2,receipt,scope);String t2=s.beginExport(r2.token,r2.sha,scope,true);held(()->s.consumeExport(t2,stale,true));held(()->s.consumeExport(t2,scope,true));
   System.out.println("EXACT typed-form source, Node receipt, Java GLB and one-use export "+name+" "+review.sha+"; disabled/stale/active/duplicate/cancel held");
  }
  GeometryTypedPlan070 p=plan("ring-before");GeometryReviewState070.Draft d=s.offer(p,scope,true);tick[0]+=30001;held(()->s.select(d.token,scope,true,true));
  held(()->new GeometryTypedPlan070.Part(GeometryTypedPlan070.Form.SPHERE,GeometryTypedPlan070.Op.BASE,a(Double.NaN,0,0),a(0,0,0)));
  System.out.println("Expired review, nonfinite form held; no project writes.");
 }
}
