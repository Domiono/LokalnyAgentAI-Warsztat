package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbTube064{
 static final String BAD="Nie utworzyłem rury. Podaj 2–10 punktów X/Z w cm, odcinki prostopadłe, promień 1–30 cm, ściankę 0,2–10 cm; każdy odcinek co najmniej cztery promienie, bez nakładania.",LEAD="zbuduj rure po trasie:",NUM="[0-9]{1,3}(?:[.,][0-9]{1,2})?";
 static class Cmd{List<long[]> points;long R,W;Cmd(List<long[]> p,long r,long w){points=p;R=r;W=w;}}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;Cmd bad=new Cmd(Collections.emptyList(),0,0);
  Matcher m=Pattern.compile("(.{5,350}) cm promien ("+NUM+") cm scianka ("+NUM+") cm").matcher(t.substring(LEAD.length()).trim());if(!m.matches())return bad;
  List<long[]> p=new ArrayList<>();for(String row:m.group(1).split(";",-1)){Matcher a=Pattern.compile("(-?"+NUM+")\\s*/\\s*(-?"+NUM+")").matcher(row.trim());if(!a.matches())return bad;p.add(new long[]{GlbPolygon063.cm(a.group(1)),GlbPolygon063.cm(a.group(2))});}
  return new Cmd(p,GlbPolygon063.cm(m.group(2)),GlbPolygon063.cm(m.group(3)));
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static void quad(GlbLathe063.Geometry g,double[] a,double[] b,double[] c,double[] d,boolean rev,double u0,double u1,double v0,double v1)throws Exception{
  double[][] p={a,b,c,d},uv={{u0,v0},{u0,v1},{u1,v1},{u1,v0}};for(int[] f:new int[][]{{0,1,2},{0,2,3}}){int x=rev?f[2]:f[0],y=f[1],z=rev?f[0]:f[2];g.tri(p[x],p[y],p[z],new double[][]{uv[x],uv[y],uv[z]});}
 }
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  List<long[]> p=cmd.points;long R=cmd.R,W=cmd.W,length=0;int n=p.size(),S=16;
  need(n>=2&&n<=10&&R>=100&&R<=3000&&W>=20&&W<=1000&&R-W>=50);
  Set<String> seen=new HashSet<>();for(long[] a:p)need(Math.abs(a[0])+R<=40000&&Math.abs(a[1])+R<=40000&&seen.add(a[0]+"/"+a[1]));
  List<long[]> dirs=new ArrayList<>(),rects=new ArrayList<>();
  for(int i=1;i<n;i++){long[] a=p.get(i-1),b=p.get(i);long dx=b[0]-a[0],dz=b[1]-a[1],L=Math.abs(dx)+Math.abs(dz);need((dx==0)!=(dz==0)&&L>=4*R);long[] d={dx/L,dz/L};
   if(!dirs.isEmpty()){long[] prev=dirs.get(dirs.size()-1);need(d[0]*prev[0]+d[1]*prev[1]==0);}
   long[] q={Math.min(a[0],b[0])-R,Math.max(a[0],b[0])+R,Math.min(a[1],b[1])-R,Math.max(a[1],b[1])+R};
   for(int j=0;j<rects.size()-1;j++){long[] v=rects.get(j);need(!(Math.min(q[1],v[1])>=Math.max(q[0],v[0])&&Math.min(q[3],v[3])>=Math.max(q[2],v[2])));}
   dirs.add(d);rects.add(q);length+=L;
  }
  double[][][][] rings=new double[n][2][S][3];
  for(int i=0;i<n;i++){long[] a=p.get(i);long dx,dz;if(i==0){dx=dirs.get(0)[0];dz=dirs.get(0)[1];}else if(i==n-1){dx=dirs.get(i-1)[0];dz=dirs.get(i-1)[1];}else{dx=dirs.get(i-1)[0]+dirs.get(i)[0];dz=dirs.get(i-1)[1]+dirs.get(i)[1];}
   for(int k=0;k<2;k++){long r=k==0?R:R-W;for(int j=0;j<S;j++){double angle=2*Math.PI*j/S;rings[i][k][j]=new double[]{(a[0]-dz*r*Math.cos(angle))/10000.,(R+r*Math.sin(angle))/10000.,(a[1]+dx*r*Math.cos(angle))/10000.};}}
  }
  int N=64*n;GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);
  for(int i=0;i<n-1;i++)for(int j=0;j<S;j++){int k=(j+1)%S;for(int v=0;v<2;v++)quad(g,rings[i][v][j],rings[i+1][v][j],rings[i+1][v][k],rings[i][v][k],v==1,j/(double)S,(j+1)/(double)S,i/(double)(n-1),(i+1)/(double)(n-1));}
  for(int i:new int[]{0,n-1})for(int j=0;j<S;j++){int k=(j+1)%S;quad(g,rings[i][0][j],rings[i][0][k],rings[i][1][k],rings[i][1][j],i!=0,0,1,0,1);}
  need(g.b.position()==g.b.capacity());
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob hollow miter tube\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"rura\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File file=File.createTempFile("tube-",".glb",cache);
  try{GlbFit062.write(file,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(file)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles!=N||Math.abs(m.dims[1]-2*R/10000.)>1e-6||Math.abs(m.lo[1])>1e-6)throw new IOException(BAD);
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);JSONArray points=new JSONArray();for(long[] a:p)points.put(new JSONArray().put(a[0]/100.).put(a[1]/100.));
   JSONObject report=new JSONObject().put("path_cm",points).put("radius_cm",R/100.).put("wall_cm",W/100.).put("length_cm",length/100.).put("triangles",N).put("sectors",S).put("open_ends",true).put("dimensions_m",GlbFit062.array(m.dims));
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem pustą rurę po własnej trasie: %d odcinki, %d trójkątów, ścianka %.2f cm. Otwarte końce, ostre złącza pod kątem prostym, rzeczywisty GLB i podgląd w ZIP. Nie sprawdzałem przepływu ani fizyki.",n-1,N,W/100.);return r;
  }finally{file.delete();}
 }
}
