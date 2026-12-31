package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbWallOpen065 {
 static final String BAD="Nie utworzyłem ściany. Podaj wymiary w cm (szer. × wys. × gr.), 1–8 nieprzecinających się otworów x/y/szer./wys. od lewego dolnego rogu; drzwi mogą zaczynać się od y=0, inne krawędzie zostaw co najmniej 2 cm.",LEAD="zbuduj sciane z otworami:",N="[0-9]{1,3}(?:[.,][0-9]{1,2})?";
 static class Cmd{long[] dim;List<long[]> holes=new ArrayList<>();}
 static long num(String s){return Math.round(Double.parseDouble(s.replace(',','.'))*100);}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;if(t.length()>500)return new Cmd();
  Matcher m=Pattern.compile("("+N+")\\s*[x×]\\s*("+N+")\\s*[x×]\\s*("+N+") cm otwory: (.+) cm").matcher(t.substring(LEAD.length()).trim());if(!m.matches())return new Cmd();
  Cmd cmd=new Cmd();cmd.dim=new long[]{num(m.group(1)),num(m.group(2)),num(m.group(3))};
  Pattern pat=Pattern.compile("\\s*("+N+")\\s*/\\s*("+N+")\\s*/\\s*("+N+")\\s*/\\s*("+N+")\\s*");
  for(String row:m.group(4).split(";",-1)){Matcher r=pat.matcher(row);if(!r.matches())return new Cmd();cmd.holes.add(new long[]{num(r.group(1)),num(r.group(2)),num(r.group(3)),num(r.group(4))});}return cmd;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double[] point(long W,long T,long x,long y,int z){return new double[]{(x-W/2.)/10000,y/10000.,z*T/20000.};}
 static void quad(GlbLathe063.Geometry g,long W,long H,long T,double[][] p)throws Exception{
  double[] n=GlbLathe063.cross(GlbLathe063.sub(p[1],p[0]),GlbLathe063.sub(p[2],p[0]));double len=Math.sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);need(len>1e-14);
  double[][] uv=new double[4][2];for(int i=0;i<4;i++){double[] v=p[i];uv[i]=new double[]{Math.abs(n[0]/len)>.5?(v[2]*10000/T+.5):(v[0]*10000+W/2.)/W,Math.abs(n[1]/len)>.5?(v[2]*10000/T+.5):v[1]*10000/H};}
  g.tri(p[0],p[1],p[2],new double[][]{uv[0],uv[1],uv[2]});g.tri(p[0],p[2],p[3],new double[][]{uv[0],uv[2],uv[3]});
 }
 static String key(double[] p){return (p[0]==0?"0":Float.toHexString((float)p[0]))+","+(p[1]==0?"0":Float.toHexString((float)p[1]))+","+(p[2]==0?"0":Float.toHexString((float)p[2]));}
 static boolean on(boolean[][] cells,int i,int j){return i>=0&&j>=0&&i<cells.length&&j<cells[0].length&&cells[i][j];}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  need(cmd.dim!=null&&cmd.holes.size()>=1&&cmd.holes.size()<=8);long W=cmd.dim[0],H=cmd.dim[1],T=cmd.dim[2];need(W>=2000&&W<=80000&&H>=2000&&H<=60000&&T>=200&&T<=10000);
  TreeSet<Long> X=new TreeSet<>(),Y=new TreeSet<>();X.add(0L);X.add(W);Y.add(0L);Y.add(H);long area=W*H;
  for(int i=0;i<cmd.holes.size();i++){long[] a=cmd.holes.get(i);long x=a[0],y=a[1],w=a[2],h=a[3];need(x>=200&&(y==0||y>=200)&&w>=200&&h>=200&&x+w<=W-200&&y+h<=H-200);for(int k=0;k<i;k++){long[] v=cmd.holes.get(k);need(!(Math.min(v[0]+v[2],x+w)+200>Math.max(v[0],x)&&Math.min(v[1]+v[3],y+h)+200>Math.max(v[1],y)));}X.add(x);X.add(x+w);Y.add(y);Y.add(y+h);area-=w*h;}
  Long[] xs=X.toArray(new Long[0]),ys=Y.toArray(new Long[0]);boolean[][] cells=new boolean[xs.length-1][ys.length-1];int N=0;
  for(int i=0;i<cells.length;i++)for(int j=0;j<cells[0].length;j++){boolean visible=true;for(long[] a:cmd.holes)if(a[0]<=xs[i]&&xs[i+1]<=a[0]+a[2]&&a[1]<=ys[j]&&ys[j+1]<=a[1]+a[3])visible=false;cells[i][j]=visible;}
  for(int i=0;i<cells.length;i++)for(int j=0;j<cells[0].length;j++)if(cells[i][j]){N+=4;if(!on(cells,i-1,j))N+=2;if(!on(cells,i+1,j))N+=2;if(!on(cells,i,j-1))N+=2;if(!on(cells,i,j+1))N+=2;}
  GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int i=0;i<cells.length;i++)for(int j=0;j<cells[0].length;j++)if(cells[i][j]){
   long l=xs[i],r=xs[i+1],b=ys[j],t=ys[j+1];
   double[] lb=point(W,T,l,b,1),rb=point(W,T,r,b,1),rt=point(W,T,r,t,1),lt=point(W,T,l,t,1),LB=point(W,T,l,b,-1),RB=point(W,T,r,b,-1),RT=point(W,T,r,t,-1),LT=point(W,T,l,t,-1);
   quad(g,W,H,T,new double[][]{lb,rb,rt,lt});quad(g,W,H,T,new double[][]{RB,LB,LT,RT});
   if(!on(cells,i-1,j))quad(g,W,H,T,new double[][]{LB,lb,lt,LT});
   if(!on(cells,i+1,j))quad(g,W,H,T,new double[][]{rb,RB,RT,rt});
   if(!on(cells,i,j-1))quad(g,W,H,T,new double[][]{LB,RB,rb,lb});
   if(!on(cells,i,j+1))quad(g,W,H,T,new double[][]{lt,rt,RT,LT});
  }
  double volume=0;Map<String,Integer> edges=new HashMap<>();for(double[][] t:g.triangles){double[] a=t[0],b=t[1],c=t[2],v=GlbLathe063.cross(b,c);volume+=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])/6;for(int i=0;i<3;i++){String key=key(t[i])+"|"+key(t[(i+1)%3]);edges.put(key,edges.containsKey(key)?edges.get(key)+1:1);}}
  double expect=area*T/1e12;need(Math.abs(volume-expect)<=Math.max(1e-8,expect*1e-6)&&g.b.position()==g.b.capacity());for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");Integer rev=edges.get(z[1]+"|"+z[0]);need(e.getValue()==1&&rev!=null&&rev==1);}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob wall with arbitrary rectangular openings\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"sciana_z_otworami\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"wall\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.5,0.45,0.4,1],\"roughnessFactor\":0.85,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("wall-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[0]-W/10000.)<=1e-6&&Math.abs(m.dims[1]-H/10000.)<=1e-6&&Math.abs(m.dims[2]-T/10000.)<=1e-6);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray openings=new JSONArray();for(long[] q:cmd.holes){JSONArray v=new JSONArray();for(long e:q)v.put(e/100.);openings.put(v);}
   JSONObject report=new JSONObject().put("wall_cm",new JSONArray().put(W/100.).put(H/100.).put(T/100.)).put("openings_cm",openings).put("triangles",N).put("volume_m3",volume).put("edge_pairs",edges.size()/2).put("closed_geometric_edge_manifold",true).put("notes","Through rectangular openings. No structural load or collision guarantee.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem ścianę z %d rzeczywistymi otworami na wylot, %d trójkątów. Wymiary i objętość materiału sprawdzone, zamknięta powierzchnia ze ścianami wewnętrznymi otworów. ZIP zawiera GLB i podgląd. Nie sprawdzałem nośności.",cmd.holes.size(),N);return r;
  }finally{file.delete();}
 }
}
