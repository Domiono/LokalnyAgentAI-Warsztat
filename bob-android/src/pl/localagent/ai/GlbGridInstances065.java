package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbGridInstances065 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem siatki instancji. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, 2–64 kopii, rozstawu centrów X×Z większego od obrysu modelu i łącznie do 20 tys. trójkątów. Oryginał bez zmian.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:rozstaw|powiel|ułóż|uloz)\\s+model\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+w\\s+siatce\\s+([1-9][0-9]?)\\s*[x×]\\s*([1-9][0-9]?)\\s+odst[ęe]p\\s+([1-9][0-9]{0,4})\\s*[x×]\\s*([1-9][0-9]{0,4})\\s*cm[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)}:null;
 }
 static int idx(Object v)throws Exception{return GlbScene060.idx(v);}
 static boolean near(double a,double b){return Math.abs(a-b)<=Math.max(1e-7,Math.max(Math.abs(a),Math.abs(b))*1e-9);}
 static GlbFit062.Result grid(File cache,byte[] raw,int cols,int rows,int dx,int dz)throws Exception{
  if(raw.length<28||raw.length>CAP||cols<1||cols>64||rows<1||rows>64||cols*rows<2||cols*rows>64||dx<1||dx>10000||dz<1||dz>10000)throw new IOException(BAD);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);
  int n=h.getInt();if(h.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);
  JSONObject doc=new JSONObject(s),old=new JSONObject(s);
  if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer bh=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);int binLen=bh.getInt();if(bh.getInt()!=0x004e4942||binLen<0||binLen%4!=0||binLen!=raw.length-28-n)throw new IOException(BAD);
  byte[] binchunk=Arrays.copyOfRange(raw,20+n,raw.length);
  File input=File.createTempFile("grid-source-",".glb",cache),output=null;
  try{
   GlbFit062.write(input,raw);GlbScene060.Metrics before=new GlbScene060.Metrics();List<double[][]> source=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(input)){GlbScene060.inspect(in.getChannel(),source,null,before);}
   if((long)source.size()*cols*rows>20000)throw new IOException(BAD);
   for(int a=0;a<3;a++)if(Math.abs(before.lo[a])>10000||Math.abs(before.hi[a])>10000)throw new IOException(BAD);
   double sx=dx/100.,sz=dz/100.,w=before.dims[0],height=before.dims[1],d=before.dims[2];
   if((cols>1&&sx<w-1e-8)||(rows>1&&sz<d-1e-8))throw new IOException(BAD);
   JSONArray originalNodes=old.getJSONArray("nodes"),roots=old.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes"),nodes=doc.getJSONArray("nodes");
   Set<Integer> visited=new HashSet<>();List<Integer> reachable=new ArrayList<>();Deque<Integer> stack=new ArrayDeque<>();
   for(int j=roots.length()-1;j>=0;j--)stack.push(idx(roots.get(j)));
   while(!stack.isEmpty()){
    int i=stack.pop();if(!visited.add(i))throw new IOException(BAD);reachable.add(i);
    JSONArray children=originalNodes.getJSONObject(i).optJSONArray("children");if(children!=null)for(int j=children.length()-1;j>=0;j--)stack.push(idx(children.get(j)));
   }
   if((long)originalNodes.length()+(long)(cols*rows-1)*reachable.size()+cols*rows>1000)throw new IOException(BAD);
   JSONArray sceneRoots=new JSONArray(),translationReport=new JSONArray();List<double[]> translations=new ArrayList<>();
   double cx=(before.lo[0]+before.hi[0])/2,cz=(before.lo[2]+before.hi[2])/2;
   for(int iz=0;iz<rows;iz++)for(int ix=0;ix<cols;ix++){
    int number=translations.size();double[] t={(ix-(cols-1)/2.)*sx-cx,-before.lo[1],(iz-(rows-1)/2.)*sz-cz};translations.add(t);translationReport.put(GlbFit062.array(t));
    JSONArray childroots=new JSONArray();
    if(number==0){for(int j=0;j<roots.length();j++)childroots.put(idx(roots.get(j)));}
    else{
     Map<Integer,Integer> map=new HashMap<>();for(int j=0;j<reachable.size();j++)map.put(reachable.get(j),nodes.length()+j);
     for(int i:reachable){
      JSONObject node=new JSONObject(originalNodes.getJSONObject(i).toString());JSONArray children=node.optJSONArray("children");
      if(children!=null){JSONArray c=new JSONArray();for(int j=0;j<children.length();j++){Integer index=map.get(idx(children.get(j)));if(index==null)throw new IOException(BAD);c.put(index);}node.put("children",c);}
      Object name=node.opt("name");if(name instanceof String){String label=(String)name;node.put("name",label.substring(0,Math.min(80,label.length()))+"_grid"+(number+1));}
      nodes.put(node);
     }
     for(int j=0;j<roots.length();j++){Integer index=map.get(idx(roots.get(j)));if(index==null)throw new IOException(BAD);childroots.put(index);}
    }
    sceneRoots.put(nodes.length());nodes.put(new JSONObject().put("name","Bob grid "+(ix+1)+" "+(iz+1)).put("translation",GlbFit062.array(t)).put("children",childroots));
   }
   doc.getJSONArray("scenes").getJSONObject(0).put("nodes",sceneRoots);
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int jp=(4-js.length%4)%4,total=20+js.length+jp+binchunk.length;if(total>CAP)throw new IOException(BAD);
   ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)packed.put((byte)32);packed.put(binchunk);
   byte[] result=packed.array();if(!Arrays.equals(binchunk,Arrays.copyOfRange(result,20+js.length+jp,result.length)))throw new IOException(BAD);
   JSONObject verified=new JSONObject(new String(result,20,js.length,StandardCharsets.UTF_8));
   for(String k:new String[]{"accessors","bufferViews","buffers","meshes","materials","textures","images"})if(!Objects.equals(old.has(k)?old.get(k).toString():null,verified.has(k)?verified.get(k).toString():null))throw new IOException(BAD);
   output=File.createTempFile("grid-copy-",".glb",cache);GlbFit062.write(output,result);GlbScene060.Metrics after=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(output)){GlbScene060.inspect(in.getChannel(),tris,null,after);}
   if(tris.size()!=source.size()*cols*rows||!near(after.dims[0],w+sx*(cols-1))||!near(after.dims[1],height)||!near(after.dims[2],d+sz*(rows-1))||Math.abs(after.lo[1])>1e-7)throw new IOException(BAD);
   for(int k=0;k<translations.size();k++){double[] t=translations.get(k);for(int j=0;j<source.size();j++){double[][] a=source.get(j),b=tris.get(k*source.size()+j);for(int v=0;v<3;v++)for(int axis=0;axis<3;axis++)if(!near(a[v][axis]+t[axis],b[v][axis]))throw new IOException(BAD);}}
   byte[] png=GlbPreview060.raster(tris,"iso",null);
   JSONObject report=new JSONObject().put("copies",cols*rows).put("cols",cols).put("rows",rows).put("spacing_m",new JSONArray().put(sx).put(sz)).put("dimensions_m",GlbFit062.array(after.dims)).put("triangles_source",source.size()).put("triangles_grid",tris.size()).put("mesh_count",doc.getJSONArray("meshes").length()).put("bin_bytes",binLen).put("bin_unchanged",true).put("translations",translationReport).put("notes","Shared mesh/material/image references, duplicated nodes only; no GPU instancing or draw-call claim");
   ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",result);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   GlbFit062.Result r=new GlbFit062.Result();r.png=png;r.archive=zbuf.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer="Rozstawiłem "+(cols*rows)+" kopii modelu w siatce "+cols+" × "+rows+", centra X/Z co "+sx+" / "+sz+" m. Łącznie "+tris.size()+" trójkątów widocznej geometrii; dane siatek i tekstur w BIN są wspólne i identyczne z oryginałem. Siatka wycentrowana, minimum Y=0. Podgląd bez tekstur; nie mierzyłem draw call ani FPS. Oryginał bez zmian.";
   return r;
  }finally{input.delete();if(output!=null)output.delete();}
 }
}
