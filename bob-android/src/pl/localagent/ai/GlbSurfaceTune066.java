package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import org.json.*;

final class GlbSurfaceTune066 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie zmieniłem parametrów materiału GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej używanej nazwy materiału OPAQUE i wartości 0–100%. Oryginał bez zmian.";
 static final Pattern RE=Pattern.compile("(?iu)(?:ustaw|zmień|zmien)\\s+(?:parametry\\s+)?materia[łl]u?\\s+([A-Za-z0-9_-]{1,80})\\s+w\\s+(?:modelu\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s*:?\\s*(?:chropowatość|chropowatosc)\\s+([0-9]{1,3})\\s*%\\s+(?:i\\s+)?(?:metaliczność|metalicznosc)\\s+([0-9]{1,3})\\s*%[?!]?");
 static String[] request(String t){Matcher m=RE.matcher(t.trim());return m.matches()?new String[]{m.group(2),m.group(1),m.group(3),m.group(4)}:null;}
 static double factor(JSONObject o,String k)throws Exception{Object x=o.has(k)?o.get(k):1;if(!(x instanceof Number))throw new IOException(BAD);double d=((Number)x).doubleValue();if(!Double.isFinite(d)||d<0||d>1)throw new IOException(BAD);return d;}
 static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static GlbFit062.Result build(File cache,byte[] raw,String name,int rough,int metal)throws Exception{
  if(raw.length<28||raw.length>CAP||rough<0||rough>100||metal<0||metal>100)throw new IOException(BAD);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);
  int n=h.getInt();if(h.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer bh=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);if(bh.getInt()!=raw.length-28-n||bh.getInt()!=0x004e4942)throw new IOException(BAD);
  JSONArray mats=doc.getJSONArray("materials");int selected=-1;
  for(int i=0;i<mats.length();i++)if(name.equals(mats.getJSONObject(i).optString("name",null))){if(selected!=-1)throw new IOException(BAD);selected=i;}
  if(selected<0)throw new IOException(BAD);
  JSONObject mat=mats.getJSONObject(selected);if(!"OPAQUE".equals(mat.optString("alphaMode","OPAQUE")))throw new IOException(BAD);
  Set<Integer> visible=GlbPbrBind065.visible(doc);int count=0;JSONArray meshes=doc.getJSONArray("meshes");
  for(int i:visible){JSONArray ps=meshes.getJSONObject(i).getJSONArray("primitives");for(int j=0;j<ps.length();j++){JSONObject p=ps.getJSONObject(j);if(p.has("material")&&GlbScene060.idx(p.get("material"))==selected)count++;}}
  if(count==0)throw new IOException(BAD);
  if(!mat.has("pbrMetallicRoughness"))mat.put("pbrMetallicRoughness",new JSONObject());
  JSONObject pbr=mat.getJSONObject("pbrMetallicRoughness");double r=factor(pbr,"roughnessFactor"),m=factor(pbr,"metallicFactor"),nr=rough/100.,nm=metal/100.;
  if(r==nr&&m==nm)throw new IOException(BAD);
  pbr.put("roughnessFactor",nr).put("metallicFactor",nm);
  byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,bin=raw.length-20-n,total=20+js.length+pad+bin;if(total>CAP)throw new IOException(BAD);
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int i=0;i<pad;i++)out.put((byte)32);out.put(raw,20+n,bin);
  byte[] data=out.array();File a=File.createTempFile("tune-src-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);b=File.createTempFile("tune-out-",".glb",cache);GlbFit062.write(b,data);
   GlbScene060.Metrics old=new GlbScene060.Metrics(),now=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>(),after=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),tris,null,old);}
   try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),after,null,now);}
   if(!Arrays.equals(old.dims,now.dims)||tris.size()!=after.size())throw new IOException(BAD);
   for(int i=0;i<tris.size();i++)if(!Arrays.deepEquals(tris.get(i),after.get(i)))throw new IOException(BAD);
   if(!Arrays.equals(Arrays.copyOfRange(raw,20+n,raw.length),Arrays.copyOfRange(data,20+js.length+pad,data.length)))throw new IOException(BAD);
   GlbFit062.Result result=new GlbFit062.Result();result.png=GlbPreview060.raster(tris,"iso",null);
   JSONObject report=new JSONObject().put("source_sha256",sha(raw)).put("output_sha256",sha(data)).put("bin_sha256",sha(Arrays.copyOfRange(raw,28+n,raw.length))).put("material",name).put("visible_primitives",count).put("triangles",tris.size()).put("before_factors",new JSONArray().put(r).put(m)).put("after_factors",new JSONArray().put(nr).put(nm)).put("orm_preserved",pbr.has("metallicRoughnessTexture")).put("geometry_unchanged",true).put("preview","geometry_only");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",data);GlbFit062.zip(z,"preview.png",result.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   result.archive=bytes.toByteArray();if(result.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   result.answer=String.format(Locale.ROOT,"Zmieniłem parametry PBR materiału %s: chropowatość %.1f%% → %d%%, metaliczność %.1f%% → %d%%. Geometria, UV i mapy zachowane. Wartości są mnożnikami map PBR, jeśli istnieją; nie zmieniają samych pikseli. Podgląd tylko geometrii. Oryginał bez zmian.",name,r*100,rough,m*100,metal);
   return result;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
