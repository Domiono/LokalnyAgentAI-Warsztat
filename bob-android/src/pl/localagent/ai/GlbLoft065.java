package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbLoft065 {
 static final String BAD="Nie utworzyłem bryły z przekrojów. Podaj 2–10 przekrojów od wysokości 0 cm, rosnąco; prostokąt, owal/elipsę lub okrąg; szerokość i głębokość 2–400 cm, opcjonalny środek X/Z, wysokość maks. 400 cm.",LEAD="utworz bryle z przekrojow:",NUM="[0-9]{1,3}(?:[.,][0-9]{1,2})?";
 static final int S=16;
 static class Section {String kind; double h,w,d,x,z; Section(String kind,double h,double w,double d,double x,double z){this.kind=kind;this.h=h;this.w=w;this.d=d;this.x=x;this.z=z;}}
 static class Cmd {List<Section> sections=new ArrayList<>();}
 static double num(String str){return str==null?0:Double.parseDouble(str.replace(',','.'));}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;Cmd cmd=new Cmd();if(t.length()>1000)return cmd;
  Pattern pat=Pattern.compile("(?:na\\s+)?("+NUM+") cm (prostokat|owal|elipsa|okrag) ("+NUM+")\\s*[x×]\\s*("+NUM+") cm(?: srodek (-?"+NUM+")\\s*/\\s*(-?"+NUM+") cm)?");
  for(String row:t.substring(LEAD.length()).trim().split(";",-1)){Matcher m=pat.matcher(row.trim());if(!m.matches())return new Cmd();cmd.sections.add(new Section(m.group(2),num(m.group(1)),num(m.group(3)),num(m.group(4)),num(m.group(5)),num(m.group(6))));}return cmd;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double[][] ring(Section p){double[][] r=new double[S][3];for(int i=0;i<S;i++){double x,z;if(p.kind.equals("prostokat")){double t=(i%4)/4.;double[][] q={{p.w/2,-p.d/2+p.d*t},{p.w/2-p.w*t,p.d/2},{-p.w/2,p.d/2-p.d*t},{-p.w/2+p.w*t,-p.d/2}};x=q[i/4][0];z=q[i/4][1];}else{double a=-Math.PI/4+2*Math.PI*i/S;x=p.w/2*Math.cos(a);z=p.d/2*Math.sin(a);}r[i]=new double[]{(p.x+x)/100,p.h/100,(p.z+z)/100};}return r;}
 static double[] uv(double[] p,Section q){return new double[]{.5+(p[0]-q.x/100)*100/q.w,.5+(p[2]-q.z/100)*100/q.d};}
 static String point(double[] p){return (p[0]==0?"0":Float.toHexString((float)p[0]))+","+(p[1]==0?"0":Float.toHexString((float)p[1]))+","+(p[2]==0?"0":Float.toHexString((float)p[2]));}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  List<Section> p=cmd.sections;int n=p.size();need(n>=2&&n<=10&&p.get(0).h==0);
  for(int i=0;i<n;i++){Section a=p.get(i);need(a.h>=0&&a.h<=400&&a.w>=2&&a.w<=400&&a.d>=2&&a.d<=400&&Math.abs(a.x)+a.w/2<=400&&Math.abs(a.z)+a.d/2<=400&&(!a.kind.equals("okrag")||Math.abs(a.w-a.d)<=1e-8));if(i>0)need(a.h-p.get(i-1).h>=1-1e-8);}
  double H=p.get(n-1).h/100;int N=2*S*n;double[][][] rings=new double[n][][];for(int i=0;i<n;i++)rings[i]=ring(p.get(i));GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int k=0;k<n-1;k++){double[][] a=rings[k],b=rings[k+1];double y0=p.get(k).h/(H*100),y1=p.get(k+1).h/(H*100);for(int i=0;i<S;i++){int j=(i+1)%S;double u0=i/(double)S,u1=(i+1)/(double)S;g.tri(a[i],b[i],b[j],new double[][]{{u0,y0},{u0,y1},{u1,y1}});g.tri(a[i],b[j],a[j],new double[][]{{u0,y0},{u1,y1},{u1,y0}});}}
  for(int k:new int[]{0,n-1}){Section q=p.get(k);double[][] r=rings[k];double[] centre={q.x/100,q.h/100,q.z/100};for(int i=0;i<S;i++){int j=(i+1)%S,a=k==0?i:j,b=k==0?j:i;g.tri(centre,r[a],r[b],new double[][]{{.5,.5},uv(r[a],q),uv(r[b],q)});}}
  double volume=0;Map<String,Integer> edges=new HashMap<>();for(double[][] t:g.triangles){double[] a=t[0],b=t[1],c=t[2],v=GlbLathe063.cross(b,c);volume+=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])/6;for(int i=0;i<3;i++){String key=point(t[i])+"|"+point(t[(i+1)%3]);edges.put(key,edges.containsKey(key)?edges.get(key)+1:1);}}
  need(volume>1e-12&&g.b.position()==g.b.capacity());for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");Integer rev=edges.get(z[1]+"|"+z[0]);need(e.getValue()==1&&rev!=null&&rev==1);}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob general cross-section loft\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_z_przekrojow\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"name\":\"loft\",\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("loft-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[1]-H)<1e-6&&Math.abs(m.lo[1])<1e-8);GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray sections=new JSONArray();for(Section q:p)sections.put(new JSONArray().put(q.kind).put(q.h).put(q.w).put(q.d).put(q.x).put(q.z));
   JSONObject report=new JSONObject().put("cross_sections_cm",sections).put("sectors",S).put("triangles",N).put("dimensions_m",GlbFit062.array(m.dims)).put("signed_volume_m3",volume).put("edge_pairs",edges.size()/2).put("closed_geometric_edge_manifold",true).put("notes","Capped 16-sample planar cross-sections, linear connecting triangles, flat normals, UVs. No strength/FEM guarantee.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem własną bryłę z %d przekrojów: %.1f × %.1f × %.1f cm (szer. × gł. × wys.), %d trójkątów. Zamknięte końce i sprawdzone pary krawędzi rzeczywistej geometrii. Uproszczone płaskie normalne, UV i materiał loft. Nie sprawdzałem wytrzymałości. Pobierz ZIP z GLB.",n,100*m.dims[0],100*m.dims[2],100*m.dims[1],N);return r;
  }finally{file.delete();}
 }
}
