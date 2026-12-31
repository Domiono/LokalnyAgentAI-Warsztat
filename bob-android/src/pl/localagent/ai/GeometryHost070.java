package pl.localagent.ai;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Portable pure JVM validator; Android ART/WebView has not been tested. */
public final class GeometryHost070 {
 static void need(boolean b,String m){if(!b)throw new IllegalArgumentException(m);}
 static byte[] hash(byte[] b)throws Exception{return MessageDigest.getInstance("SHA-256").digest(b);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte v:b)s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}
 static long key(int a,int b){return ((long)a<<32)|(b&0xffffffffL);}
 static Set<Integer> group(Map<Integer,Set<Integer>> g,int start){Set<Integer> v=new HashSet<>();ArrayDeque<Integer> q=new ArrayDeque<>();v.add(start);q.add(start);while(!q.isEmpty())for(int i:g.get(q.remove()))if(v.add(i))q.add(i);return v;}
 static void link(Map<Integer,Set<Integer>> m,int a,int b){Set<Integer> x=m.get(a),y=m.get(b);if(x==null){x=new HashSet<>();m.put(a,x);}if(y==null){y=new HashSet<>();m.put(b,y);}x.add(b);y.add(a);}
 static final class Result {float[] p;int[] t;double[] mat,lo,hi;double vol;int genus;}
 static Result verify(byte[] source,byte[] receipt,double[] expected)throws Exception {
  need(source.length<=16384&&receipt.length>=128&&receipt.length<=480128,"input length");
  ByteBuffer b=ByteBuffer.wrap(receipt).order(ByteOrder.LITTLE_ENDIAN);byte[] magic=new byte[8],digest=new byte[32];b.get(magic);need(new String(magic,StandardCharsets.US_ASCII).equals("BOBMSH01"),"magic");b.get(digest);need(Arrays.equals(digest,hash(source)),"source digest");b.get(digest);need(hex(digest).equals("9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695"),"WASM digest");
  int nv=b.getInt(),nf=b.getInt();need(nv>=3&&nv<=20000&&nf>=1&&nf<=20000&&receipt.length==128+12*(nv+nf),"mesh length");
  double volume=b.getDouble();need(Double.isFinite(volume)&&volume>1e-10,"reported volume");
  Result r=new Result();r.mat=new double[5];for(int i=0;i<5;i++){r.mat[i]=b.getDouble();need(Double.isFinite(r.mat[i])&&r.mat[i]>=0&&r.mat[i]<=1&&r.mat[i]==expected[i],"material mismatch");}
  r.p=new float[3*nv];r.lo=new double[]{15,15,15};r.hi=new double[]{-15,-15,-15};
  for(int i=0;i<r.p.length;i++){float x=b.getFloat();need(Float.isFinite(x)&&Math.abs(x)<=15,"coordinate");r.p[i]=x;r.lo[i%3]=Math.min(r.lo[i%3],x);r.hi[i%3]=Math.max(r.hi[i%3],x);}
  r.t=new int[3*nf];for(int i=0;i<r.t.length;i++){r.t[i]=b.getInt();need(r.t[i]>=0&&r.t[i]<nv,"index");}
  Map<Long,Integer> edges=new HashMap<>();Map<Integer,Set<Integer>> adj=new HashMap<>();
  Map<Integer,Map<Integer,Set<Integer>>> fans=new HashMap<>();
  for(int t=0;t<r.t.length;t+=3){
   int a=r.t[t],c=r.t[t+1],d=r.t[t+2];need(a!=c&&c!=d&&d!=a,"repeated vertex");
   double[] ab=new double[3],ac=new double[3];for(int i=0;i<3;i++){ab[i]=(double)r.p[3*c+i]-r.p[3*a+i];ac[i]=(double)r.p[3*d+i]-r.p[3*a+i];}
   double[] n={ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]};need(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]>1e-20,"degenerate");
   r.vol+=(r.p[3*a]*n[0]+r.p[3*a+1]*n[1]+r.p[3*a+2]*n[2])/6;
   int[] tri={a,c,d};for(int i=0;i<3;i++){int x=tri[i],y=tri[(i+1)%3],z=tri[(i+2)%3];need(edges.put(key(x,y),1)==null,"oriented duplicate");link(adj,x,y);Map<Integer,Set<Integer>> fan=fans.get(x);if(fan==null){fan=new HashMap<>();fans.put(x,fan);}link(fan,y,z);}
  }
  for(long k:edges.keySet())need(edges.containsKey(key((int)k,(int)(k>>>32))),"edge boundary");
  need(adj.size()==nv&&group(adj,0).size()==nv,"disconnected");
  for(Map<Integer,Set<Integer>> f:fans.values()){for(Set<Integer> s:f.values())need(s.size()==2,"vertex fan degree");need(group(f,f.keySet().iterator().next()).size()==f.size(),"vertex fan split");}
  need(r.vol>1e-10&&Math.abs(r.vol-volume)<=Math.max(1e-9,volume*1e-5),"volume");
  int chi=nv-edges.size()/2+nf;need(chi%2==0&&chi<=2,"Euler");r.genus=1-chi/2;return r;
 }
 static byte[] glb(Result r){
  float[] p=r.p.clone();double[] lo={r.lo[0],r.lo[2],-r.hi[1]},hi={r.hi[0],r.hi[2],-r.lo[1]};for(int i=0;i<p.length;i+=3){float y=p[i+1];p[i+1]=p[i+2];p[i+2]=-y;}
  int pb=p.length*4,ib=r.t.length*4;
  String j="{\"asset\":{\"version\":\"2.0\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0},\"indices\":1,\"material\":0}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":["+r.mat[0]+","+r.mat[1]+","+r.mat[2]+",1],\"metallicFactor\":"+r.mat[3]+",\"roughnessFactor\":"+r.mat[4]+"}}],\"buffers\":[{\"byteLength\":"+(pb+ib)+"}],\"bufferViews\":[{\"buffer\":0,\"byteOffset\":0,\"byteLength\":"+pb+",\"target\":34962},{\"buffer\":0,\"byteOffset\":"+pb+",\"byteLength\":"+ib+",\"target\":34963}],\"accessors\":[{\"bufferView\":0,\"componentType\":5126,\"count\":"+p.length/3+",\"type\":\"VEC3\",\"min\":"+Arrays.toString(lo)+",\"max\":"+Arrays.toString(hi)+"},{\"bufferView\":1,\"componentType\":5125,\"count\":"+r.t.length+",\"type\":\"SCALAR\"}]}";
  byte[] jb=j.getBytes(StandardCharsets.UTF_8);int len=(jb.length+3)&~3;
  ByteBuffer b=ByteBuffer.allocate(28+len+pb+ib).order(ByteOrder.LITTLE_ENDIAN);b.putInt(0x46546c67).putInt(2).putInt(b.capacity()).putInt(len).putInt(0x4e4f534a).put(jb);for(int i=jb.length;i<len;i++)b.put((byte)32);b.putInt(pb+ib).putInt(0x004e4942);for(float x:p)b.putFloat(x);for(int i:r.t)b.putInt(i);return b.array();
 }
 static byte[] readBounded(Path p,int limit)throws Exception{need(Files.size(p)<=limit,"file too large");return Files.readAllBytes(p);}
 public static void main(String[] a)throws Exception {
  need(a.length==8,"usage source receipt output baseR baseG baseB metallic roughness");double[] mat=new double[5];for(int i=0;i<5;i++)mat[i]=Double.parseDouble(a[i+3]);Result r=verify(readBounded(Paths.get(a[0]),16384),readBounded(Paths.get(a[1]),480128),mat);byte[] glb=glb(r);Files.write(Paths.get(a[2]),glb,StandardOpenOption.CREATE_NEW);System.out.println("JVM PASS triangles="+r.t.length/3+" genus="+r.genus+" volume="+r.vol+" sha256="+hex(hash(glb)));
 }
}
