package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class SolidBoolean067{
 static final String BAD="Nie utworzyłem pełnej bryły. Podaj wymiary podstawy oraz 1–6 prostokątnych dodawanych lub wycinanych brył, ich wymiary i pozycje X/Y/Z dolnego narożnika od podstawy. Sprawdzam połączenie, rzeczywiste zmiany objętości i zamkniętą powierzchnię bez wewnętrznych ścian.";
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)",S="(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)",D=String.join("\\s*(?:x|×|na)\\s*",N,N,N),POS=String.join("\\s*/\\s*",S,S,S);
 static final Pattern HEAD=Pattern.compile("(?:zrob|zbuduj|stworz) (?:mi )?(?:(?:jedna )?bryle 3d|model 3d (?:z bryly|bryly)) (?:o wymiarach )?"+D+" cm"),OP=Pattern.compile("(dodaj|wytnij) (?:bryle|wneke|otwor|prostopadloscian) (?:o wymiarach )?"+D+" cm od (?:punktu )?"+POS+" cm");
 static class Op{boolean add;long[] p,s;Op(boolean add,long[] p,long[] s){this.add=add;this.p=p;this.s=s;}}
 static long cm(String s){return Math.round(Double.parseDouble(s.replace(',','.'))*100);}
 static List<Op> request(String text){
  String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  String[] lines=t.split("\\.(?=\\s|$)\\s*");Matcher m=HEAD.matcher(lines[0]);if(!m.matches()||lines.length<2)return null;List<Op> out=new ArrayList<>();if(lines.length>7||t.length()>1000)return out;
  out.add(new Op(true,new long[]{0,0,0},new long[]{cm(m.group(1)),cm(m.group(2)),cm(m.group(3))}));
  for(int i=1;i<lines.length;i++){m=OP.matcher(lines[i]);if(!m.matches())return Collections.emptyList();out.add(new Op(m.group(1).equals("dodaj"),new long[]{cm(m.group(5)),cm(m.group(6)),cm(m.group(7))},new long[]{cm(m.group(2)),cm(m.group(3)),cm(m.group(4))}));}
  return out;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Grid {
  final long[][] c;final int[] d;final boolean[] solid;
  Grid(long[][] c){this.c=c;d=new int[]{c[0].length-1,c[1].length-1,c[2].length-1};solid=new boolean[d[0]*d[1]*d[2]];}
  int id(int[] v){for(int i=0;i<3;i++)if(v[i]<0||v[i]>=d[i])return -1;return (v[0]*d[1]+v[1])*d[2]+v[2];}
  int[] point(int i){return new int[]{i/(d[1]*d[2]),i/d[2]%d[1],i%d[2]};}
  int adjacent(int i,int axis,int delta){int[] q=point(i);q[axis]+=delta;return id(q);}
  boolean on(int i){return i>=0&&solid[i];}
  boolean boundary(int i){int[] q=point(i);for(int k=0;k<3;k++)if(q[k]==0||q[k]==d[k]-1)return true;return false;}
  int fill(boolean type,List<Integer> start){boolean[] seen=new boolean[solid.length];ArrayDeque<Integer> q=new ArrayDeque<>();int n=0;for(int i:start)if(!seen[i]){q.add(i);seen[i]=true;n++;}
   while(!q.isEmpty()){int i=q.remove();for(int k=0;k<3;k++)for(int s:new int[]{-1,1}){int j=adjacent(i,k,s);if(j>=0&&!seen[j]&&solid[j]==type){seen[j]=true;q.add(j);n++;}}}return n;}
 }
 static Grid grid(List<Op> ops)throws Exception{
  need(ops.size()>=2&&ops.size()<=7);List<TreeSet<Long>> sets=Arrays.asList(new TreeSet<>(),new TreeSet<>(),new TreeSet<>());
  for(Op op:ops){need(op.p[2]>=0);for(int k=0;k<3;k++){long p=op.p[k],s=op.s[k];need(s>=150&&s<=40000&&Math.abs(p)<=40000&&Math.abs(p+s)<=40000);sets.get(k).add(p);sets.get(k).add(p+s);}}
  long[][] c=new long[3][];for(int k=0;k<3;k++){c[k]=new long[sets.get(k).size()];int i=0;for(long v:sets.get(k))c[k][i++]=v;}Grid g=new Grid(c);
  for(Op op:ops){int change=0,n=0;for(int i=0;i<g.solid.length;i++){int[] q=g.point(i);boolean contains=true;for(int k=0;k<3;k++)contains&=op.p[k]<=c[k][q[k]]&&c[k][q[k]+1]<=op.p[k]+op.s[k];if(contains&&g.solid[i]!=op.add){g.solid[i]=op.add;change++;}if(g.solid[i])n++;}need(change>0&&n>0);}
  int n=0,first=-1;List<Integer> exterior=new ArrayList<>();for(int i=0;i<g.solid.length;i++){if(g.solid[i]){n++;first=i;}else if(g.boundary(i))exterior.add(i);}
  need(first>=0&&g.fill(true,Collections.singletonList(first))==n&&g.fill(false,exterior)==g.solid.length-n);return g;
 }
 static double[] point(long[] p){return new double[]{p[0]/10000.,p[2]/10000.,-p[1]/10000.};}
 static void addLink(Map<String,Map<String,Set<String>>> links,String a,String b,String c){Map<String,Set<String>> m=links.computeIfAbsent(a,x->new HashMap<>());m.computeIfAbsent(b,x->new HashSet<>()).add(c);m.computeIfAbsent(c,x->new HashSet<>()).add(b);}
 static GlbFit062.Result build(File cache,List<Op> ops)throws Exception{
  Grid grid=grid(ops);int N=0;double expect=0;for(int i=0;i<grid.solid.length;i++)if(grid.on(i)){int[] q=grid.point(i);double v=1;for(int k=0;k<3;k++){v*=grid.c[k][q[k]+1]-grid.c[k][q[k]];for(int s:new int[]{-1,1})if(!grid.on(grid.adjacent(i,k,s)))N+=2;}expect+=v/1e12;}
  need(N>=4&&N<=20000);GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int i=0;i<grid.solid.length;i++)if(grid.on(i))for(int k=0;k<3;k++)for(int s:new int[]{-1,1}){if(grid.on(grid.adjacent(i,k,s)))continue;int[] q=grid.point(i);int a=(k+1)%3,b=(k+2)%3;double[][] uv={{0,0},{1,0},{1,1},{0,1}},pts=new double[4][];
   for(int j=0;j<4;j++){long[] p=new long[3];p[k]=grid.c[k][q[k]+(s>0?1:0)];p[a]=grid.c[a][q[a]+(int)uv[j][0]];p[b]=grid.c[b][q[b]+(int)uv[j][1]];pts[j]=point(p);}
   if(s<0){for(int j=0;j<2;j++){double[] tmp=pts[j];pts[j]=pts[3-j];pts[3-j]=tmp;tmp=uv[j];uv[j]=uv[3-j];uv[3-j]=tmp;}}
   g.tri(pts[0],pts[1],pts[2],new double[][]{uv[0],uv[1],uv[2]});g.tri(pts[0],pts[2],pts[3],new double[][]{uv[0],uv[2],uv[3]});
  }
  Map<String,Integer> edges=new HashMap<>();Map<String,Map<String,Set<String>>> links=new HashMap<>();double volume=0;
  for(double[][] t:g.triangles){double[] v=GlbLathe063.cross(t[1],t[2]);volume+=(t[0][0]*v[0]+t[0][1]*v[1]+t[0][2]*v[2])/6;for(int i=0;i<3;i++){String a=GlbWallOpen065.key(t[i]),b=GlbWallOpen065.key(t[(i+1)%3]),c=GlbWallOpen065.key(t[(i+2)%3]);String key=a+"|"+b;edges.put(key,edges.getOrDefault(key,0)+1);addLink(links,a,b,c);}}
  need(Math.abs(volume-expect)<=Math.max(1e-8,expect*1e-6)&&g.b.position()==g.b.capacity());for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");need(e.getValue()==1&&edges.getOrDefault(z[1]+"|"+z[0],0)==1);}
  for(Map<String,Set<String>> link:links.values()){for(Set<String> a:link.values())need(a.size()==2);Set<String> seen=new HashSet<>();ArrayDeque<String> todo=new ArrayDeque<>();String start=link.keySet().iterator().next();todo.add(start);seen.add(start);while(!todo.isEmpty())for(String v:link.get(todo.remove()))if(seen.add(v))todo.add(v);need(seen.size()==link.size());}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob rectilinear CSG\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_z_wycieciami\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"solid\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.35,0.38,0.42,1],\"roughnessFactor\":0.8,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("csg-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}need(m.triangles==N);
   JSONArray operations=new JSONArray();for(Op op:ops){JSONArray p=new JSONArray(),sz=new JSONArray();for(int k=0;k<3;k++){p.put(op.p[k]/100.);sz.put(op.s[k]/100.);}operations.put(new JSONArray().put(op.add?"add":"cut").put(p).put(sz));}
   JSONObject report=new JSONObject().put("operations",operations).put("triangles",N).put("volume_m3",volume).put("dimensions_m",GlbFit062.array(m.dims)).put("edge_manifold",true).put("vertex_manifold",true).put("connected_solid",true).put("no_enclosed_empty_region",true);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem jedną pełną bryłę z dodanymi i wyciętymi prostopadłościanami: %d trójkątów, %.4f m³. Sprawdziłem objętość, połączoną zamkniętą powierzchnię i brak wewnętrznych ścian między pełnymi komórkami. Rzeczywisty GLB i podgląd w ZIP, bez oceny nośności.",N,volume);return r;
  }finally{file.delete();}
 }
}
