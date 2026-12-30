package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Measure selected static GLB scene positions, including node matrices and indices. */
final class GlbScene060 {
 static final int CAP=200000;
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:wymiary|granice|rozmiar)\\s+(?:całej|calej|statycznej)\\s+sceny\\s+GLB\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());
  return m.matches()?m.group(1):null;
 }
 static long integer(Object x)throws Exception{long v=GlbBounds059.integer(x);if(v>2147483648L)throw new IOException("index");return v;}
 static int idx(Object x)throws Exception{long i=integer(x);if(i>Integer.MAX_VALUE)throw new IOException("index");return(int)i;}
 static long field(JSONObject o,String k,long fallback)throws Exception{return o.has(k)?integer(o.get(k)):fallback;}
 static ByteBuffer read(FileChannel ch,long offset,int count)throws Exception{return GlbBounds059.read(ch,offset,count);}
 static double[] vec(JSONObject o,String key,double[] fallback)throws Exception{
  if(!o.has(key))return fallback;
  JSONArray a=o.getJSONArray(key);if(a.length()!=fallback.length)throw new IOException("vector");
  double[] r=new double[a.length()];for(int i=0;i<r.length;i++){Object v=a.get(i);if(!(v instanceof Number))throw new IOException("vector");r[i]=((Number)v).doubleValue();if(!Double.isFinite(r[i])||Math.abs(r[i])>1e12)throw new IOException("vector");}return r;
 }
 static double[] identity(){return new double[]{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};}
 static boolean ext(JSONObject o){JSONObject v=o.optJSONObject("extensions");return o.has("extensions")&&(v==null||v.length()>0);}
 static double[] matrix(JSONObject n)throws Exception{
  if(ext(n)||n.has("skin")||n.has("weights"))throw new IOException("unsupported node");
  if(n.has("matrix")){
   double[] m=vec(n,"matrix",identity());
   if(n.has("translation")||n.has("rotation")||n.has("scale")||Math.abs(m[3])>1e-8||Math.abs(m[7])>1e-8||Math.abs(m[11])>1e-8||Math.abs(m[15]-1)>1e-8)throw new IOException("matrix");
   return m;
  }
  double[] t=vec(n,"translation",new double[]{0,0,0}),q=vec(n,"rotation",new double[]{0,0,0,1}),s=vec(n,"scale",new double[]{1,1,1});
  double x=q[0],y=q[1],z=q[2],w=q[3],a=s[0],b=s[1],c=s[2],norm=x*x+y*y+z*z+w*w;
  if(norm<=0||Math.abs(norm-1)>1e-4)throw new IOException("quaternion");
  double k=2/norm;
  return new double[]{(1-k*(y*y+z*z))*a,k*(x*y+z*w)*a,k*(x*z-y*w)*a,0,
      k*(x*y-z*w)*b,(1-k*(x*x+z*z))*b,k*(y*z+x*w)*b,0,
      k*(x*z+y*w)*c,k*(y*z-x*w)*c,(1-k*(x*x+y*y))*c,0,t[0],t[1],t[2],1};
 }
 static double[] multiply(double[] a,double[] b)throws Exception{
  double[] m=new double[16];for(int c=0;c<4;c++)for(int r=0;r<4;r++){double sum=0;for(int k=0;k<4;k++)sum+=a[k*4+r]*b[c*4+k];if(!Double.isFinite(sum)||Math.abs(sum)>1e12)throw new IOException("transform");m[c*4+r]=sum;}return m;
 }
 static final class Buffer {
  final ByteBuffer data;final int count,stride;
  Buffer(ByteBuffer d,int c,int s){data=d;count=c;stride=s;}
 }
 static final class Frame {final int i,depth;final double[] parent;Frame(int i,int d,double[] p){this.i=i;depth=d;parent=p;}}
 static String fmt(double[] v){return String.format(Locale.ROOT,"%.3f × %.3f × %.3f",Math.abs(v[0])<.0005?0:v[0],Math.abs(v[1])<.0005?0:v[1],Math.abs(v[2])<.0005?0:v[2]);}
 final FileChannel ch;final long base,bs;final JSONArray views,acc;
 final Map<Integer,Buffer> cache=new HashMap<>();
 int samples,indexReads,instances,primitives,drawCount;long used,triangleCount;boolean triangleModes=true,measureMetrics;
 List<double[][]> triangles; int[] ordered; List<GlbBaseColor060.Face> surfaces; GlbBaseColor060 surfaceReader;
 final double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
 GlbScene060(FileChannel ch,long base,long bs,JSONArray views,JSONArray acc){this.ch=ch;this.base=base;this.bs=bs;this.views=views;this.acc=acc;}
 Buffer positions(Object index)throws Exception{
  int i=idx(index);if(cache.containsKey(i))return cache.get(i);JSONObject a=acc.getJSONObject(i);
  if(!"VEC3".equals(a.optString("type"))||!Integer.valueOf(5126).equals(a.opt("componentType"))||a.optBoolean("normalized",false)||a.has("sparse")||ext(a))throw new IOException("accessor");
  long count=integer(a.get("count"));JSONObject v=views.getJSONObject(idx(a.get("bufferView")));
  long ao=field(a,"byteOffset",0),vo=field(v,"byteOffset",0),vl=integer(v.get("byteLength")),stride=field(v,"byteStride",12);
  if(count<1||count>CAP||integer(v.get("buffer"))!=0||ext(v)||ao%4!=0||vo%4!=0||stride<12||stride>252||stride%4!=0||vo+vl>bs)throw new IOException("view");
  long span=(count-1)*stride+12;if(ao+span>vl||used+span>8000000)throw new IOException("buffer limit");
  Buffer out=new Buffer(read(ch,base+vo+ao,(int)span),(int)count,(int)stride);used+=span;cache.put(i,out);return out;
 }
 BitSet refs(JSONObject p,int count)throws Exception{
  BitSet b=new BitSet(count);if(!p.has("indices")){drawCount=count;if(triangles!=null){if(count>60000)throw new IOException("preview limit");ordered=new int[count];for(int j=0;j<count;j++)ordered[j]=j;}b.set(0,count);return b;}
  JSONObject a=acc.getJSONObject(idx(p.get("indices")));int ct=idx(a.get("componentType")),step=ct==5121?1:ct==5123?2:ct==5125?4:0;
  if(step==0||!"SCALAR".equals(a.optString("type"))||a.optBoolean("normalized",false)||a.has("sparse")||ext(a))throw new IOException("indices");
  long n=integer(a.get("count"));JSONObject v=views.getJSONObject(idx(a.get("bufferView")));
  long ao=field(a,"byteOffset",0),vo=field(v,"byteOffset",0),vl=integer(v.get("byteLength"));
  if(n<1||n>300000||n+indexReads>300000||integer(v.get("buffer"))!=0||ext(v)||v.has("byteStride")||ao%step!=0||vo%step!=0||vo+vl>bs||ao+n*step>vl)throw new IOException("indices view");
  drawCount=(int)n;indexReads+=(int)n;ByteBuffer data=read(ch,base+vo+ao,(int)(n*step));if(triangles!=null){if(n>60000)throw new IOException("preview limit");ordered=new int[(int)n];}
  for(int j=0;j<n;j++){long x=step==1?Byte.toUnsignedInt(data.get()):step==2?Short.toUnsignedInt(data.getShort()):Integer.toUnsignedLong(data.getInt());if(x>=count)throw new IOException("index range");b.set((int)x);if(triangles!=null)ordered[j]=(int)x;}return b;
 }
 void add(JSONObject p,double[] m)throws Exception{
  if(ext(p)||p.has("targets"))throw new IOException("primitive");
  Buffer v=positions(p.getJSONObject("attributes").get("POSITION"));
  BitSet refs=refs(p,v.count);int n=refs.cardinality();
  if(measureMetrics){if(field(p,"mode",4)!=4||drawCount%3!=0)triangleModes=false;else triangleCount+=drawCount/3;}
  Map<Integer,double[]> vertices=triangles==null?null:new HashMap<>();
  if(triangles!=null&&(field(p,"mode",4)!=4||ordered.length%3!=0||triangles.size()+ordered.length/3>20000))throw new IOException("preview triangle budget");
  if(samples+n>CAP)throw new IOException("position budget");
  for(int j=refs.nextSetBit(0);j>=0;j=refs.nextSetBit(j+1)){
   int off=j*v.stride;float x=v.data.getFloat(off),y=v.data.getFloat(off+4),z=v.data.getFloat(off+8);
   double[] xyz=vertices==null?null:new double[3];for(int a=0;a<3;a++){double t=m[a]*x+m[4+a]*y+m[8+a]*z+m[12+a];if(!Double.isFinite(t)||Math.abs(t)>1e12)throw new IOException("position");lo[a]=Math.min(lo[a],t);hi[a]=Math.max(hi[a],t);if(xyz!=null)xyz[a]=t;}if(vertices!=null)vertices.put(j,xyz);
  }
  if(triangles!=null)for(int j=0;j<ordered.length;j+=3)triangles.add(new double[][]{vertices.get(ordered[j]),vertices.get(ordered[j+1]),vertices.get(ordered[j+2])});
  if(surfaceReader!=null)surfaceReader.add(p,v.count,ordered,surfaces);
  samples+=n;primitives++;
 }
 static String inspect(FileChannel ch)throws Exception{return inspect(ch,null);}
 static String inspect(FileChannel ch,List<double[][]> triangles)throws Exception{return inspect(ch,triangles,null);}
 static String inspect(FileChannel ch,List<double[][]> triangles,List<GlbBaseColor060.Face> surfaces)throws Exception{return inspect(ch,triangles,surfaces,null);}
 static final class Metrics{long bytes,triangles;double[] dims,lo,hi;int instances,primitives,positions;boolean triangleModes;}
 static String inspect(FileChannel ch,List<double[][]> triangles,List<GlbBaseColor060.Face> surfaces,Metrics metrics)throws Exception{
  long size=ch.size();if(size<28||size>2147483648L)throw new IOException("size");
  ByteBuffer h=read(ch,0,20);if(h.getInt()!=0x46546c67||h.getInt()!=2||Integer.toUnsignedLong(h.getInt())!=size)throw new IOException("header");
  long n=Integer.toUnsignedLong(h.getInt());if(h.getInt()!=0x4e4f534a||n>2000000||n%4!=0||20+n+8>size)throw new IOException("JSON");
  String raw=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(read(ch,20,(int)n)).toString();
  JSONObject doc=new JSONObject(raw);ByteBuffer bin=read(ch,20+n,8);long length=Integer.toUnsignedLong(bin.getInt()),base=28+n;
  if(bin.getInt()!=0x004e4942||length%4!=0||base+length!=size)throw new IOException("BIN");
  JSONArray bufs=doc.getJSONArray("buffers"),views=doc.getJSONArray("bufferViews"),acc=doc.getJSONArray("accessors"),meshes=doc.getJSONArray("meshes"),nodes=doc.getJSONArray("nodes"),scenes=doc.getJSONArray("scenes");
  if(bufs.length()!=1||nodes.length()>1000||meshes.length()>512)throw new IOException("scene");
  JSONObject buf=bufs.getJSONObject(0);long bs=integer(buf.get("byteLength"));if(buf.has("uri")||length-bs<0||length-bs>3||scenes.length()==0)throw new IOException("buffer");
  int si=doc.has("scene")?idx(doc.get("scene")):scenes.length()==1?0:-1;if(si<0||si>=scenes.length())throw new IOException("scene");
  JSONObject scene=scenes.getJSONObject(si);if(ext(scene))throw new IOException("extensions");JSONArray roots=scene.getJSONArray("nodes");if(roots.length()==0||roots.length()>1000)throw new IOException("roots");
  GlbScene060 audit=new GlbScene060(ch,base,bs,views,acc);audit.measureMetrics=metrics!=null;audit.triangles=triangles;audit.surfaces=surfaces;if(surfaces!=null){if(triangles==null)throw new IOException("preview");audit.surfaceReader=new GlbBaseColor060(doc,ch,base,bs);}Set<Integer> seen=new HashSet<>();ArrayDeque<Frame> stack=new ArrayDeque<>();
  for(int j=roots.length()-1;j>=0;j--)stack.push(new Frame(idx(roots.get(j)),0,identity()));
  while(!stack.isEmpty()){
   Frame f=stack.pop();if(f.i>=nodes.length()||!seen.add(f.i)||f.depth>64)throw new IOException("hierarchy");
   JSONObject node=nodes.getJSONObject(f.i);double[] m=multiply(f.parent,matrix(node));
   if(node.has("mesh")){
    JSONObject mesh=meshes.getJSONObject(idx(node.get("mesh")));if(ext(mesh)||mesh.has("weights"))throw new IOException("mesh");JSONArray ps=mesh.getJSONArray("primitives");
    if(ps.length()<1||ps.length()>512)throw new IOException("primitives");audit.instances++;
    for(int j=0;j<ps.length();j++)audit.add(ps.getJSONObject(j),m);
   }
   JSONArray cs=node.has("children")?node.getJSONArray("children"):new JSONArray();if(cs.length()>1000)throw new IOException("children");
   for(int j=cs.length()-1;j>=0;j--)stack.push(new Frame(idx(cs.get(j)),f.depth+1,m));
  }
  if(audit.samples==0)throw new IOException("empty");double[] dim={audit.hi[0]-audit.lo[0],audit.hi[1]-audit.lo[1],audit.hi[2]-audit.lo[2]};
  if(metrics!=null){metrics.bytes=size;metrics.dims=dim;metrics.lo=audit.lo;metrics.hi=audit.hi;metrics.instances=audit.instances;metrics.primitives=audit.primitives;metrics.positions=audit.samples;metrics.triangles=audit.triangleCount;metrics.triangleModes=audit.triangleModes;}
  return "GLB: wymiary statycznej sceny XYZ "+fmt(dim)+" m.\nMinimum XYZ "+fmt(audit.lo)+" m; maksimum XYZ "+fmt(audit.hi)+" m.\nInstancje siatek "+audit.instances+", prymitywy "+audit.primitives+", przeliczone pozycje "+audit.samples+". Y jest osią pionową glTF. Pozycje używane przez prymitywy po hierarchii transformacji w scenie domyślnej; bez animacji, skinningu, morphów i zmian pliku.";
 }
}
