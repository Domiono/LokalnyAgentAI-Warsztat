package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.math.BigInteger;
import org.json.*;
final class MultiOutline068{
 static final String BAD="Nie utworzyłem jednej bryły z niezależnymi otworami. Podaj wysokość, obrys zewnętrzny i 1–3 osobne obrysy otworów, każdy po 3–20 punktów X/Z w cm, w kolejności dookoła. Otwory muszą leżeć całkowicie wewnątrz i nie dotykać siebie ani krawędzi. Nie wymagam dopasowania liczby punktów.";
 static final Pattern HEAD=Pattern.compile("(?:zrob|stworz|zbuduj|wytlocz|wymodeluj) (?:mi )?(?:bryle 3d|model 3d|bryle) z obrysu(?: z otworami)? o wysokosci ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm");
 static final Pattern OUT=Pattern.compile("(?:obrys zewnetrzny|obrys)(?::| to)? (.+) cm"),HOLE=Pattern.compile("(?:otwor|wytnij otwor)(?::| to)? (.+) cm");
 static class Cmd{List<List<long[]>> loops;long h;Cmd(){this(Collections.emptyList(),0);}Cmd(List<List<long[]>> l,long h){loops=l;this.h=h;}}
 static Cmd request(String text){
  if(text==null||text.length()>2000)return null;String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  String[] rows=t.split("\\.(?=\\s|$)\\s*",-1);Matcher head=HEAD.matcher(rows[0]);if(!head.matches())return null;
  if(rows.length<3||rows.length>5)return new Cmd();List<List<long[]>> loops=new ArrayList<>();
  for(int i=1;i<rows.length;i++){Matcher m=(i==1?OUT:HOLE).matcher(rows[i]);if(!m.matches())return new Cmd();List<long[]> points=GlbHollowOutline067.points(m.group(1));if(points==null)return new Cmd();loops.add(points);}
  return new Cmd(loops,GlbPolygon063.cm(head.group(1)));
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static final class F implements Comparable<F>{
  final BigInteger n,d;
  F(long value){this(BigInteger.valueOf(value),BigInteger.ONE);}
  F(BigInteger n,BigInteger d){if(d.signum()==0)throw new ArithmeticException();if(d.signum()<0){n=n.negate();d=d.negate();}BigInteger g=n.gcd(d);this.n=n.divide(g);this.d=d.divide(g);}
  F add(F b){return new F(n.multiply(b.d).add(b.n.multiply(d)),d.multiply(b.d));}
  F sub(F b){return new F(n.multiply(b.d).subtract(b.n.multiply(d)),d.multiply(b.d));}
  F mul(F b){return new F(n.multiply(b.n),d.multiply(b.d));}
  F div(F b){return new F(n.multiply(b.d),d.multiply(b.n));}
  F half(){return div(new F(2));}
  double value(){return n.doubleValue()/d.doubleValue();}
  int sign(){return n.signum();}
  public int compareTo(F b){return n.multiply(b.d).compareTo(b.n.multiply(d));}
  public boolean equals(Object o){return o instanceof F&&n.equals(((F)o).n)&&d.equals(((F)o).d);}
  public int hashCode(){return Objects.hash(n,d);}
 }
 static final class Pt{final F x,z;Pt(F x,F z){this.x=x;this.z=z;}public boolean equals(Object o){return o instanceof Pt&&x.equals(((Pt)o).x)&&z.equals(((Pt)o).z);}public int hashCode(){return Objects.hash(x,z);}}
 static final class E{final Pt a,b;E(Pt a,Pt b){this.a=a;this.b=b;}public boolean equals(Object o){return o instanceof E&&a.equals(((E)o).a)&&b.equals(((E)o).b);}public int hashCode(){return Objects.hash(a,b);}E rev(){return new E(b,a);}}
 static F turn(Pt a,Pt b,Pt c){return b.x.sub(a.x).mul(c.z.sub(a.z)).sub(b.z.sub(a.z).mul(c.x.sub(a.x)));}
 static List<long[][]> edges(List<long[]> p){List<long[][]> out=new ArrayList<>();for(int i=0;i<p.size();i++)out.add(new long[][]{p.get(i),p.get((i+1)%p.size())});return out;}
 static boolean crossing(List<long[]> a,List<long[]> b){for(long[][] e:edges(a))for(long[][] f:edges(b))if(GlbPolygon063.intersect(e[0],e[1],f[0],f[1]))return true;return false;}
 static long checked(List<List<long[]>> loops)throws Exception{
  need(loops.size()>=2&&loops.size()<=4);long area=Math.abs(GlbHollowOutline067.area(loops.get(0)));List<long[]> outer=loops.get(0);
  for(int i=1;i<loops.size();i++){List<long[]> h=loops.get(i);area-=Math.abs(GlbHollowOutline067.area(h));
   for(long[] p:h)need(GlbHollowOutline067.inside(p,outer));need(!crossing(h,outer));
   for(int j=1;j<i;j++){List<long[]> other=loops.get(j);need(!crossing(h,other));for(long[] p:h)need(!GlbHollowOutline067.inside(p,other));for(long[] p:other)need(!GlbHollowOutline067.inside(p,h));}
  }need(area>0);return area;
 }
 static F height(long[][] e,F x){long[] a=e[0],b=e[1];return new F(a[1]).add(x.sub(new F(a[0])).mul(new F(b[1]-a[1])).div(new F(b[0]-a[0])));}
 static class Slabs{List<Pt[]> faces;List<E> boundary;long area;Slabs(List<Pt[]> f,List<E>b,long a){faces=f;boundary=b;area=a;}}
 static Slabs dissect(List<List<long[]>> loops)throws Exception{
  long expected=checked(loops);List<long[][]> seg=new ArrayList<>();TreeSet<Long> vals=new TreeSet<>();
  for(List<long[]> p:loops){seg.addAll(edges(p));for(long[] v:p)vals.add(v[0]);}
  List<Long> xs=new ArrayList<>(vals);Map<Long,TreeSet<F>> levels=new HashMap<>();
  for(long x:xs){TreeSet<F> ys=new TreeSet<>();for(long[][] e:seg){long[] a=e[0],b=e[1];if(Math.min(a[0],b[0])<=x&&x<=Math.max(a[0],b[0])){if(a[0]==b[0]){ys.add(new F(a[1]));ys.add(new F(b[1]));}else ys.add(height(e,new F(x)));}}levels.put(x,ys);}
  List<Pt[]> faces=new ArrayList<>();F sum=new F(0);
  for(int i=0;i<xs.size()-1;i++){long x=xs.get(i),z=xs.get(i+1);F X=new F(x),Z=new F(z),mid=X.add(Z).half();List<long[][]> active=new ArrayList<>();
   for(long[][] e:seg)if(new F(Math.min(e[0][0],e[1][0])).compareTo(mid)<0&&new F(Math.max(e[0][0],e[1][0])).compareTo(mid)>0)active.add(e);
   active.sort((a,b)->height(a,mid).compareTo(height(b,mid)));need(active.size()%2==0);
   for(int j=0;j<active.size();j+=2){long[][] low=active.get(j),high=active.get(j+1);F a=height(low,X),b=height(low,Z),c=height(high,X),d=height(high,Z),u=height(low,mid),v=height(high,mid);
    need(a.compareTo(c)<=0&&b.compareTo(d)<=0&&u.compareTo(v)<0);
    List<Pt> ring=new ArrayList<>();ring.add(new Pt(X,a));ring.add(new Pt(Z,b));
    for(F q:levels.get(z))if(b.compareTo(q)<0&&q.compareTo(d)<0)ring.add(new Pt(Z,q));
    ring.add(new Pt(Z,d));ring.add(new Pt(X,c));
    for(F q:levels.get(x).descendingSet())if(a.compareTo(q)<0&&q.compareTo(c)<0)ring.add(new Pt(X,q));
    List<Pt> clean=new ArrayList<>();for(Pt q:ring)if(clean.isEmpty()||!q.equals(clean.get(clean.size()-1)))clean.add(q);
    if(clean.get(0).equals(clean.get(clean.size()-1)))clean.remove(clean.size()-1);need(clean.size()>=3);
    Pt center=new Pt(mid,u.add(v).half());
    for(int k=0;k<clean.size();k++){Pt A=clean.get(k),B=clean.get((k+1)%clean.size());F area=turn(center,A,B);need(area.sign()>0);sum=sum.add(area);faces.add(new Pt[]{center,A,B});need(faces.size()<=6000);}
   }
  }
  need(!faces.isEmpty()&&sum.equals(new F(expected)));
  Set<E> es=new LinkedHashSet<>();for(Pt[] t:faces)for(int j=0;j<3;j++)need(es.add(new E(t[j],t[(j+1)%3])));
  List<E> boundary=new ArrayList<>();for(E e:es)if(!es.contains(e.rev()))boundary.add(e);
  return new Slabs(faces,boundary,expected);
 }
 static double[] point(Pt p,double h){return new double[]{p.x.value()/10000,h,p.z.value()/10000};}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  need(cmd.h>=100&&cmd.h<=40000);Slabs s=dissect(cmd.loops);int genus=cmd.loops.size()-1,N=2*(s.faces.size()+s.boundary.size());need(N>=4&&N<=20000);
  double H=cmd.h/10000.;double[] lo={Double.POSITIVE_INFINITY,0,Double.POSITIVE_INFINITY},hi={Double.NEGATIVE_INFINITY,H,Double.NEGATIVE_INFINITY};
  for(long[] p:cmd.loops.get(0)){double x=p[0]/10000.,z=p[1]/10000.;lo[0]=Math.min(lo[0],x);lo[2]=Math.min(lo[2],z);hi[0]=Math.max(hi[0],x);hi[2]=Math.max(hi[2],z);}
  GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(Pt[] f:s.faces){double[] a=point(f[0],0),b=point(f[1],0),c=point(f[2],0),A=point(f[0],H),B=point(f[1],H),C=point(f[2],H);
   g.tri(a,b,c,new double[][]{GlbPolygon063.uv(a,lo,hi),GlbPolygon063.uv(b,lo,hi),GlbPolygon063.uv(c,lo,hi)});g.tri(A,C,B,new double[][]{GlbPolygon063.uv(A,lo,hi),GlbPolygon063.uv(C,lo,hi),GlbPolygon063.uv(B,lo,hi)});
  }
  for(E e:s.boundary){double[] a=point(e.a,0),b=point(e.a,H),c=point(e.b,H),d=point(e.b,0);g.tri(a,b,c,new double[][]{{0,0},{0,1},{1,1}});g.tri(a,c,d,new double[][]{{0,0},{1,1},{1,0}});}
  Map<String,Integer> edges=new HashMap<>();Map<String,Map<String,Set<String>>> links=new HashMap<>();double volume=0;
  for(double[][] t:g.triangles){double[] v=GlbLathe063.cross(t[1],t[2]);volume+=(t[0][0]*v[0]+t[0][1]*v[1]+t[0][2]*v[2])/6;
   for(int j=0;j<3;j++){String a=RadialGoal068.key(t[j]),b=RadialGoal068.key(t[(j+1)%3]),c=RadialGoal068.key(t[(j+2)%3]);need(!a.equals(b));edges.put(a+"|"+b,edges.getOrDefault(a+"|"+b,0)+1);SolidBoolean067.addLink(links,a,b,c);}
  }
  double expected=s.area/2e8*H;need(g.b.position()==g.b.capacity()&&Math.abs(volume-expected)<=Math.max(1e-9,expected*1e-6)&&links.size()-edges.size()/2+N==2-2*genus);
  for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");need(e.getValue()==1&&edges.getOrDefault(z[1]+"|"+z[0],0)==1);}
  for(Map<String,Set<String>> link:links.values()){for(Set<String> a:link.values())need(a.size()==2);Set<String> seen=new HashSet<>();ArrayDeque<String> todo=new ArrayDeque<>();String start=link.keySet().iterator().next();todo.add(start);seen.add(start);while(!todo.isEmpty())for(String v:link.get(todo.remove()))if(seen.add(v))todo.add(v);need(seen.size()==link.size());}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob exact independent polygonal holes\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_z_otworami\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"solid\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());byte[] data=out.array();File f=File.createTempFile("multi-outline-",".glb",cache);
  try{GlbFit062.write(f,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[0]-(hi[0]-lo[0]))<1e-6&&Math.abs(m.dims[1]-H)<1e-6&&Math.abs(m.dims[2]-(hi[2]-lo[2]))<1e-6);
   JSONArray loops=new JSONArray();for(List<long[]> loop:cmd.loops)loops.put(GlbHollowOutline067.arr(loop));
   JSONObject report=new JSONObject().put("outlines_cm",loops).put("height_cm",cmd.h/100.).put("dimensions_m",GlbFit062.array(m.dims)).put("triangles",N).put("volume_m3",volume).put("area_m2",s.area/2e8).put("holes",genus).put("genus",genus).put("edge_manifold",true).put("vertex_manifold",true).put("model_invoked",false).put("glb_sha256",ArtifactPhoto.sha(data));
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem jedną bryłę z %d niezależnymi otworami na wylot, %d trójkątów. Wysokość %.2f cm, pole materiału %.4f m². Sprawdziłem objętość, połączenia i zamkniętą geometrycznie powierzchnię materiału, bez sztucznych ścian wewnętrznych. Rzeczywisty GLB z UV i podglądem w ZIP; bez obliczeń wytrzymałości.",genus,N,cmd.h/100.,s.area/2e8);return r;
  }finally{f.delete();}
 }
}
