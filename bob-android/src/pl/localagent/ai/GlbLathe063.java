package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbLathe063{
 static final String BAD="Nie utworzyłem bryły obrotowej. Podaj 2–12 par wysokość/promień w cm, od wysokości 0, rosnąco; promień 1–200 cm, wysokość do 400 cm.",LEAD="utworz bryle obrotowa:";
 static double[][] request(String t){
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!s.startsWith(LEAD))return null;
  String b=s.substring(LEAD.length()).trim();if(!b.endsWith(" cm")||b.length()>300)return new double[0][];
  String[] rows=b.substring(0,b.length()-3).split(";",-1);if(rows.length<2||rows.length>12)return new double[0][];
  double[][] p=new double[rows.length][2];for(int i=0;i<rows.length;i++){Matcher m=Pattern.compile("([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*/\\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?)").matcher(rows[i].trim());if(!m.matches())return new double[0][];for(int j=0;j<2;j++)p[i][j]=Double.parseDouble(m.group(j+1).replace(',','.'))/100;}return p;
 }
 static double[] sub(double[] a,double[] b){return new double[]{a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
 static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 static class Geometry{
  final ByteBuffer b;final List<double[][]> triangles=new ArrayList<>();final double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
  Geometry(int n){b=ByteBuffer.allocate(n*3*32).order(ByteOrder.LITTLE_ENDIAN);}
  void tri(double[] a,double[] c,double[] d,double[][] uv)throws Exception{
   double[] n=cross(sub(c,a),sub(d,a));double norm=Math.sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(norm<=1e-14)throw new IOException(BAD);
   double[][] pts={a,c,d},out=new double[3][3];
   for(int i=0;i<3;i++){for(int k=0;k<3;k++){float v=(float)pts[i][k];out[i][k]=v;low[k]=Math.min(low[k],v);high[k]=Math.max(high[k],v);b.putFloat(v);}for(int k=0;k<3;k++)b.putFloat((float)(n[k]/norm));for(double v:uv[i])b.putFloat((float)v);}triangles.add(out);
  }
 }
 static double[] uv(double[] p,double r){return new double[]{.5+p[0]/(2*r),.5+p[2]/(2*r)};}
 static GlbFit062.Result build(File cache,double[][] profile)throws Exception{return build(cache,profile,null);}
 static GlbFit062.Result build(File cache,double[][] profile,Double wall)throws Exception{
  if(profile.length<2||profile.length>12||profile[0][0]!=0)throw new IOException(BAD);
  for(int i=0;i<profile.length;i++){double h=profile[i][0],r=profile[i][1];if(!(h>=0&&h<=4&&r>=.01&&r<=2)||i>0&&h-profile[i-1][0]<.001-1e-10)throw new IOException(BAD);}
  double[][] original=profile;double H=profile[profile.length-1][0];List<double[]> inner=new ArrayList<>();
  if(wall!=null){
   if(!(wall>=.005&&wall<=.20&&H-wall>=.001))throw new IOException(BAD);
   for(double[] p:profile)if(p[1]-wall<.01)throw new IOException(BAD);
   for(int k=0;k<profile.length-1;k++){double[] a=profile[k],b=profile[k+1];if(a[0]<=wall&&wall<=b[0]){inner.add(new double[]{wall,a[1]+(b[1]-a[1])*(wall-a[0])/(b[0]-a[0])-wall});break;}}
   for(double[] p:profile)if(p[0]>wall+1e-10)inner.add(new double[]{p[0],p[1]-wall});
   for(int k=1;k<inner.size();k++)if(inner.get(k)[0]-inner.get(k-1)[0]<.001-1e-10)throw new IOException(BAD);
   List<double[]> all=new ArrayList<>(Arrays.asList(profile));for(int k=inner.size()-1;k>=0;k--)all.add(inner.get(k));profile=all.toArray(new double[0][]);
  }
  int S=32,L=profile.length,N=2*L*S;double[][][] rings=new double[L][S][3];
  for(int k=0;k<L;k++)for(int i=0;i<S;i++){double a=2*Math.PI*i/S;double r=profile[k][1];rings[k][i]=new double[]{r*Math.cos(a),profile[k][0],r*Math.sin(a)};}
  Geometry g=new Geometry(N);
  for(int k=0;k<L-1;k++)for(int i=0;i<S;i++){int j=(i+1)%S;double u0=(double)i/S,u1=(double)(i+1)/S,v0=wall==null?profile[k][0]/H:(double)k/(L-1),v1=wall==null?profile[k+1][0]/H:(double)(k+1)/(L-1);
   g.tri(rings[k][i],rings[k+1][i],rings[k+1][j],new double[][]{{u0,v0},{u0,v1},{u1,v1}});
   g.tri(rings[k][i],rings[k+1][j],rings[k][j],new double[][]{{u0,v0},{u1,v1},{u1,v0}});
  }
  for(int i=0;i<S;i++){int j=(i+1)%S;double r=profile[0][1];g.tri(new double[]{0,0,0},rings[0][i],rings[0][j],new double[][]{{.5,.5},uv(rings[0][i],r),uv(rings[0][j],r)});
   r=profile[L-1][1];g.tri(new double[]{0,profile[L-1][0],0},rings[L-1][j],rings[L-1][i],new double[][]{{.5,.5},uv(rings[L-1][j],r),uv(rings[L-1][i],r)});}
  if(g.b.position()!=g.b.capacity())throw new IOException(BAD);
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob radial profile\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_obrotowa\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File f=File.createTempFile("radial-",".glb",cache);
  try{
   GlbFit062.write(f,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles!=N||Math.abs(m.dims[1]-H)>1e-6||Math.abs(m.lo[1])>1e-8)throw new IOException(BAD);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray profileJson=new JSONArray();for(double[] p:original)profileJson.put(GlbFit062.array(p));
   JSONObject report=new JSONObject().put("profile_m",profileJson).put("sectors",S).put("triangles",N).put("dimensions_m",GlbFit062.array(m.dims)).put("min_y_m",m.lo[1]).put("solid_capped",wall==null);if(wall!=null){JSONArray innerJson=new JSONArray();for(double[] p:inner)innerJson.put(GlbFit062.array(p));report.put("open_mouth",true).put("radial_wall_m",wall).put("bottom_m",wall).put("inner_profile_m",innerJson);}
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",data);GlbFit062.zip(z,"preview.png",r.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem bryłę obrotową z własnego profilu: %d trójkątów, średnica %.1f cm, wysokość %.1f cm. Zamknięta pełna bryła, nie puste naczynie. Rzeczywista geometria GLB z normalnymi i UV; podgląd uproszczony. Pobierz ZIP z modelem i pomiarami.",N,m.dims[0]*100,m.dims[1]*100);
   if(wall!=null)r.answer=String.format(Locale.ROOT,"Utworzyłem otwarte naczynie z profilu: %d trójkątów, średnica %.1f cm, wysokość %.1f cm. Ścianka promieniowa i dno %.1f cm. Rzeczywisty GLB z wnętrzem, normalnymi i UV. Pobierz ZIP z modelem i pomiarami.",N,m.dims[0]*100,m.dims[1]*100,wall*100);
   return r;
  }finally{f.delete();}
 }
}
