package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
/** Host-reviewed semantic constraints on actual binary WASM receipt; portable verifier. */
final class GeometryReceiptBridge070 {
 static final class Ray {
  final double[] origin;final int axis,sign;final boolean clear;final double low,high;
  Ray(double[] o,int a,int s,boolean c,double lo,double hi)throws Exception{
   need(o!=null&&o.length==3&&a>=0&&a<3&&(s==1||s==-1));for(double v:o)need(Double.isFinite(v)&&Math.abs(v)<=15);
   need(c||Double.isFinite(lo)&&Double.isFinite(hi)&&lo>0&&hi>=lo&&hi<=30);
   origin=o.clone();axis=a;sign=s;clear=c;low=lo;high=hi;
  }
 }
 private final byte[] source;private final double[] material,lo,hi;private final int genus;private final double volMin,volMax;private final Ray[] rays;
 private byte[] ready;private String receiptSha;private long generation;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Geometry held");}
 GeometryReceiptBridge070(byte[] source,double[] material,double[] lo,double[] hi,int genus,double volMin,double volMax,Ray[] rays)throws Exception{
  need(source!=null&&source.length>0&&source.length<=16384&&material!=null&&material.length==5&&lo!=null&&hi!=null&&lo.length==3&&hi.length==3&&genus>=0&&genus<=20&&Double.isFinite(volMin)&&Double.isFinite(volMax)&&volMin>0&&volMax>volMin&&rays!=null&&rays.length>=1&&rays.length<=8);
  for(double v:material)need(Double.isFinite(v)&&v>=0&&v<=1);
  for(int i=0;i<3;i++)need(Double.isFinite(lo[i])&&Double.isFinite(hi[i])&&lo[i]>=-15&&hi[i]<=15&&lo[i]<hi[i]);
  this.source=source.clone();this.material=material.clone();this.lo=lo.clone();this.hi=hi.clone();this.genus=genus;this.volMin=volMin;this.volMax=volMax;this.rays=new Ray[rays.length];for(int i=0;i<rays.length;i++){Ray r=rays[i];need(r!=null);this.rays[i]=new Ray(r.origin,r.axis,r.sign,r.clear,r.low,r.high);}
 }
 private static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 private static double[] sub(double[] a,double[] b){return new double[]{a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
 private static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 private static double[] point(float[] p,int i){return new double[]{p[3*i],p[3*i+1],p[3*i+2]};}
 static double nearest(GeometryHost070.Result r,Ray ray){
  double[] d=new double[3];d[ray.axis]=ray.sign;double nearest=Double.POSITIVE_INFINITY;
  for(int i=0;i<r.t.length;i+=3){
   double[] a=point(r.p,r.t[i]),b=point(r.p,r.t[i+1]),c=point(r.p,r.t[i+2]),u=sub(b,a),v=sub(c,a),q=cross(d,v);double det=dot(u,q);
   if(Math.abs(det)<1e-12)continue;double[] t=sub(ray.origin,a);double x=dot(t,q)/det;if(x< -1e-8||x>1+1e-8)continue;
   double[] s=cross(t,u);double y=dot(d,s)/det;if(y< -1e-8||x+y>1+1e-8)continue;double dist=dot(v,s)/det;if(dist>1e-8&&dist<nearest)nearest=dist;
  }return nearest;
 }
 boolean verify(byte[] receipt)throws Exception{
  final long ticket;synchronized(this){ready=null;receiptSha=null;ticket=++generation;}need(receipt!=null&&receipt.length>=128&&receipt.length<=480128);
  byte[] snapshot=receipt.clone();GeometryHost070.Result r=GeometryHost070.verify(source,snapshot,material);
  need(r.genus==genus&&r.vol>=volMin&&r.vol<=volMax);
  for(int i=0;i<3;i++)need(Math.abs(r.lo[i]-lo[i])<=1e-5&&Math.abs(r.hi[i]-hi[i])<=1e-5);
  for(Ray ray:rays){double d=nearest(r,ray);need(ray.clear?Double.isInfinite(d):Double.isFinite(d)&&d>=ray.low&&d<=ray.high);}
  byte[] glb=GeometryHost070.glb(r);need(glb.length<=6*1024*1024);String hash=GeometryHost070.hex(GeometryHost070.hash(snapshot));synchronized(this){need(generation==ticket);ready=glb;receiptSha=hash;}return true;
 }
 synchronized byte[] consume(byte[] exactReceipt)throws Exception{
  byte[] out=ready;String hash=receiptSha;generation++;ready=null;receiptSha=null;
  need(out!=null&&exactReceipt!=null&&hash.equals(GeometryHost070.hex(GeometryHost070.hash(exactReceipt))));
  return out;
 }
 synchronized void cancel(){generation++;ready=null;receiptSha=null;}
}
