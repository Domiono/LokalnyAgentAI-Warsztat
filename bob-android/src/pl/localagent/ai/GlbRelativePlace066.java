package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbRelativePlace066 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie ustawiłem obiektu GLB. Wymagam dwóch odrębnych jednoznacznych nazw w statycznej scenie GLB do 6 MiB, nieosobliwych transformacji, odstępu 0–10000 cm i braku nakładania objętości obrysów z innymi obiektami. Oryginał bez zmian.";
 static final Pattern RE=Pattern.compile("(?iu)(?:ustaw|przesuń|przesun)\\s+obiekt\\s+([A-Za-z0-9_-]{1,80})\\s+(nad|pod|na lewo od|na prawo od|przed|za)\\s+obiektem\\s+([A-Za-z0-9_-]{1,80})\\s+w\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s*,?\\s*(?:odstęp|odstep)\\s+([0-9]{1,5})\\s*cm[?!]?");
 static String[] request(String t){Matcher m=RE.matcher(t.trim());return m.matches()?new String[]{m.group(4),m.group(1),m.group(3),m.group(2).toLowerCase(Locale.ROOT),m.group(5)}:null;}
 static double[][] bounds(List<double[][]> tris,int start,int end)throws Exception{
  if(start>=end)throw new IOException(BAD);
  double[][] b={{Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},{Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY}};
  for(int i=start;i<end;i++)for(double[] p:tris.get(i))for(int k=0;k<3;k++){b[0][k]=Math.min(b[0][k],p[k]);b[1][k]=Math.max(b[1][k],p[k]);}return b;
 }
 static boolean overlap(double[][] a,double[][] b){for(int k=0;k<3;k++)if(Math.min(a[1][k],b[1][k])-Math.max(a[0][k],b[0][k])<=1e-7)return false;return true;}
 static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double[] local(double[] m,double[] d)throws Exception{
  double[] a=Arrays.copyOfRange(m,0,3),b=Arrays.copyOfRange(m,4,7),c=Arrays.copyOfRange(m,8,11);
  double det=dot(a,cross(b,c)),scale=Math.sqrt(dot(a,a)*dot(b,b)*dot(c,c));if(scale==0||Math.abs(det)/scale<1e-8)throw new IOException(BAD);
  double[] t={dot(d,cross(b,c))/det,dot(d,cross(c,a))/det,dot(d,cross(a,b))/det};for(double x:t)if(!Double.isFinite(x)||Math.abs(x)>10000)throw new IOException(BAD);return t;
 }
 static class Range {int start,own,end,id;double[] parent,world;Range(int i,int s,double[] p){id=i;start=s;parent=p;}}
 static class Ranges {
  int cursor;final JSONObject doc;final JSONArray nodes;final Map<Integer,Range> records=new LinkedHashMap<>();
  Ranges(JSONObject d)throws Exception{doc=d;nodes=d.getJSONArray("nodes");JSONArray roots=doc.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes");for(int i=0;i<roots.length();i++)visit(GlbScene060.idx(roots.get(i)),GlbScene060.identity(),0);}
  void visit(int i,double[] parent,int depth)throws Exception{
   if(records.containsKey(i)||depth>64)throw new IOException(BAD);
   JSONObject n=nodes.getJSONObject(i);Range r=new Range(i,cursor,parent);r.world=GlbScene060.multiply(parent,GlbScene060.matrix(n));records.put(i,r);
   if(n.has("mesh")){JSONArray ps=doc.getJSONArray("meshes").getJSONObject(GlbScene060.idx(n.get("mesh"))).getJSONArray("primitives");for(int j=0;j<ps.length();j++){
    JSONObject p=ps.getJSONObject(j);JSONObject a=doc.getJSONArray("accessors").getJSONObject(GlbScene060.idx(p.has("indices")?p.get("indices"):p.getJSONObject("attributes").get("POSITION")));int c=GlbScene060.idx(a.get("count"));if(GlbScene060.field(p,"mode",4)!=4||c%3!=0)throw new IOException(BAD);cursor+=c/3;
   }}
   r.own=cursor;JSONArray children=n.optJSONArray("children");if(children!=null)for(int j=0;j<children.length();j++)visit(GlbScene060.idx(children.get(j)),r.world,depth+1);
   r.end=cursor;
  }
  Range get(String name)throws Exception{Range found=null;for(Range r:records.values())if(name.equals(nodes.getJSONObject(r.id).optString("name",null))){if(found!=null)throw new IOException(BAD);found=r;}if(found==null)throw new IOException(BAD);return found;}
 }
 static JSONArray arr(double[][] b)throws Exception{return new JSONArray().put(GlbFit062.array(b[0])).put(GlbFit062.array(b[1]));}
 static GlbFit062.Result build(File cache,byte[] raw,String source,String target,String relation,int gapCm)throws Exception{
  if(source.equals(target)||raw.length<28||raw.length>CAP||gapCm<0||gapCm>10000)throw new IOException(BAD);
  int axis,sign;
  switch(relation){case "nad":axis=1;sign=1;break;case "pod":axis=1;sign=-1;break;case "na lewo od":axis=0;sign=-1;break;case "na prawo od":axis=0;sign=1;break;case "przed":axis=2;sign=1;break;case "za":axis=2;sign=-1;break;default:throw new IOException(BAD);}
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);
  int n=h.getInt();if(h.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(text);JSONObject doc=new JSONObject(text);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  File a=File.createTempFile("place-src-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);List<double[][]> tris=new ArrayList<>(),after=new ArrayList<>();try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),tris);}
   Ranges ranges=new Ranges(doc);if(ranges.cursor!=tris.size())throw new IOException(BAD);
   Range s=ranges.get(source),t=ranges.get(target);if(Math.min(s.end,t.end)>Math.max(s.start,t.start))throw new IOException(BAD);
   double[][] ab=bounds(tris,s.start,s.end),tb=bounds(tris,t.start,t.end);for(int k=0;k<3;k++)if(ab[1][k]-ab[0][k]<1e-8||tb[1][k]-tb[0][k]<1e-8)throw new IOException(BAD);
   double gap=gapCm/100.,delta[]=new double[3];for(int k=0;k<3;k++)delta[k]=(tb[0][k]+tb[1][k]-ab[0][k]-ab[1][k])/2;
   delta[axis]=sign>0?tb[1][axis]+gap-ab[0][axis]:tb[0][axis]-gap-ab[1][axis];
   double max=0;for(double x:delta){if(Math.abs(x)>10000)throw new IOException(BAD);max=Math.max(max,Math.abs(x));}if(max<1e-9)throw new IOException(BAD);
   double[][] moved=new double[2][3];for(int i=0;i<2;i++)for(int k=0;k<3;k++)moved[i][k]=ab[i][k]+delta[k];
   for(Range r:ranges.records.values())if(r.start!=r.own&&!(s.start<=r.start&&r.start<s.end)&&overlap(moved,bounds(tris,r.start,r.own)))throw new IOException(BAD);
   double[] d=local(s.parent,delta);JSONObject node=ranges.nodes.getJSONObject(s.id);
   if(node.has("matrix")){JSONArray m=node.getJSONArray("matrix");for(int k=0;k<3;k++)m.put(12+k,m.getDouble(12+k)+d[k]);}
   else{double[] p=GlbScene060.vec(node,"translation",new double[3]);for(int k=0;k<3;k++)p[k]+=d[k];node.put("translation",GlbFit062.array(p));}
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,bin=raw.length-20-n,total=20+js.length+pad+bin;if(total>CAP)throw new IOException(BAD);
   ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int i=0;i<pad;i++)out.put((byte)32);out.put(raw,20+n,bin);
   byte[] data=out.array();b=File.createTempFile("place-result-",".glb",cache);GlbFit062.write(b,data);try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),after);}
   if(tris.size()!=after.size()||!Arrays.equals(Arrays.copyOfRange(raw,20+n,raw.length),Arrays.copyOfRange(data,20+js.length+pad,data.length)))throw new IOException(BAD);
   for(int i=0;i<tris.size();i++)for(int j=0;j<3;j++)for(int k=0;k<3;k++){double wanted=tris.get(i)[j][k]+(s.start<=i&&i<s.end?delta[k]:0);if(Math.abs(wanted-after.get(i)[j][k])>Math.max(1e-7,1e-9*Math.abs(wanted)))throw new IOException(BAD);}
   double[][] verified=bounds(after,s.start,s.end);double actualGap=sign>0?verified[0][axis]-tb[1][axis]:tb[0][axis]-verified[1][axis];if(Math.abs(actualGap-gap)>1e-7)throw new IOException(BAD);
   GlbFit062.Result result=new GlbFit062.Result();result.png=GlbPreview060.raster(after,"iso",null);
   JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(data)).put("bin_sha256",ArtifactPhoto.sha(Arrays.copyOfRange(raw,28+n,raw.length))).put("source_node",source).put("target_node",target).put("relation",relation).put("world_axis",String.valueOf("XYZ".charAt(axis))).put("axis_sign",sign).put("gap_m",actualGap).put("moving_bounds_before",arr(ab)).put("moving_bounds_after",arr(verified)).put("target_bounds",arr(tb)).put("world_delta_m",GlbFit062.array(delta)).put("parent_local_delta_m",GlbFit062.array(d)).put("moved_triangles",s.end-s.start).put("scene_triangles",tris.size()).put("bin_unchanged",true).put("note","AABB volume tests only; no physical surface contact or physics simulation.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",data);GlbFit062.zip(z,"preview.png",result.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   result.archive=bytes.toByteArray();if(result.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   result.answer=String.format(Locale.ROOT,"Ustawiłem obiekt %s %s %s: odstęp obrysów %.1f cm, wyrównanie po dwóch pozostałych osiach. Przesunąłem %d trójkątów wraz z poddrzewem; inne obiekty, UV i materiały zachowane. Oś %s (%s) w scenie glTF. Sprawdziłem nakładanie objętości obrysów, nie fizyczny kontakt siatek. Podgląd bez tekstur; oryginał bez zmian.",source,relation,target,actualGap*100,s.end-s.start,"XYZ".charAt(axis),sign>0?"+":"-");
   return result;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
