package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;
final class GlbAssembly063{
 static final String BAD="Nie połączyłem modeli. Potrzebuję dwóch różnych statycznych GLB 2.0 z osadzonymi materiałami, bez animacji, rozszerzeń i danych zewnętrznych. Limit wyniku 6 MiB, 20 tys. trójkątów.";
 static final String[] KEYS={"bufferViews","accessors","meshes","nodes","materials","textures","images","samplers"};
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:połącz|polacz|złóż|zloz)\\s+modele\\s+GLB\\s+([A-Za-z0-9_./-]{1,140}\\.glb)\\s+i\\s+([A-Za-z0-9_./-]{1,140}\\.glb)\\s*,?\\s+drugi\\s+(?:przesuń|przesun)\\s+(-?[0-9]{1,5})/(-?[0-9]{1,5})/(-?[0-9]{1,5})\\s*cm[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)}:null;}
 static class Part{
  final JSONObject doc;final byte[] bin;final GlbScene060.Metrics metrics;
  final Map<String,JSONArray> arrays=new HashMap<>();final Map<String,Integer> offsets=new HashMap<>();
  Part(File cache,byte[] raw)throws Exception{
   if(raw.length<28||raw.length>GlbFit062.CAP)throw new IOException(BAD);
   ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
   if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);int len=h.getInt();
   if(h.getInt()!=0x4e4f534a||len<0||len>2000000||len%4!=0||28+len>raw.length)throw new IOException(BAD);
   String s=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw,20,len)).toString();doc=new JSONObject(s);GlbFit062.check(doc,0);
   if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);
   Set<String> allowed=new HashSet<>(Arrays.asList(KEYS));allowed.addAll(Arrays.asList("asset","scene","scenes","buffers","extras"));for(Iterator<String> it=doc.keys();it.hasNext();)if(!allowed.contains(it.next()))throw new IOException(BAD);
   h.position(20+len);int size=h.getInt();if(h.getInt()!=0x004e4942||size!=raw.length-28-len)throw new IOException(BAD);bin=Arrays.copyOfRange(raw,28+len,raw.length);
   for(String k:KEYS){JSONArray a=doc.has(k)?doc.getJSONArray(k):new JSONArray();if(a.length()>2000)throw new IOException(BAD);for(int i=0;i<a.length();i++)a.getJSONObject(i);arrays.put(k,a);}
   metrics=measure(cache,raw,null);
  }
  int ref(Object v,String k)throws Exception{int i=GlbScene060.idx(v);if(i>=arrays.get(k).length())throw new IOException(BAD);return i+offsets.get(k);}
  void remap(JSONObject obj,String field,String k)throws Exception{if(obj.has(field))obj.put(field,ref(obj.get(field),k));}
  JSONArray refs(JSONArray old,String k)throws Exception{JSONArray a=new JSONArray();for(int i=0;i<old.length();i++)a.put(ref(old.get(i),k));return a;}
  void append(JSONObject out,ByteArrayOutputStream data,double[] shift)throws Exception{
   for(String k:KEYS)offsets.put(k,out.getJSONArray(k).length());int base=data.size();
   for(int i=0;i<arrays.get("bufferViews").length();i++){JSONObject v=arrays.get("bufferViews").getJSONObject(i);if(GlbScene060.idx(v.get("buffer"))!=0)throw new IOException(BAD);int off=v.has("byteOffset")?GlbScene060.idx(v.get("byteOffset")):0,n=GlbScene060.idx(v.get("byteLength"));if((long)off+n>GlbScene060.idx(doc.getJSONArray("buffers").getJSONObject(0).get("byteLength")))throw new IOException(BAD);v.put("byteOffset",off+base);}
   for(int i=0;i<arrays.get("accessors").length();i++){JSONObject v=arrays.get("accessors").getJSONObject(i);if(v.has("sparse")||!v.has("bufferView"))throw new IOException(BAD);remap(v,"bufferView","bufferViews");}
   for(int i=0;i<arrays.get("meshes").length();i++){JSONArray ps=arrays.get("meshes").getJSONObject(i).getJSONArray("primitives");for(int j=0;j<ps.length();j++){JSONObject p=ps.getJSONObject(j);remap(p,"indices","accessors");remap(p,"material","materials");JSONObject attrs=p.getJSONObject("attributes");for(Iterator<String> it=attrs.keys();it.hasNext();){String k=it.next();attrs.put(k,ref(attrs.get(k),"accessors"));}}}
   for(int i=0;i<arrays.get("nodes").length();i++){JSONObject v=arrays.get("nodes").getJSONObject(i);remap(v,"mesh","meshes");if(v.has("children"))v.put("children",refs(v.getJSONArray("children"),"nodes"));}
   for(int i=0;i<arrays.get("images").length();i++){JSONObject v=arrays.get("images").getJSONObject(i);if(!v.has("bufferView")||!Arrays.asList("image/png","image/jpeg").contains(v.optString("mimeType")))throw new IOException(BAD);remap(v,"bufferView","bufferViews");}
   for(int i=0;i<arrays.get("textures").length();i++){JSONObject v=arrays.get("textures").getJSONObject(i);if(!v.has("source"))throw new IOException(BAD);remap(v,"source","images");remap(v,"sampler","samplers");}
   for(int i=0;i<arrays.get("materials").length();i++){JSONObject v=arrays.get("materials").getJSONObject(i);for(String k:Arrays.asList("normalTexture","occlusionTexture","emissiveTexture"))if(v.has(k))v.getJSONObject(k).put("index",ref(v.getJSONObject(k).get("index"),"textures"));if(v.has("pbrMetallicRoughness")){JSONObject p=v.getJSONObject("pbrMetallicRoughness");for(String k:Arrays.asList("baseColorTexture","metallicRoughnessTexture"))if(p.has(k))p.getJSONObject(k).put("index",ref(p.getJSONObject(k).get("index"),"textures"));}}
   JSONArray roots=refs(doc.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes"),"nodes");
   for(String k:KEYS){JSONArray a=arrays.get(k),b=out.getJSONArray(k);for(int i=0;i<a.length();i++)b.put(a.get(i));}
   out.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes").put(out.getJSONArray("nodes").length());out.getJSONArray("nodes").put(new JSONObject().put("name","Bob assembly part").put("children",roots).put("translation",GlbFit062.array(shift)));data.write(bin);
  }
 }
 static GlbScene060.Metrics measure(File cache,byte[] raw,List<double[][]> tris)throws Exception{File f=File.createTempFile("assembly-",".glb",cache);try{GlbFit062.write(f,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),tris,null,m);}return m;}finally{f.delete();}}
 static GlbFit062.Result build(File cache,byte[] a,byte[] b,double[] shift)throws Exception{
  if((long)a.length+b.length>GlbFit062.CAP)throw new IOException(BAD);for(double v:shift)if(Math.abs(v)>100)throw new IOException(BAD);
  JSONObject doc=new JSONObject().put("asset",new JSONObject().put("version","2.0").put("generator","Bob GLB assembly")).put("scene",0).put("scenes",new JSONArray().put(new JSONObject().put("nodes",new JSONArray())));
  for(String k:KEYS)doc.put(k,new JSONArray());ByteArrayOutputStream data=new ByteArrayOutputStream();
  Part p=new Part(cache,a),q=new Part(cache,b);p.append(doc,data,new double[3]);q.append(doc,data,shift);
  int materials=doc.getJSONArray("materials").length(),images=doc.getJSONArray("images").length();for(String k:KEYS)if(doc.getJSONArray(k).length()==0)doc.remove(k);
  byte[] bin=data.toByteArray();doc.put("buffers",new JSONArray().put(new JSONObject().put("byteLength",bin.length)));
  byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,total=28+js.length+pad+bin.length;if(total>GlbFit062.CAP)throw new IOException(BAD);
  ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(bin.length).putInt(0x004e4942).put(bin);
  List<double[][]> tris=new ArrayList<>();GlbScene060.Metrics m=measure(cache,out.array(),tris);
  if(!p.metrics.triangleModes||!q.metrics.triangleModes||!m.triangleModes||m.triangles!=p.metrics.triangles+q.metrics.triangles||m.triangles>20000)throw new IOException(BAD);
  for(int i=0;i<3;i++)if(!GlbFit062.same(m.lo[i],Math.min(p.metrics.lo[i],q.metrics.lo[i]+shift[i]))||!GlbFit062.same(m.hi[i],Math.max(p.metrics.hi[i],q.metrics.hi[i]+shift[i])))throw new IOException(BAD);
  GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(tris,"iso",null);
  JSONObject report=new JSONObject().put("triangles",m.triangles).put("dimensions_m",GlbFit062.array(m.dims)).put("translation_second_m",GlbFit062.array(shift)).put("bin_concatenated",true).put("materials",materials).put("images",images);
  ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(zbuf)){GlbFit062.zip(z,"model.glb",out.array());GlbFit062.zip(z,"preview.png",r.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=zbuf.toByteArray();
  if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
  r.answer="Połączyłem dwa modele GLB: "+m.triangles+" trójkątów, "+materials+" materiałów, "+images+" osadzonych obrazów. Druga część przesunięta o podane XYZ. Zachowałem dane binarne i materiały; to złożenie, nie spawanie siatek. Podgląd bez tekstur; oryginały bez zmian. Pobierz ZIP.";
  return r;
 }
}
