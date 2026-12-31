package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbPolygon063{
 static final String BAD="Nie utworzyłem bryły z obrysu. Podaj wysokość 1–400 cm i 3–20 różnych punktów X/Z (cm), bez przecinania krawędzi, powtórzeń i współliniowości kolejnych punktów.",LEAD="wytlocz obrys:";
 static class Cmd{List<long[]> points;long height;Cmd(List<long[]> p,long h){points=p;height=h;}}
 static long cm(String s){return Math.round(Double.parseDouble(s.replace(',','.'))*100);}
 static Cmd request(String t){
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!s.startsWith(LEAD))return null;
  Cmd bad=new Cmd(Collections.emptyList(),0);
  Matcher m=Pattern.compile("(.{5,350})\\s+cm\\s+wysokosc\\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*cm").matcher(s.substring(LEAD.length()).trim());
  if(!m.matches())return bad;String[] rows=m.group(1).split(";",-1);if(rows.length<3||rows.length>20)return bad;
  List<long[]> p=new ArrayList<>();for(String row:rows){Matcher a=Pattern.compile("(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*/\\s*(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)").matcher(row.trim());if(!a.matches())return bad;p.add(new long[]{cm(a.group(1)),cm(a.group(2))});}
  return new Cmd(p,cm(m.group(2)));
 }
 static long orient(long[] a,long[] b,long[] c){return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);}
 static boolean on(long[] a,long[] b,long[] c){return orient(a,b,c)==0&&Math.min(a[0],b[0])<=c[0]&&c[0]<=Math.max(a[0],b[0])&&Math.min(a[1],b[1])<=c[1]&&c[1]<=Math.max(a[1],b[1]);}
 static boolean opp(long a,long b){return a>0&&b<0||a<0&&b>0;}
 static boolean intersect(long[] a,long[] b,long[] c,long[] d){return opp(orient(a,b,c),orient(a,b,d))&&opp(orient(c,d,a),orient(c,d,b))||on(a,b,c)||on(a,b,d)||on(c,d,a)||on(c,d,b);}
 static double[] uv(double[] p,double[] lo,double[] hi){return new double[]{(p[0]-lo[0])/(hi[0]-lo[0]),(p[2]-lo[2])/(hi[2]-lo[2])};}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  List<long[]> p=new ArrayList<>(cmd.points);int n=p.size();long height=cmd.height;
  if(n<3||n>20||height<100||height>40000)throw new IOException(BAD);
  Set<String> seen=new HashSet<>();for(long[] a:p)if(Math.abs(a[0])>40000||Math.abs(a[1])>40000||!seen.add(a[0]+"/"+a[1]))throw new IOException(BAD);
  long area=0;
  for(int i=0;i<n;i++){long[] a=p.get(i),b=p.get((i+1)%n);if(orient(p.get((i+n-1)%n),a,b)==0)throw new IOException(BAD);
   for(int j=i+2;j<n;j++){if(i==0&&j==n-1)continue;if(intersect(a,b,p.get(j),p.get((j+1)%n)))throw new IOException(BAD);}
   area+=a[0]*b[1]-a[1]*b[0];}
  if(area==0)throw new IOException(BAD);if(area<0){Collections.reverse(p);area=-area;}
  List<Integer> left=new ArrayList<>();for(int i=0;i<n;i++)left.add(i);List<int[]> faces=new ArrayList<>();
  while(left.size()>3){boolean found=false;for(int i=0;i<left.size();i++){int size=left.size(),a=left.get((i+size-1)%size),b=left.get(i),c=left.get((i+1)%size);
    if(orient(p.get(a),p.get(b),p.get(c))<=0)continue;boolean inside=false;for(int j:left)if(j!=a&&j!=b&&j!=c&&orient(p.get(a),p.get(b),p.get(j))>=0&&orient(p.get(b),p.get(c),p.get(j))>=0&&orient(p.get(c),p.get(a),p.get(j))>=0){inside=true;break;}
    if(inside)continue;faces.add(new int[]{a,b,c});left.remove(i);found=true;break;}
   if(!found)throw new IOException(BAD);}
  faces.add(new int[]{left.get(0),left.get(1),left.get(2)});long sum=0;for(int[] f:faces)sum+=orient(p.get(f[0]),p.get(f[1]),p.get(f[2]));if(sum!=area)throw new IOException(BAD);
  double H=height/10000.;double[][] base=new double[n][3],top=new double[n][3];double[] lo={Double.POSITIVE_INFINITY,0,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,H,Double.NEGATIVE_INFINITY};
  for(int i=0;i<n;i++){double x=p.get(i)[0]/10000.,z=p.get(i)[1]/10000.;base[i]=new double[]{x,0,z};top[i]=new double[]{x,H,z};lo[0]=Math.min(lo[0],x);lo[2]=Math.min(lo[2],z);hi[0]=Math.max(hi[0],x);hi[2]=Math.max(hi[2],z);}
  int N=4*n-4;GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int[] f:faces){int a=f[0],b=f[1],c=f[2];g.tri(base[a],base[b],base[c],new double[][]{uv(base[a],lo,hi),uv(base[b],lo,hi),uv(base[c],lo,hi)});g.tri(top[a],top[c],top[b],new double[][]{uv(top[a],lo,hi),uv(top[c],lo,hi),uv(top[b],lo,hi)});}
  for(int i=0;i<n;i++){int j=(i+1)%n;g.tri(base[i],top[i],top[j],new double[][]{{0,0},{0,1},{1,1}});g.tri(base[i],top[j],base[j],new double[][]{{0,0},{1,1},{1,0}});}
  if(g.b.position()!=g.b.capacity())throw new IOException(BAD);
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob polygon extrusion\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"obrys\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("polygon-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles!=N||Math.abs(m.dims[1]-H)>1e-6||Math.abs(m.lo[1])>1e-8)throw new IOException(BAD);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray points=new JSONArray();for(long[] a:p)points.put(new JSONArray().put(a[0]/100.).put(a[1]/100.));
   JSONObject report=new JSONObject().put("outline_cm",points).put("height_cm",height/100.).put("area_m2",area/2e8).put("triangles",N).put("dimensions_m",GlbFit062.array(m.dims)).put("min_y_m",m.lo[1]).put("solid_capped",true);
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Wytłoczyłem własny obrys: %d punktów, %d trójkątów, pole podstawy %.3f m², wysokość %.1f cm. Zamknięta bryła także dla wklęsłego obrysu, bez otworów. Rzeczywisty GLB i uproszczony podgląd w ZIP.",n,N,area/2e8,H*100);return r;
  }finally{file.delete();}
 }
}
