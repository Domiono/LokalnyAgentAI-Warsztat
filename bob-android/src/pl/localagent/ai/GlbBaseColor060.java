package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import org.json.*;

final class GlbBaseColor060{
 static final String BAD="Nie przygotowałem kolorowego podglądu. Wymagam statycznego GLB z prostymi materiałami OPAQUE i osadzonym PNG RGB/RGBA 8-bit, UV0 float, bez przekształceń tekstury oraz kompresji.";
 static final long CAP=8L*1024*1024;
 static double linear(double x){return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4);}
 static final double[] LUT=new double[256];static{for(int j=0;j<256;j++)LUT[j]=linear(j/255.);}
 static int encode(double x){x=Math.min(1,Math.max(0,x));double s=x<=.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-.055;return (int)Math.floor(255*s+.5);}
 static double wrap(double x,int mode){if(mode==33071)return Math.min(1,Math.max(0,x));if(mode==10497)return x-Math.floor(x);x=x-2*Math.floor(x/2);return x<=1?x:2-x;}
 static final class Material{final double[] factor;final PngAlpha056.Decoded tex;final int ws,wt;Material(double[] f,PngAlpha056.Decoded t,int s,int w){factor=f;tex=t;ws=s;wt=w;}}
 static final class Face{final Material m;final double[][] uv;Face(Material v,double[][] u){m=v;uv=u;}}
 final JSONObject doc;final FileChannel ch;final long base,bs;long total,uvtotal;
 final Map<Integer,PngAlpha056.Decoded> textures=new HashMap<>();final Map<Integer,Material> materials=new HashMap<>();
 GlbBaseColor060(JSONObject doc,FileChannel ch,long base,long bs){this.doc=doc;this.ch=ch;this.base=base;this.bs=bs;}
 JSONObject get(String name,Object index)throws Exception{JSONObject row=doc.getJSONArray(name).getJSONObject(GlbScene060.idx(index));if(GlbScene060.ext(row))throw new IOException(BAD);return row;}
 ByteBuffer block(JSONObject view,long offset,long span)throws Exception{long vo=GlbScene060.field(view,"byteOffset",0),vl=GlbScene060.integer(view.get("byteLength"));if(GlbScene060.integer(view.get("buffer"))!=0||vo+vl>bs||offset+span>vl||span>CAP)throw new IOException(BAD);return GlbScene060.read(ch,base+vo+offset,(int)span);}
 Material material(JSONObject p)throws Exception{
  if(!p.has("material"))return new Material(new double[]{1,1,1},null,10497,10497);
  int i=GlbScene060.idx(p.get("material"));if(materials.containsKey(i))return materials.get(i);
  JSONObject m=get("materials",i);if(!"OPAQUE".equals(m.optString("alphaMode","OPAQUE")))throw new IOException(BAD);
  JSONObject bc=m.has("pbrMetallicRoughness")?m.getJSONObject("pbrMetallicRoughness"):new JSONObject();if(GlbScene060.ext(bc))throw new IOException(BAD);
  double[] factor=GlbScene060.vec(bc,"baseColorFactor",new double[]{1,1,1,1});for(double x:factor)if(x<0||x>1)throw new IOException(BAD);
  PngAlpha056.Decoded texture=null;int ws=10497,wt=10497;
  if(bc.has("baseColorTexture")){
   JSONObject info=bc.getJSONObject("baseColorTexture");if(GlbScene060.field(info,"texCoord",0)!=0||GlbScene060.ext(info))throw new IOException(BAD);
   JSONObject t=get("textures",info.get("index"));int src=GlbScene060.idx(t.get("source"));
   if(t.has("sampler")){JSONObject s=get("samplers",t.get("sampler"));ws=(int)GlbScene060.field(s,"wrapS",10497);wt=(int)GlbScene060.field(s,"wrapT",10497);}
   if(!Arrays.asList(33071,10497,33648).contains(ws)||!Arrays.asList(33071,10497,33648).contains(wt))throw new IOException(BAD);
   if(!textures.containsKey(src)){
    if(textures.size()>=8)throw new IOException(BAD);JSONObject img=get("images",src);if(!"image/png".equals(img.optString("mimeType"))||img.has("uri"))throw new IOException(BAD);
    JSONObject v=get("bufferViews",img.get("bufferView"));long n=GlbScene060.integer(v.get("byteLength"));if(n<33||n>4*1024*1024||total+n>CAP||v.has("byteStride"))throw new IOException(BAD);
    byte[] data=new byte[(int)n];block(v,0,n).get(data);PngAlpha056.Decoded d=PngAlpha056.decode(data);
    if((d.ch!=3&&d.ch!=4)||total+n+d.pixels.length>CAP)throw new IOException(BAD);
    total+=n+d.pixels.length;textures.put(src,d);
   }texture=textures.get(src);
  }
  Material result=new Material(factor,texture,ws,wt);materials.put(i,result);return result;
 }
 void add(JSONObject p,int count,int[] ordered,List<Face> out)throws Exception{
  JSONObject attrs=p.getJSONObject("attributes");if(attrs.has("COLOR_0"))throw new IOException(BAD);Material m=material(p);Map<Integer,double[]> uv=null;
  if(m.tex!=null){
   JSONObject a=get("accessors",attrs.get("TEXCOORD_0"));
   if(GlbScene060.integer(a.get("componentType"))!=5126||!"VEC2".equals(a.optString("type"))||a.optBoolean("normalized",false)||a.has("sparse")||GlbScene060.integer(a.get("count"))!=count)throw new IOException(BAD);
   JSONObject v=get("bufferViews",a.get("bufferView"));long offset=GlbScene060.field(a,"byteOffset",0),stride=GlbScene060.field(v,"byteStride",8),span=(count-1)*stride+8;
   if(offset%4!=0||stride<8||stride>252||stride%4!=0||uvtotal+span>CAP)throw new IOException(BAD);
   ByteBuffer data=block(v,offset,span);uvtotal+=span;uv=new HashMap<>();
   for(int j:ordered)if(!uv.containsKey(j)){double x=data.getFloat((int)(j*stride)),y=data.getFloat((int)(j*stride+4));if(!Double.isFinite(x)||!Double.isFinite(y)||Math.abs(x)>10000||Math.abs(y)>10000)throw new IOException(BAD);uv.put(j,new double[]{x,y});}
  }
  for(int j=0;j<ordered.length;j+=3)out.add(new Face(m,uv==null?null:new double[][]{uv.get(ordered[j]),uv.get(ordered[j+1]),uv.get(ordered[j+2])}));
 }
 static int color(Face f,double u,double v,double w,double l){
  Material m=f.m;int r,g,b;if(m.tex==null){r=encode(m.factor[0]*l);g=encode(m.factor[1]*l);b=encode(m.factor[2]*l);}
  else{PngAlpha056.Decoded t=m.tex;double[][] a=f.uv;double x=wrap(a[0][0]*u+a[1][0]*v+a[2][0]*w,m.ws),y=wrap(a[0][1]*u+a[1][1]*v+a[2][1]*w,m.wt);int i=(Math.min(t.h-1,(int)(y*t.h))*t.w+Math.min(t.w-1,(int)(x*t.w)))*t.ch;
   r=encode(LUT[t.pixels[i]&255]*m.factor[0]*l);g=encode(LUT[t.pixels[i+1]&255]*m.factor[1]*l);b=encode(LUT[t.pixels[i+2]&255]*m.factor[2]*l);}
  return 0xff000000|(r<<16)|(g<<8)|b;
 }
}
