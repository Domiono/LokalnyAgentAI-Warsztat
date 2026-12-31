package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbBezierSweep066 {
 static final String BAD="Nie utworzyłem zakrzywionej bryły. Podaj cztery punkty kontrolne X/Y/Z w cm, promień 1–30 cm, gładką trasę bez ciasnych skrętów i zbliżeń do siebie. W glTF Y to góra.",LEAD="zbuduj bryle po krzywej:",N="[0-9]{1,3}(?:[.,][0-9]{1,2})?";
 static final int S=16,SEG=32;
 static class Cmd{List<double[]> p=new ArrayList<>();double R;}
 static double num(String s){return Double.parseDouble(s.replace(',','.'))/100;}
 static Cmd request(String text){String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");if(!t.startsWith(LEAD))return null;if(t.length()>400)return new Cmd();Matcher m=Pattern.compile("(.+) cm promien ("+N+") cm").matcher(t.substring(LEAD.length()).trim());if(!m.matches())return new Cmd();Cmd cmd=new Cmd();Pattern pat=Pattern.compile("\\s*(-?"+N+")\\s*/\\s*(-?"+N+")\\s*/\\s*(-?"+N+")\\s*");for(String row:m.group(1).split(";",-1)){Matcher r=pat.matcher(row);if(!r.matches())return new Cmd();cmd.p.add(new double[]{num(r.group(1)),num(r.group(2)),num(r.group(3))});}cmd.R=num(m.group(2));return cmd;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double length(double[] a){return Math.sqrt(dot(a,a));}
 static double[] mul(double[] a,double v){return new double[]{a[0]*v,a[1]*v,a[2]*v};}
 static double[] add(double[] a,double[] b){return new double[]{a[0]+b[0],a[1]+b[1],a[2]+b[2]};}
 static double[] sub(double[] a,double[] b){return GlbLathe063.sub(a,b);}
 static double[] cross(double[] a,double[] b){return GlbLathe063.cross(a,b);}
 static double[] unit(double[] a)throws IOException{double n=length(a);need(n>=1e-10);return mul(a,1/n);}
 static double[] uv(int j){return new double[]{.5+.5*Math.cos(2*Math.PI*j/S),.5+.5*Math.sin(2*Math.PI*j/S)};}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  need(cmd.p.size()==4&&cmd.R>=.01&&cmd.R<=.3);double R=cmd.R;double[][] p=cmd.p.toArray(new double[0][]);for(double[] a:p)for(double x:a)need(Math.abs(x)+R<=4);
  double[][] centers=new double[SEG+1][3],tangents=new double[SEG+1][3];double[] arc=new double[SEG+1];
  for(int i=0;i<=SEG;i++){double u=i/(double)SEG,v=1-u;double[] c=new double[3],t=new double[3];for(int j=0;j<3;j++){c[j]=v*v*v*p[0][j]+3*v*v*u*p[1][j]+3*v*u*u*p[2][j]+u*u*u*p[3][j];t[j]=3*v*v*(p[1][j]-p[0][j])+6*v*u*(p[2][j]-p[1][j])+3*u*u*(p[3][j]-p[2][j]);}t=unit(t);if(i>0){double d=length(sub(c,centers[i-1])),a=Math.max(-1,Math.min(1,dot(t,tangents[i-1]))),s=Math.sqrt(Math.max(0,(1-a)/2));need(d>=1e-5&&a>=.8&&(s<=1e-9||d/(2*s)>=2*R));arc[i]=arc[i-1]+d;}centers[i]=c;tangents[i]=t;}
  need(arc[SEG]>=4*R);for(int i=0;i<=SEG;i++)for(int j=0;j<i;j++)need(arc[i]-arc[j]<=4*R||length(sub(centers[i],centers[j]))>=2.2*R);
  double[] axis={1,0,0};for(double[] a:new double[][]{{0,1,0},{0,0,1}})if(Math.abs(dot(a,tangents[0]))<Math.abs(dot(axis,tangents[0])))axis=a;
  double[] n=unit(cross(tangents[0],axis));double[][][] rings=new double[SEG+1][S][3];
  for(int i=0;i<=SEG;i++){double[] t=tangents[i];n=unit(sub(n,mul(t,dot(n,t))));double[] b=unit(cross(t,n));for(int j=0;j<S;j++)rings[i][j]=add(centers[i],add(mul(n,R*Math.cos(2*Math.PI*j/S)),mul(b,R*Math.sin(2*Math.PI*j/S))));}
  int count=2*S*(SEG+1);GlbLathe063.Geometry g=new GlbLathe063.Geometry(count);
  for(int i=0;i<SEG;i++){double[][] a=rings[i],b=rings[i+1];double v0=arc[i]/arc[SEG],v1=arc[i+1]/arc[SEG];for(int j=0;j<S;j++){int k=(j+1)%S;double u0=j/(double)S,u1=(j+1)/(double)S;g.tri(a[j],a[k],b[k],new double[][]{{u0,v0},{u1,v0},{u1,v1}});g.tri(a[j],b[k],b[j],new double[][]{{u0,v0},{u1,v1},{u0,v1}});}}
  for(int i:new int[]{0,SEG})for(int j=0;j<S;j++){int k=(j+1)%S,a=i==0?k:j,b=i==0?j:k;g.tri(centers[i],rings[i][a],rings[i][b],new double[][]{{.5,.5},uv(a),uv(b)});}
  double vol=0;Map<String,Integer> edges=new HashMap<>();for(double[][] t:g.triangles){vol+=dot(t[0],cross(t[1],t[2]))/6;for(int i=0;i<3;i++){String key=GlbLoft065.point(t[i])+"|"+GlbLoft065.point(t[(i+1)%3]);edges.put(key,edges.containsKey(key)?edges.get(key)+1:1);}}
  need(vol>1e-12&&g.b.position()==g.b.capacity());for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");Integer rev=edges.get(z[1]+"|"+z[0]);need(e.getValue()==1&&rev!=null&&rev==1);}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob cubic Bezier sweep\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_krzywa\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"sweep\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",count*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("bezier-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}need(m.triangles==count);GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray points=new JSONArray();for(double[] a:p)points.put(GlbFit062.array(a));
   JSONObject report=new JSONObject().put("control_points_m",points).put("radius_m",R).put("segments",SEG).put("sectors",S).put("sampled_length_m",arc[SEG]).put("triangles",count).put("edge_pairs",edges.size()/2).put("signed_volume_m3",vol).put("dimensions_m",GlbFit062.array(m.dims)).put("closed_geometric_edge_manifold",true).put("notes","Cubic Bezier sampled for smooth centerline; transported circular frame and caps, flat normals/UV. Conservative sampled clearance/curvature checks, not continuous intersection or mechanical strength proof.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem zakrzywioną bryłę po przestrzennej krzywej Béziera: przybliżona długość %.1f cm, promień %.2f cm, %d trójkątów. Zamknięte końce i sprawdzone pary krawędzi. GLB z UV i podglądem; sprawdzenie prześwitu dotyczy próbkowanej krzywej, nie całej fizyki.",arc[SEG]*100,R*100,count);return r;
  }finally{file.delete();}
 }
}
