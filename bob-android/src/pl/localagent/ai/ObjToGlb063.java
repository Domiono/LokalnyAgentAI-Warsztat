package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class ObjToGlb063{
 static final String BAD="Nie przekonwertowałem OBJ. Wymagam statycznej siatki tekstowej do 2 MB, trójkątów lub płaskich wypukłych czworokątów, poprawnych indeksów i spójnych UV. Nie pobieram MTL ani tekstur.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:przekonwertuj|zamień|zamien)\\s+(?:model\\s+)?OBJ\\s+([A-Za-z0-9_./-]{1,160}\\.obj)\\s+na\\s+GLB\\s+bez\\s+materia(?:ł|l)ów[?!]?|(?:przekonwertuj|zamien)\\s+(?:model\\s+)?OBJ\\s+([A-Za-z0-9_./-]{1,160}\\.obj)\\s+na\\s+GLB\\s+bez\\s+materialow[?!]?").matcher(t.trim());return m.matches()?(m.group(1)!=null?m.group(1):m.group(2)):null;}
 static double[] numbers(String[] a,int n)throws Exception{
  if(a.length!=n+1)throw new IOException(BAD);double[] out=new double[n];
  for(int i=1;i<a.length;i++){if(!a[i].matches("[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?"))throw new IOException(BAD);double x=Double.parseDouble(a[i]);if(!Double.isFinite(x)||Math.abs(x)>4000)throw new IOException(BAD);out[i-1]=x;}return out;
 }
 static int[] refs(String token,int[] counts)throws Exception{
  if(!token.matches("-?[0-9]{1,8}(?:/(?:-?[0-9]{1,8})?(?:/-?[0-9]{1,8})?)?")||token.endsWith("/"))throw new IOException(BAD);
  String[] a=token.split("/",-1);int[] out={-1,-1,-1};for(int i=0;i<a.length;i++){if(a[i].isEmpty())continue;int j=Integer.parseInt(a[i]);int k=j>0?j-1:counts[i]+j;if(j==0||k<0||k>=counts[i])throw new IOException(BAD);out[i]=k;}return out;
 }
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double[] round(double[] a){return new double[]{(float)a[0],(float)a[1],(float)a[2]};}
 static GlbFit062.Result build(File cache,String body)throws Exception{
  if(body.length()>2000000||body.indexOf(0)>=0)throw new IOException(BAD);if(body.startsWith("\uFEFF"))body=body.substring(1);
  String[] lines=body.split("\\R",-1);if(lines.length>50000)throw new IOException(BAD);
  List<double[]> v=new ArrayList<>(),uv=new ArrayList<>(),normals=new ArrayList<>();List<double[][]> tris=new ArrayList<>(),tex=new ArrayList<>();Boolean has=null;
  for(String raw:lines){
   String line=raw.split("#",2)[0].trim();if(line.isEmpty())continue;String[] a=line.split("\\s+");String k=a[0];
   switch(k){
    case "v":v.add(numbers(a,3));break;case "vt":uv.add(numbers(a,2));break;case "vn":normals.add(numbers(a,3));break;
    case "f":{
     int n=a.length-1;if(n!=3&&n!=4)throw new IOException(BAD);int[][] ids=new int[n][];double[][] pts=new double[n][];boolean any=false,all=true;Set<String> seen=new HashSet<>();
     for(int i=0;i<n;i++){ids[i]=refs(a[i+1],new int[]{v.size(),uv.size(),normals.size()});pts[i]=v.get(ids[i][0]);if(!seen.add(Arrays.toString(pts[i])))throw new IOException(BAD);any|=ids[i][1]>=0;all&=ids[i][1]>=0;}
     if(any!=all||has!=null&&has!=all)throw new IOException(BAD);has=all;
     double[] N=GlbLathe063.cross(GlbLathe063.sub(pts[1],pts[0]),GlbLathe063.sub(pts[2],pts[0]));double length=Math.sqrt(dot(N,N));if(length<=1e-14)throw new IOException(BAD);for(int i=0;i<3;i++)N[i]/=length;
     if(n==4){double span=0;for(double[] p:pts)for(double[] q:pts){double[] d=GlbLathe063.sub(p,q);span=Math.max(span,Math.sqrt(dot(d,d)));}
      if(Math.abs(dot(GlbLathe063.sub(pts[3],pts[0]),N))>Math.max(1e-8,span*1e-6))throw new IOException(BAD);
      for(int i=0;i<4;i++)if(dot(GlbLathe063.cross(GlbLathe063.sub(pts[(i+1)%4],pts[i]),GlbLathe063.sub(pts[(i+2)%4],pts[(i+1)%4])),N)<=1e-12)throw new IOException(BAD);}
     int[][] fs=n==3?new int[][]{{0,1,2}}:new int[][]{{0,1,2},{0,2,3}};
     for(int[] f:fs){double[][] faces=new double[3][],u=new double[3][];for(int i=0;i<3;i++){faces[i]=round(pts[f[i]]);double[] t=all?uv.get(ids[f[i]][1]):new double[]{0,1};u[i]=new double[]{t[0],1-t[1]};}tris.add(faces);tex.add(u);}
     if(tris.size()>12000)throw new IOException(BAD);break;
    }
    case "o":case "g":case "s":case "mtllib":case "usemtl":break;
    default:throw new IOException(BAD);
   }
  }
  int N=tris.size();if(N<1)throw new IOException(BAD);boolean preserve=Boolean.TRUE.equals(has);GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);for(int i=0;i<N;i++){double[][] t=tris.get(i);g.tri(t[0],t[1],t[2],tex.get(i));}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob OBJ geometry conversion\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"obj_geometry\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1},\"material\":0,\"mode\":4}]}],\"materials\":[{\"pbrMetallicRoughness\":{\"baseColorFactor\":[0.42,0.43,0.45,1],\"roughnessFactor\":0.65,\"metallicFactor\":0}}]}");
  if(preserve)doc.getJSONArray("meshes").getJSONObject(0).getJSONArray("primitives").getJSONObject(0).getJSONObject("attributes").put("TEXCOORD_0",2);
  JSONArray acc=new JSONArray();for(int i=0;i<(preserve?3:2);i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());
  byte[] data=out.array();File f=File.createTempFile("obj-geometry-",".glb",cache);
  try{GlbFit062.write(f,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles!=N)throw new IOException(BAD);GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);
   JSONObject report=new JSONObject().put("triangles",N).put("dimensions_in_obj_units",GlbFit062.array(m.dims)).put("uv_preserved_v_flipped",preserve).put("flat_normals_recomputed",true).put("materials_omitted",true);
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Przekonwertowałem geometrię OBJ na GLB: %d trójkątów, wymiary %.3f × %.3f × %.3f jednostek OBJ. ",N,m.dims[0],m.dims[1],m.dims[2])+(preserve?"UV zachowane z konwersją osi V. ":"Brak UV w źródle. ")+"Normalne płaskie przeliczone, bez materiałów i tekstur; jednostka OBJ niepotwierdzona. Oryginał bez zmian. Pobierz ZIP.";return r;
  }finally{f.delete();}
 }
}
