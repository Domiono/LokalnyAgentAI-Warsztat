package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class GlbExtract069 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie wydzieliłem obiektu GLB. Wymagam jednoznacznej nazwy w kompletnej statycznej scenie, bez animacji, rozszerzeń, nieznanych metadanych i współdzielonych bloków z niepotrzebną geometrią. Wybrany obiekt musi zawierać geometrię i być częścią większego modelu. Oryginał zachowany.";
 static final Pattern P=Pattern.compile("(?iu)(?:wydziel|wyodrębnij|wyodrebnij|wyeksportuj)\\s+(?:obiekt|zespół|zespol)\\s+([A-Za-z0-9_-]{1,80})\\s+(?:wraz\\s+z\\s+podobiektami\\s+)?z\\s+(?:modelu\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+jako\\s+(?:osobny|oddzielny)\\s+model[?!]?");
 static String[] request(String t){Matcher m=P.matcher(t.trim());return m.matches()?new String[]{m.group(2),m.group(1)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int idx(JSONObject o,String k)throws Exception{return GlbPrune068.idx(o,k);}
 static GlbFit062.Result build(File cache,byte[] raw,String name)throws Exception{
  JSONObject doc=GlbPrune068.parse(raw);need(!doc.has("extras"));GlbPrune068.graph(doc);List<double[][]> before=SceneRender066.scene(cache,raw);JSONArray nodes=doc.getJSONArray("nodes");GlbRelativePlace066.Ranges rs=new GlbRelativePlace066.Ranges(doc);need(rs.cursor==before.size()&&rs.records.size()==nodes.length());
  for(GlbRelativePlace066.Range r:rs.records.values())GlbRelativePlace066.local(r.world,new double[3]);
  GlbRelativePlace066.Range selected=rs.get(name);int i=selected.id,start=selected.start,end=selected.end;need(end-start>0&&end-start<before.size());
  Map<Integer,Integer> parent=new HashMap<>();for(int k=0;k<nodes.length();k++){JSONArray cs=GlbPrune068.rows(nodes.getJSONObject(k),"children");for(int j=0;j<cs.length();j++)parent.put(GlbScene060.idx(cs.get(j)),k);}
  List<Integer> ancestors=new ArrayList<>();int root=i;while(parent.containsKey(root)){root=parent.get(root);ancestors.add(root);}
  Set<Integer> sub=new HashSet<>();ArrayDeque<Integer> todo=new ArrayDeque<>();todo.add(i);while(!todo.isEmpty()){int k=todo.pop();need(sub.add(k));JSONArray cs=GlbPrune068.rows(nodes.getJSONObject(k),"children");for(int j=0;j<cs.length();j++)todo.add(GlbScene060.idx(cs.get(j)));}
  TreeSet<Integer> keep=new TreeSet<>(sub);keep.addAll(ancestors);Map<Integer,Integer> nodeMap=new HashMap<>();int next=0;for(int k:keep)nodeMap.put(k,next++);
  JSONArray fresh=new JSONArray();for(int k:keep){JSONObject p=GlbPrune068.copy(nodes.getJSONObject(k));if(!sub.contains(k))p.remove("mesh");if(p.has("children")){JSONArray cs=p.getJSONArray("children"),out=new JSONArray();for(int j=0;j<cs.length();j++){int c=GlbScene060.idx(cs.get(j));if(nodeMap.containsKey(c))out.put(nodeMap.get(c));}p.put("children",out);}fresh.put(p);}
  doc.put("nodes",fresh);doc.getJSONArray("scenes").getJSONObject(0).put("nodes",new JSONArray().put(nodeMap.get(root)));
  GlbPrune068.Graph g=GlbPrune068.graph(doc);byte[] oldbin=GlbPrune068.bin(raw);int bs=idx(doc.getJSONArray("buffers").getJSONObject(0),"byteLength");need(oldbin.length>=bs&&oldbin.length-bs<=3);
  List<int[]> spans=new ArrayList<>();JSONArray views=g.arrays.get("bufferViews");for(int k=0;k<views.length();k++){JSONObject v=views.getJSONObject(k);int s=GlbPrune068.start(v),len=idx(v,"byteLength");need(idx(v,"buffer")==0&&len>0&&(long)s+len<=bs);spans.add(new int[]{s,s+len});}
  List<int[]> sorted=new ArrayList<>(spans);sorted.sort(Comparator.comparingInt(a->a[0]));for(int k=1;k<sorted.size();k++)need(sorted.get(k-1)[1]<=sorted.get(k)[0]);
  for(String kind:new String[]{"accessors","images"}){JSONArray ar=g.arrays.get(kind);for(int k=0;k<ar.length();k++)if(!g.used.get(kind).contains(k))need(!g.used.get("bufferViews").contains(idx(ar.getJSONObject(k),"bufferView")));}
  Map<String,Map<Integer,Integer>> maps=new HashMap<>(),inverse=new HashMap<>();for(String k:GlbPrune068.KINDS){Map<Integer,Integer> map=new LinkedHashMap<>(),inv=new HashMap<>();int j=0;for(int id:g.used.get(k)){map.put(id,j);inv.put(j++,id);}maps.put(k,map);inverse.put(k,inv);}
  ByteArrayOutputStream compact=new ByteArrayOutputStream();for(String kind:GlbPrune068.KINDS){if(!doc.has(kind))continue;JSONArray ar=new JSONArray();for(int k:g.used.get(kind)){JSONObject row=GlbPrune068.copy(g.arrays.get(kind).getJSONObject(k));GlbPrune068.remap(kind,row,maps);if(kind.equals("bufferViews")){GlbTextureReduce065.pad(compact);row.put("byteOffset",compact.size());int[] span=spans.get(k);compact.write(oldbin,span[0],span[1]-span[0]);}ar.put(row);}if(ar.length()>0)doc.put(kind,ar);else doc.remove(kind);}
  for(int k=0;k<fresh.length();k++){JSONObject p=fresh.getJSONObject(k);if(p.has("mesh"))p.put("mesh",maps.get("meshes").get(idx(p,"mesh")));}
  GlbTextureReduce065.pad(compact);doc.getJSONArray("buffers").getJSONObject(0).put("byteLength",compact.size());byte[] out=GlbPrune068.pack(doc,compact.toByteArray());
  JSONObject verified=GlbPrune068.parse(out);byte[] nb=GlbPrune068.bin(out);GlbPrune068.Graph g2=GlbPrune068.graph(verified);List<double[][]> after=SceneRender066.scene(cache,out);GlbPrune068.equalTriangles(before.subList(start,end),after);
  for(String kind:GlbPrune068.KINDS){need(g2.arrays.get(kind).length()==g2.used.get(kind).size()&&g2.used.get(kind).size()==g.used.get(kind).size());for(Map.Entry<Integer,Integer> e:maps.get(kind).entrySet()){JSONObject row=GlbPrune068.copy(g2.arrays.get(kind).getJSONObject(e.getValue())),old=GlbPrune068.copy(g.arrays.get(kind).getJSONObject(e.getKey()));GlbPrune068.remap(kind,row,inverse);
   if(kind.equals("bufferViews")){int s=GlbPrune068.start(row),len=idx(row,"byteLength");int[] span=spans.get(e.getKey());need(Arrays.equals(Arrays.copyOfRange(nb,s,s+len),Arrays.copyOfRange(oldbin,span[0],span[1])));row.remove("byteOffset");old.remove("byteOffset");}need(SketchEdit059.same(row,old));
  }}
  double[][] bb=GlbRelativePlace066.bounds(after,0,after.size());double[] dims={bb[1][0]-bb[0][0],bb[1][1]-bb[0][1],bb[1][2]-bb[0][2]};
  JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(out)).put("node",name).put("subtree_nodes",sub.size()).put("ancestor_transform_nodes",ancestors.size()).put("scene_triangles_before",before.size()).put("triangles",after.size()).put("dimensions_m",GlbFit062.array(dims)).put("source_bytes",raw.length).put("output_bytes",out.length).put("all_retained_resource_bytes_identical",true).put("world_geometry_preserved",true).put("preview","geometry_only");
  GlbFit062.Result result=new GlbFit062.Result();result.png=GlbPreview060.raster(after,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",out);GlbFit062.zip(z,"preview.png",result.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  result.archive=bytes.toByteArray();need(result.archive.length<=ArtifactPhoto.MAX_ZIP);result.answer="Wydzieliłem obiekt "+name+" wraz z jego poddrzewem jako osobny model GLB: "+after.size()+" z "+before.size()+" trójkątów sceny. Zachowałem położenie w świecie, transformacje przodków bez ich siatek, geometrię, UV i materiały wybranego obiektu. Pozostałe obiekty i nieużywane zasoby nie są eksportowane. ZIP zawiera nowy model i podgląd geometrii; oryginał zachowany.";return result;
 }
}
