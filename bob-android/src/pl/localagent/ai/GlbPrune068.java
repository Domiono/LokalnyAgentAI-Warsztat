package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class GlbPrune068{
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB do 6 MiB bez animacji, rozszerzeń, nieznanych pól/metadanych, z poprawnymi zakresami i mapami. Nie usuwam węzłów ani używanych zasobów. Oryginał bez zmian.";
 static final String SAME="Nie znalazłem nieużywanych zasobów dających oszczędność rozmiaru. Nie utworzyłem kopii.";
 static final Pattern P=Pattern.compile("(?iu)(?:usuń|usun|wyczyść|wyczysc|zoptymalizuj)\\s+(?:bezstratnie\\s+)?(?:nieużywane|nieuzywane|zbędne|zbedne)\\s+zasoby\\s+w\\s+modelu\\s+(?:GLB\\s+)?([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?");
 static String request(String text){Matcher m=P.matcher(text.trim());return m.matches()?m.group(1):null;}
 static final String[] KINDS={"meshes","materials","textures","samplers","images","accessors","bufferViews"};
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int idx(JSONObject d,String k)throws Exception{return GlbScene060.idx(d.get(k));}
 static int start(JSONObject d)throws Exception{return d.has("byteOffset")?idx(d,"byteOffset"):0;}
 static void keys(JSONObject o,String fields)throws Exception{
  Set<String> allowed=new HashSet<>(Arrays.asList(fields.split(" ")));Iterator<String> it=o.keys();while(it.hasNext())need(allowed.contains(it.next()));
 }
 static JSONArray rows(JSONObject d,String k)throws Exception{JSONArray a=d.has(k)?d.getJSONArray(k):new JSONArray();need(a.length()<=3000);return a;}
 static JSONObject copy(JSONObject d)throws Exception{return new JSONObject(d.toString());}
 static void extra(JSONObject d)throws Exception{
  if(!d.has("extras"))return;JSONObject ex=d.getJSONObject("extras");need(ex.length()==1&&ex.has("bob_world_pbr068"));JSONObject r=ex.getJSONObject("bob_world_pbr068");
  String f="source_sha256 source_bin_sha256 node node_index primitive_material texture_period_m verified_m_per_uv uv_multiplier uv_count map_sha256 original_geometry_unchanged model_invoked";keys(r,f);need(r.length()==f.split(" ").length);int i=idx(r,"node_index");need(i<d.getJSONArray("nodes").length()&&d.getJSONArray("nodes").getJSONObject(i).getString("name").equals(r.getString("node")));
 }
 static class Ref{JSONObject o;String key,target;Ref(JSONObject o,String key,String t){this.o=o;this.key=key;target=t;}}
 static void info(List<Ref> a,JSONObject parent,String k)throws Exception{if(parent.has(k)){JSONObject v=parent.getJSONObject(k);keys(v,"index texCoord scale strength");a.add(new Ref(v,"index","textures"));}}
 static List<Ref> refs(String kind,JSONObject row)throws Exception{
  List<Ref> a=new ArrayList<>();
  switch(kind){
   case "meshes":keys(row,"name primitives");JSONArray ps=row.getJSONArray("primitives");for(int i=0;i<ps.length();i++){
    JSONObject p=ps.getJSONObject(i);keys(p,"attributes indices material mode");need(!p.has("mode")||idx(p,"mode")==4);JSONObject at=p.getJSONObject("attributes");Iterator<String> it=at.keys();while(it.hasNext()){String k=it.next();need(k.matches("(?:POSITION|NORMAL|TANGENT|TEXCOORD_[0-9]+|COLOR_[0-9]+)"));a.add(new Ref(at,k,"accessors"));}
    if(p.has("indices"))a.add(new Ref(p,"indices","accessors"));if(p.has("material"))a.add(new Ref(p,"material","materials"));}break;
   case "materials":keys(row,"name pbrMetallicRoughness normalTexture occlusionTexture emissiveTexture emissiveFactor alphaMode alphaCutoff doubleSided");JSONObject p=row.has("pbrMetallicRoughness")?row.getJSONObject("pbrMetallicRoughness"):new JSONObject();keys(p,"baseColorFactor metallicFactor roughnessFactor baseColorTexture metallicRoughnessTexture");info(a,p,"baseColorTexture");info(a,p,"metallicRoughnessTexture");info(a,row,"normalTexture");info(a,row,"occlusionTexture");info(a,row,"emissiveTexture");break;
   case "textures":keys(row,"name source sampler");a.add(new Ref(row,"source","images"));if(row.has("sampler"))a.add(new Ref(row,"sampler","samplers"));break;
   case "samplers":keys(row,"name magFilter minFilter wrapS wrapT");break;
   case "images":keys(row,"name mimeType bufferView");a.add(new Ref(row,"bufferView","bufferViews"));break;
   case "accessors":keys(row,"name bufferView byteOffset componentType normalized count type min max");a.add(new Ref(row,"bufferView","bufferViews"));break;
   case "bufferViews":keys(row,"name buffer byteOffset byteLength byteStride target");break;
   default:throw new IOException(BAD);
  }return a;
 }
 static class Graph{
  Map<String,JSONArray> arrays=new LinkedHashMap<>();
  Map<String,SortedSet<Integer>> used=new LinkedHashMap<>();
  void visit(String kind,int i)throws Exception{need(i<arrays.get(kind).length());if(!used.get(kind).add(i))return;for(Ref r:refs(kind,arrays.get(kind).getJSONObject(i)))visit(r.target,idx(r.o,r.key));}
 }
 static Graph graph(JSONObject doc)throws Exception{
  keys(doc,"asset scene scenes nodes meshes materials textures samplers images accessors bufferViews buffers extras");keys(doc.getJSONObject("asset"),"version minVersion generator copyright");extra(doc);JSONArray buffers=rows(doc,"buffers");need(buffers.length()==1);keys(buffers.getJSONObject(0),"name byteLength");JSONArray scenes=rows(doc,"scenes");for(int i=0;i<scenes.length();i++)keys(scenes.getJSONObject(i),"name nodes");
  Graph g=new Graph();for(String k:KINDS){g.arrays.put(k,rows(doc,k));g.used.put(k,new TreeSet<>());}JSONArray nodes=rows(doc,"nodes");
  for(int i=0;i<nodes.length();i++){JSONObject n=nodes.getJSONObject(i);keys(n,"name children mesh matrix translation rotation scale");if(n.has("mesh"))g.visit("meshes",idx(n,"mesh"));JSONArray children=rows(n,"children");for(int j=0;j<children.length();j++)need(GlbScene060.idx(children.get(j))<nodes.length());}
  for(String kind:KINDS){JSONArray arr=g.arrays.get(kind);for(int i=0;i<arr.length();i++)for(Ref r:refs(kind,arr.getJSONObject(i)))need(idx(r.o,r.key)<g.arrays.get(r.target).length());}return g;
 }
 // Parse and pack with the same bounded existing static GLB conventions.
 static JSONObject parse(byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||idx(doc,"scene")==0));GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);need(bin.getInt()==raw.length-28-n&&bin.getInt()==0x004e4942);return doc;
 }
 static byte[] bin(byte[] raw){int n=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).getInt(12);return Arrays.copyOfRange(raw,28+n,raw.length);}
 static byte[] pack(JSONObject doc,byte[] bin)throws Exception{byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int jp=(4-js.length%4)%4,total=28+js.length+jp+bin.length;need(total<=CAP);ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)out.put((byte)32);out.putInt(bin.length).putInt(0x004e4942).put(bin);return out.array();}
 static void equalTriangles(List<double[][]> a,List<double[][]> b)throws Exception{need(a.size()==b.size());for(int i=0;i<a.size();i++)need(Arrays.deepEquals(a.get(i),b.get(i)));}
 static void remap(String kind,JSONObject row,Map<String,Map<Integer,Integer>> maps)throws Exception{for(Ref r:refs(kind,row)){Integer i=maps.get(r.target).get(idx(r.o,r.key));need(i!=null);r.o.put(r.key,i);}}
 static GlbFit062.Result optimize(File cache,byte[] raw)throws Exception{
  JSONObject doc=parse(raw),original=copy(doc);byte[] data0=bin(raw);int bs=idx(doc.getJSONArray("buffers").getJSONObject(0),"byteLength");need(data0.length>=bs&&data0.length-bs<=3);
  Graph g=graph(doc);List<double[][]> before=SceneRender066.scene(cache,raw);List<int[]> spans=new ArrayList<>();JSONArray views=g.arrays.get("bufferViews");
  for(int i=0;i<views.length();i++){JSONObject v=views.getJSONObject(i);int s=start(v),len=idx(v,"byteLength");need(idx(v,"buffer")==0&&len>0&&(long)s+len<=bs);spans.add(new int[]{s,s+len});}
  List<int[]> sorted=new ArrayList<>(spans);sorted.sort(Comparator.comparingInt(a->a[0]));for(int i=1;i<sorted.size();i++)need(sorted.get(i-1)[1]<=sorted.get(i)[0]);
  Map<String,Map<Integer,Integer>> maps=new HashMap<>(),inverse=new HashMap<>();JSONObject counts=new JSONObject();int removed=0;
  for(String k:KINDS){Map<Integer,Integer> map=new LinkedHashMap<>(),inv=new HashMap<>();int j=0;for(int i:g.used.get(k)){map.put(i,j);inv.put(j++,i);}maps.put(k,map);inverse.put(k,inv);int n=g.arrays.get(k).length()-j;counts.put(k,n);removed+=n;}
  if(removed==0)throw new IOException(SAME);ByteArrayOutputStream compact=new ByteArrayOutputStream();
  for(String kind:KINDS){if(!doc.has(kind))continue;JSONArray arr=new JSONArray();for(int i:g.used.get(kind)){JSONObject row=copy(g.arrays.get(kind).getJSONObject(i));remap(kind,row,maps);if(kind.equals("bufferViews")){GlbTextureReduce065.pad(compact);row.put("byteOffset",compact.size());int[] span=spans.get(i);compact.write(data0,span[0],span[1]-span[0]);}arr.put(row);}if(arr.length()>0)doc.put(kind,arr);else doc.remove(kind);}
  JSONArray nodes=doc.getJSONArray("nodes");for(int i=0;i<nodes.length();i++){JSONObject n=nodes.getJSONObject(i);if(n.has("mesh"))n.put("mesh",maps.get("meshes").get(idx(n,"mesh")));}
  GlbTextureReduce065.pad(compact);doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",compact.size());byte[] out=pack(doc,compact.toByteArray());if(out.length>=raw.length)throw new IOException(SAME);
  JSONObject verified=parse(out);byte[] nb=bin(out);Graph g2=graph(verified);List<double[][]> after=SceneRender066.scene(cache,out);equalTriangles(before,after);
  for(String kind:KINDS){need(g2.arrays.get(kind).length()==g2.used.get(kind).size()&&g2.used.get(kind).size()==g.used.get(kind).size());for(Map.Entry<Integer,Integer> e:maps.get(kind).entrySet()){JSONObject row=copy(g2.arrays.get(kind).getJSONObject(e.getValue())),old=copy(g.arrays.get(kind).getJSONObject(e.getKey()));remap(kind,row,inverse);
   if(kind.equals("bufferViews")){int s=start(row),len=idx(row,"byteLength");int[] span=spans.get(e.getKey());need(Arrays.equals(Arrays.copyOfRange(nb,s,s+len),Arrays.copyOfRange(data0,span[0],span[1])));row.remove("byteOffset");old.remove("byteOffset");}
   need(row.toString().equals(old.toString()));
  }}
  JSONArray nn=verified.getJSONArray("nodes");for(int i=0;i<nn.length();i++){JSONObject n=copy(nn.getJSONObject(i));if(n.has("mesh"))n.put("mesh",inverse.get("meshes").get(idx(n,"mesh")));need(n.toString().equals(original.getJSONArray("nodes").getJSONObject(i).toString()));}
  for(String k:new String[]{"asset","scene","scenes","extras"})need(Objects.equals(original.has(k)?original.get(k).toString():null,verified.has(k)?verified.get(k).toString():null));
  double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};for(double[][] t:after)for(double[] p:t)for(int k=0;k<3;k++){low[k]=Math.min(low[k],p[k]);high[k]=Math.max(high[k],p[k]);}double[] dims={high[0]-low[0],high[1]-low[1],high[2]-low[2]};
  JSONObject report=new JSONObject().put("file_before",raw.length).put("file_after",out.length).put("saved_bytes",raw.length-out.length).put("removed",counts).put("nodes_preserved",nn.length()).put("triangles",after.size()).put("dimensions_m",GlbFit062.array(dims)).put("all_retained_resource_bytes_identical",true).put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(out));
  byte[] png=GlbPreview060.raster(after,"iso",null);ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",out);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  GlbFit062.Result r=new GlbFit062.Result();r.png=png;r.archive=zbuf.toByteArray();need(r.archive.length<=ArtifactPhoto.MAX_ZIP);r.answer="Usunąłem tylko nieużywane zasoby z kopii GLB: siatki "+counts.getInt("meshes")+", materiały "+counts.getInt("materials")+", obrazy "+counts.getInt("images")+", bloki danych "+counts.getInt("bufferViews")+". Plik "+raw.length+" → "+out.length+" B, zaoszczędzone "+(raw.length-out.length)+" B. Zachowane wszystkie "+nn.length()+" węzły (także niewidoczne), geometria "+after.size()+" trójkątów, UV i aktywne tekstury. Podgląd geometrii, nie pomiar FPS. Oryginał bez zmian.";return r;
 }
}
