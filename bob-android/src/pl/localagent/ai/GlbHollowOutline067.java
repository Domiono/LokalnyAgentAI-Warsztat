package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;

final class GlbHollowOutline067 {
 static final String BAD="Nie utworzyłem bryły z otworem. Podaj dwa obrysy X/Z z taką samą liczbą 3–20 punktów w zgodnej kolejności, otwór całkowicie wewnątrz obrysu, bez przecinania krawędzi i wysokość 1–400 cm.",LEAD="wytlocz obrys z otworem:",N="-?[0-9]{1,3}(?:[.,][0-9]{1,2})?";
 static class Cmd{List<long[]> outer,inner;long height;Cmd(List<long[]> a,List<long[]> b,long h){outer=a;inner=b;height=h;}}
 static List<long[]> points(String t){String[] rows=t.split(";",-1);if(rows.length<3||rows.length>20)return null;List<long[]> out=new ArrayList<>();Pattern p=Pattern.compile("\\s*("+N+")\\s*/\\s*("+N+")\\s*");for(String row:rows){Matcher m=p.matcher(row);if(!m.matches())return null;out.add(new long[]{GlbPolygon063.cm(m.group(1)),GlbPolygon063.cm(m.group(2))});}return out;}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;Cmd bad=new Cmd(null,null,0);if(t.length()>1000)return bad;
  Matcher m=Pattern.compile("(.+?) cm otwor: (.+?) cm wysokosc ([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*cm").matcher(t.substring(LEAD.length()).trim());
  if(!m.matches())return bad;List<long[]> a=points(m.group(1)),b=points(m.group(2));return a!=null&&b!=null?new Cmd(a,b,GlbPolygon063.cm(m.group(3))):bad;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static long orient(long[] a,long[] b,long[] c){return GlbPolygon063.orient(a,b,c);}
 static boolean intersects(long[] a,long[] b,long[] c,long[] d){return GlbPolygon063.intersect(a,b,c,d);}
 static long area(List<long[]> p)throws Exception{
  int n=p.size();need(n>=3&&n<=20);Set<String> seen=new HashSet<>();for(long[] a:p)need(Math.abs(a[0])<=40000&&Math.abs(a[1])<=40000&&seen.add(a[0]+"/"+a[1]));
  long area=0;
  for(int i=0;i<n;i++){long[] a=p.get(i),b=p.get((i+1)%n);need(orient(p.get((i+n-1)%n),a,b)!=0);
   for(int j=i+2;j<n;j++){if(i==0&&j==n-1)continue;need(!intersects(a,b,p.get(j),p.get((j+1)%n)));}area+=a[0]*b[1]-a[1]*b[0];}
  need(area!=0);
  // Same integer ear-clipping acceptance gate as the existing solid polygon.
  ArrayList<long[]> q=new ArrayList<>(p);if(area<0)Collections.reverse(q);
  List<Integer> left=new ArrayList<>();for(int i=0;i<n;i++)left.add(i);long sum=0;
  while(left.size()>3){boolean found=false;for(int i=0;i<left.size();i++){int size=left.size(),a=left.get((i+size-1)%size),b=left.get(i),c=left.get((i+1)%size);long turn=orient(q.get(a),q.get(b),q.get(c));if(turn<=0)continue;boolean inside=false;for(int j:left)if(j!=a&&j!=b&&j!=c&&orient(q.get(a),q.get(b),q.get(j))>=0&&orient(q.get(b),q.get(c),q.get(j))>=0&&orient(q.get(c),q.get(a),q.get(j))>=0){inside=true;break;}if(!inside){sum+=turn;left.remove(i);found=true;break;}}need(found);}
  sum+=orient(q.get(left.get(0)),q.get(left.get(1)),q.get(left.get(2)));need(sum==Math.abs(area));return area;
 }
 static boolean inside(long[] p,List<long[]> loop){
  int w=0;for(int i=0;i<loop.size();i++){long[] a=loop.get(i),b=loop.get((i+1)%loop.size());if(GlbPolygon063.on(a,b,p))return false;
   if(a[1]<=p[1]&&p[1]<b[1]&&orient(a,b,p)>0)w++;if(b[1]<=p[1]&&p[1]<a[1]&&orient(a,b,p)<0)w--;}
  return w!=0;
 }
 static JSONArray arr(List<long[]> p)throws Exception{JSONArray out=new JSONArray();for(long[] q:p)out.put(new JSONArray().put(q[0]/100.).put(q[1]/100.));return out;}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  need(cmd.outer!=null&&cmd.inner!=null&&cmd.outer.size()==cmd.inner.size()&&cmd.height>=100&&cmd.height<=40000);
  ArrayList<long[]> outer=new ArrayList<>(cmd.outer),inner=new ArrayList<>(cmd.inner);int n=outer.size();long signedOuter=area(outer),signedInner=area(inner),oa=Math.abs(signedOuter),ia=Math.abs(signedInner);
  need(ia<oa&&((signedOuter>0)==(signedInner>0)));if(signedOuter<0){Collections.reverse(outer);Collections.reverse(inner);}
  for(long[] p:inner)need(inside(p,outer));
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)need(!intersects(outer.get(i),outer.get((i+1)%n),inner.get(j),inner.get((j+1)%n)));
  for(int i=0;i<n;i++){
   long[] a=outer.get(i),b=inner.get(i);
   for(int j=0;j<n;j++)if(j!=i&&j!=(i+n-1)%n){need(!intersects(a,b,outer.get(j),outer.get((j+1)%n)));need(!intersects(a,b,inner.get(j),inner.get((j+1)%n)));}
   for(int j=0;j<i;j++)need(!intersects(a,b,outer.get(j),inner.get(j)));
  }
  List<int[]> faces=new ArrayList<>();long sum=0;
  for(int i=0;i<n;i++){int j=(i+1)%n;long a=orient(outer.get(i),outer.get(j),inner.get(j)),b=orient(outer.get(i),inner.get(j),inner.get(i));need(a>0&&b>0);sum+=a+b;faces.add(new int[]{i,j,n+j});faces.add(new int[]{i,n+j,n+i});}
  need(sum==oa-ia);List<long[]> pts=new ArrayList<>(outer);pts.addAll(inner);
  double H=cmd.height/10000.;double[][] base=new double[n*2][3],top=new double[n*2][3];double[] lo={Double.POSITIVE_INFINITY,0,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,H,Double.NEGATIVE_INFINITY};
  for(int i=0;i<n*2;i++){double x=pts.get(i)[0]/10000.,z=pts.get(i)[1]/10000.;base[i]=new double[]{x,0,z};top[i]=new double[]{x,H,z};lo[0]=Math.min(lo[0],x);lo[2]=Math.min(lo[2],z);hi[0]=Math.max(hi[0],x);hi[2]=Math.max(hi[2],z);}
  int N=8*n;GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int[] f:faces){int a=f[0],b=f[1],c=f[2];g.tri(base[a],base[b],base[c],new double[][]{GlbPolygon063.uv(base[a],lo,hi),GlbPolygon063.uv(base[b],lo,hi),GlbPolygon063.uv(base[c],lo,hi)});g.tri(top[a],top[c],top[b],new double[][]{GlbPolygon063.uv(top[a],lo,hi),GlbPolygon063.uv(top[c],lo,hi),GlbPolygon063.uv(top[b],lo,hi)});}
  for(int start:new int[]{0,n})for(int k=0;k<n;k++){int i=start+k,j=start+(k+1)%n;if(start==n){int v=i;i=j;j=v;}g.tri(base[i],top[i],top[j],new double[][]{{0,0},{0,1},{1,1}});g.tri(base[i],top[j],base[j],new double[][]{{0,0},{1,1},{1,0}});}
  double volume=0;Map<String,Integer> edges=new HashMap<>();
  for(double[][] t:g.triangles){double[] a=t[0],b=t[1],c=t[2],v=GlbLathe063.cross(b,c);volume+=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])/6;for(int i=0;i<3;i++){String key=GlbWallOpen065.key(t[i])+"|"+GlbWallOpen065.key(t[(i+1)%3]);edges.put(key,edges.containsKey(key)?edges.get(key)+1:1);}}
  double expect=(oa-ia)/2e8*H;need(Math.abs(volume-expect)<=Math.max(1e-9,expect*1e-6)&&g.b.position()==g.b.capacity());
  for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");Integer rev=edges.get(z[1]+"|"+z[0]);need(e.getValue()==1&&rev!=null&&rev==1);}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob hollow outline extrusion\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"obrys_z_otworem\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"frame\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("hollow-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[1]-H)<=1e-6&&Math.abs(m.lo[1])<=1e-8);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);
   JSONObject report=new JSONObject().put("outer_cm",arr(outer)).put("inner_cm",arr(inner)).put("height_cm",cmd.height/100.).put("solid_area_m2",(oa-ia)/2e8).put("hole_area_m2",ia/2e8).put("volume_m3",volume).put("triangles",N).put("edge_pairs",edges.size()/2).put("closed_geometric_edge_manifold",true).put("through_hole",true).put("dimensions_m",GlbFit062.array(m.dims)).put("notes","Paired simple outline and through-hole, not an engineering load/collision guarantee.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Wytłoczyłem własną bryłę z otworem na wylot: %d punktów obrysu i tyle samo punktów otworu, %d trójkątów. Pole otworu %.3f m², wysokość %.1f cm. Sprawdziłem zamknięte krawędzie, objętość i rzeczywiste ściany otworu. Pobierz GLB z ZIP. Podgląd nie jest fotorealistyczny; nie sprawdzałem nośności.",n,N,ia/2e8,cmd.height/100.);return r;
  }finally{file.delete();}
 }
}
