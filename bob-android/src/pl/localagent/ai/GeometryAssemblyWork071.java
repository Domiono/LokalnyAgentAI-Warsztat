package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Exact owner work; one part at a time; no writer or WebView/Android dependency. */
final class GeometryAssemblyWork071{
 static void need(boolean b)throws Exception{GeometryReviewState070.need(b);}
 static final class PartWork{
  private final GeometryAssemblyWork071 owner;final String name,source,sourceSha;private final GeometryReceiptBridge070 bridge;
  private String checked;private boolean finished;
  PartWork(GeometryAssemblyWork071 w,GeometryAssemblyTyped071.Component c,byte[] source)throws Exception{
   owner=w;name=c.name;this.source=new String(source,StandardCharsets.UTF_8);sourceSha=GeometryReviewState070.sha(source);bridge=c.shape.bridge();
  }
  boolean verify(byte[] bytes)throws Exception{
   synchronized(owner){need(owner.current==this&&!owner.cancelled&&!finished);}
   need(bridge.verify(bytes));String hash=GeometryReviewState070.sha(bytes);
   synchronized(owner){need(owner.current==this&&!owner.cancelled&&!finished);checked=hash;return true;}
  }
  void cancel(){bridge.cancel();}
 }
 static final class Verified{
  private final GeometryAssemblyWork071 owner;private final byte[] glb;private final String sha;
  private Verified(GeometryAssemblyWork071 o,byte[] b)throws Exception{owner=o;glb=b.clone();sha=GeometryReviewState070.sha(glb);}
  byte[] bytes(GeometryAssemblyWork071 w)throws Exception{need(owner==w&&sha.equals(GeometryReviewState070.sha(glb)));return glb.clone();}
 }
 static final class Saved{
  private final GeometryAssemblyTyped071 plan;private final Map<String,byte[]> sources,receipts;
  private Saved(GeometryAssemblyTyped071 p,Map<String,byte[]> s,Map<String,byte[]> r){plan=p;sources=cloneMap(s);receipts=cloneMap(r);}
  GeometryAssemblyTyped071 revised(String name,double[] m,double[] pivot)throws Exception{return plan.revise(name,m,pivot);}
 }
 final long epoch;final String token;private final GeometryAssemblyTyped071 plan;private final Map<String,byte[]> sources;
 private final Map<String,byte[]> receipts=new LinkedHashMap<>();private boolean cancelled,built;private PartWork current;
 private final String planSha;
 GeometryAssemblyWork071(long e,String t,GeometryAssemblyTyped071 p,Saved prior)throws Exception{
  epoch=e;token=t;plan=p;sources=p.sources();planSha=GeometryReviewState070.sha(p.plan());
  if(prior!=null)for(String name:sources.keySet())if(Arrays.equals(sources.get(name),prior.sources.get(name))&&prior.receipts.containsKey(name))receipts.put(name,prior.receipts.get(name).clone());
 }
 private static Map<String,byte[]> cloneMap(Map<String,byte[]> m){Map<String,byte[]> out=new LinkedHashMap<>();for(Map.Entry<String,byte[]> e:m.entrySet())out.put(e.getKey(),e.getValue().clone());return out;}
 synchronized PartWork next()throws Exception{
  need(!cancelled&&!built&&current==null);
  for(GeometryAssemblyTyped071.Component c:plan.parts())if(!receipts.containsKey(c.name)){current=new PartWork(this,c,sources.get(c.name));return current;}
  return null;
 }
 synchronized void accept(PartWork p,byte[] exact)throws Exception{
  need(!cancelled&&p!=null&&p==current&&!p.finished&&p.checked!=null&&exact!=null&&exact.length>=128&&exact.length<=480128&&p.checked.equals(GeometryReviewState070.sha(exact)));
  p.bridge.consume(exact);p.finished=true;receipts.put(p.name,exact.clone());current=null;
 }
 Verified build()throws Exception{
  Map<String,byte[]> copy;
  synchronized(this){need(!cancelled&&!built&&current==null&&receipts.keySet().equals(sources.keySet()));built=true;copy=cloneMap(receipts);}
  byte[] glb=plan.finish(planSha,copy);
  synchronized(this){need(!cancelled&&built);return new Verified(this,glb);}
 }
 synchronized Saved saved(Verified v)throws Exception{need(!cancelled&&built&&v!=null&&v.owner==this);return new Saved(plan,sources,receipts);}
 synchronized void cancel(){cancelled=true;if(current!=null)current.cancel();current=null;receipts.clear();}
}
