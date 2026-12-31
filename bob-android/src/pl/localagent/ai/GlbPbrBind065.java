package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbPbrBind065 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kopii GLB. Wymagam jednego materiału o podanej nazwie, statycznego samodzielnego GLB 2.0 z UV0 float i normalnymi oraz trzech nieprzezroczystych PNG RGB/RGBA 8-bit o tych samych wymiarach (do 1024² pikseli). Oryginały bez zmian.";
 static final String P="([A-Za-z0-9_./-]{1,160}\\.png)",G="([A-Za-z0-9_./-]{1,160}\\.glb)";
 static final Pattern REQ=Pattern.compile("(?iu)(?:nałóż|naloz|przypisz|osadź|osadz)\\s+(?:tekstury\\s+)?PBR\\s+(?:basecolor|kolor)\\s+"+P+"\\s+normal\\s+"+P+"\\s+ORM\\s+"+P+"\\s+na\\s+materia[łl]\\s+([A-Za-z0-9_-]{1,80})\\s+w\\s+modelu\\s+"+G+"[?!]?");
 static String[] request(String t){Matcher m=REQ.matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)}:null;}
 static JSONObject get(JSONArray a,Object i)throws Exception{return a.getJSONObject(GlbScene060.idx(i));}
 static Set<Integer> visible(JSONObject doc)throws Exception{
  Set<Integer> seen=new HashSet<>(),meshes=new HashSet<>();
  Deque<Integer> todo=new ArrayDeque<>();JSONArray roots=doc.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes");
  for(int i=0;i<roots.length();i++)todo.add(GlbScene060.idx(roots.get(i)));
  while(!todo.isEmpty()){
   int i=todo.pop();if(!seen.add(i))continue;if(seen.size()>1000)throw new IOException(BAD);
   JSONObject node=doc.getJSONArray("nodes").getJSONObject(i);
   if(node.has("mesh"))meshes.add(GlbScene060.idx(node.get("mesh")));
   JSONArray children=node.optJSONArray("children");if(children!=null)for(int j=0;j<children.length();j++)todo.add(GlbScene060.idx(children.get(j)));
  }return meshes;
 }
 static int validateUV(JSONObject doc,byte[] buf,int material)throws Exception{
  JSONArray access=doc.getJSONArray("accessors"),views=doc.getJSONArray("bufferViews"),meshes=doc.getJSONArray("meshes");
  long bs=GlbScene060.idx(doc.getJSONArray("buffers").getJSONObject(0).get("byteLength")),used=0;
  Set<Integer> visible=visible(doc);int countPrimitives=0,visibleCount=0;
  ByteBuffer bin=ByteBuffer.wrap(buf).order(ByteOrder.LITTLE_ENDIAN);
  for(int mi=0;mi<meshes.length();mi++){
   JSONArray ps=meshes.getJSONObject(mi).getJSONArray("primitives");
   for(int pi=0;pi<ps.length();pi++){
    JSONObject p=ps.getJSONObject(pi);if(!p.has("material")||GlbScene060.idx(p.get("material"))!=material)continue;
    JSONObject attrs=p.getJSONObject("attributes");if((p.has("mode")&&GlbScene060.idx(p.get("mode"))!=4)||attrs.has("COLOR_0"))throw new IOException(BAD);
    int count=GlbScene060.idx(get(access,attrs.get("POSITION")).get("count"));if(count<1||count>300000)throw new IOException(BAD);
    countPrimitives++;if(visible.contains(mi))visibleCount++;
    for(String name:new String[]{"TEXCOORD_0","NORMAL"}){
     int w=name.equals("NORMAL")?3:2;
     JSONObject a=get(access,attrs.get(name)),v=get(views,a.get("bufferView"));
     if(GlbScene060.idx(a.get("componentType"))!=5126||!a.getString("type").equals("VEC"+w)||a.optBoolean("normalized",false)||a.has("sparse")||GlbScene060.idx(a.get("count"))!=count||GlbScene060.idx(v.get("buffer"))!=0)throw new IOException(BAD);
     int ao=a.has("byteOffset")?GlbScene060.idx(a.get("byteOffset")):0,vo=v.has("byteOffset")?GlbScene060.idx(v.get("byteOffset")):0,len=GlbScene060.idx(v.get("byteLength")),stride=v.has("byteStride")?GlbScene060.idx(v.get("byteStride")):4*w;
     long span=(long)(count-1)*stride+4*w;
     if(ao%4!=0||vo%4!=0||stride<4*w||stride>252||stride%4!=0||(long)ao+span>len||(long)vo+len>bs||used+span>8000000)throw new IOException(BAD);
     used+=span;
     for(int j=0;j<count;j++){
      double sq=0;for(int k=0;k<w;k++){float x=bin.getFloat(vo+ao+j*stride+k*4);if(!Float.isFinite(x)||Math.abs(x)>=10000)throw new IOException(BAD);sq+=x*x;}
      if(name.equals("NORMAL")&&(sq<.5||sq>1.5))throw new IOException(BAD);
     }
    }
   }
  }if(countPrimitives==0||visibleCount==0)throw new IOException(BAD);return countPrimitives;
 }
 static boolean same(double[] a,double[] b){return Arrays.equals(a,b);}
 static void pad(ByteArrayOutputStream data){while(data.size()%4!=0)data.write(0);}
 static JSONArray array(JSONObject doc,String k)throws Exception{if(!doc.has(k))doc.put(k,new JSONArray());return doc.getJSONArray(k);}
 static GlbFit062.Result bind(File cache,byte[] raw,byte[][] maps,String materialName)throws Exception{
  long totalMaps=raw.length;for(byte[] map:maps)totalMaps+=map.length;
  if(raw.length<28||totalMaps>CAP||maps.length!=3)throw new IOException(BAD);
  int w=0,h=0;
  for(byte[] map:maps){
   PngAlpha056.Decoded d=PngAlpha056.decode(map);
   if((d.ch!=3&&d.ch!=4)||d.zero!=0||d.partial!=0||d.opaque!=(long)d.w*d.h||(w!=0&&(w!=d.w||h!=d.h)))throw new IOException(BAD);w=d.w;h=d.h;
  }
  ByteBuffer head=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(head.getInt()!=0x46546c67||head.getInt()!=2||head.getInt()!=raw.length)throw new IOException(BAD);
  int n=head.getInt();if(head.getInt()!=0x4e4f534a||n<0||n>2000000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer binHeader=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);int binLen=binHeader.getInt();if(binHeader.getInt()!=0x004e4942||binLen<0||binLen%4!=0||binLen!=raw.length-28-n)throw new IOException(BAD);
  byte[] prefix=Arrays.copyOfRange(raw,28+n,raw.length);
  JSONArray buffers=doc.getJSONArray("buffers");if(buffers.length()!=1)throw new IOException(BAD);
  int declared=GlbScene060.idx(buffers.getJSONObject(0).get("byteLength"));if(binLen<declared||binLen-declared>3)throw new IOException(BAD);
  JSONArray mats=doc.getJSONArray("materials");int selected=-1;
  for(int i=0;i<mats.length();i++)if(materialName.equals(mats.getJSONObject(i).optString("name",null))){if(selected!=-1)throw new IOException(BAD);selected=i;}
  if(selected<0)throw new IOException(BAD);
  JSONObject material=mats.getJSONObject(selected);if(!"OPAQUE".equals(material.optString("alphaMode","OPAQUE")))throw new IOException(BAD);
  int primitiveCount=validateUV(doc,prefix,selected);
  File a=File.createTempFile("pbr-source-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);GlbScene060.Metrics old=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),null,null,old);}
   String preservedMeshes=doc.getJSONArray("meshes").toString(),preservedAccess=doc.getJSONArray("accessors").toString(),preservedNodes=doc.getJSONArray("nodes").toString();
   List<String> preservedMaterials=new ArrayList<>();for(int i=0;i<mats.length();i++)preservedMaterials.add(mats.getJSONObject(i).toString());
   ByteArrayOutputStream data=new ByteArrayOutputStream();data.write(prefix);int[] ids=new int[3],offsets=new int[3];
   JSONArray views=doc.getJSONArray("bufferViews"),images=array(doc,"images"),textures=array(doc,"textures");
   for(int i=0;i<3;i++){pad(data);offsets[i]=data.size();data.write(maps[i]);int vid=views.length();views.put(new JSONObject().put("buffer",0).put("byteOffset",offsets[i]).put("byteLength",maps[i].length));
    int iid=images.length();images.put(new JSONObject().put("bufferView",vid).put("mimeType","image/png"));ids[i]=textures.length();textures.put(new JSONObject().put("source",iid));}
   pad(data);buffers.getJSONObject(0).put("byteLength",data.size());
   JSONObject pbr=material.optJSONObject("pbrMetallicRoughness");if(pbr==null){if(material.has("pbrMetallicRoughness"))throw new IOException(BAD);pbr=new JSONObject();material.put("pbrMetallicRoughness",pbr);}
   pbr.put("baseColorFactor",new JSONArray().put(1).put(1).put(1).put(1)).put("baseColorTexture",info(ids[0])).put("metallicFactor",1).put("roughnessFactor",1).put("metallicRoughnessTexture",info(ids[2]));
   material.put("normalTexture",info(ids[1]).put("scale",1)).put("occlusionTexture",info(ids[2]).put("strength",1));
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8),bin=data.toByteArray();int jp=(4-js.length%4)%4,total=28+js.length+jp+bin.length;
   if(total>CAP)throw new IOException(BAD);
   ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)packed.put((byte)32);
   packed.putInt(bin.length).putInt(0x004e4942).put(bin);byte[] result=packed.array();
   int base=28+js.length+jp;if(!Arrays.equals(prefix,Arrays.copyOfRange(result,base,base+prefix.length)))throw new IOException(BAD);
   for(int i=0;i<3;i++)if(!Arrays.equals(maps[i],Arrays.copyOfRange(result,base+offsets[i],base+offsets[i]+maps[i].length)))throw new IOException(BAD);
   JSONObject verified=new JSONObject(new String(result,20,js.length,StandardCharsets.UTF_8));
   if(!preservedMeshes.equals(verified.getJSONArray("meshes").toString())||!preservedAccess.equals(verified.getJSONArray("accessors").toString())||!preservedNodes.equals(verified.getJSONArray("nodes").toString()))throw new IOException(BAD);
   for(int i=0;i<mats.length();i++)if(i!=selected&&!preservedMaterials.get(i).equals(verified.getJSONArray("materials").getJSONObject(i).toString()))throw new IOException(BAD);
   b=File.createTempFile("pbr-result-",".glb",cache);GlbFit062.write(b,result);GlbScene060.Metrics now=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),tris,null,now);}
   if(!same(old.dims,now.dims)||!same(old.lo,now.lo)||!same(old.hi,now.hi)||old.triangles!=now.triangles)throw new IOException(BAD);
   String preview="basecolor_uv0";byte[] png;
   try(FileInputStream in=new FileInputStream(b)){png=GlbPreview060.build(in.getChannel(),"iso",true).png;}
   catch(Exception e){preview="geometry_only";png=GlbPreview060.raster(tris,"iso",null);}
   JSONObject report=new JSONObject().put("material",materialName).put("selected_material_index",selected).put("primitives_in_material",primitiveCount).put("triangles",now.triangles).put("dimensions_m",GlbFit062.array(now.dims)).put("texture_size",new JSONArray().put(w).put(h)).put("source_sha256",ArtifactPhoto.sha(raw)).put("original_bin_prefix_sha256",ArtifactPhoto.sha(prefix)).put("embedded_sha256",new JSONObject().put("basecolor",ArtifactPhoto.sha(maps[0])).put("normal",ArtifactPhoto.sha(maps[1])).put("orm",ArtifactPhoto.sha(maps[2]))).put("texture_indices",new JSONObject().put("basecolor",ids[0]).put("normal",ids[1]).put("orm",ids[2])).put("preview",preview).put("normal_convention","OpenGL +Y assumed; not tested").put("orm_convention","R occlusion, G roughness, B metallic; preserved raw pixels");
   GlbFit062.Result r=new GlbFit062.Result();r.png=png;ByteArrayOutputStream zbuf=new ByteArrayOutputStream();
   try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",result);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=zbuf.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer="Przygotowałem kopię GLB z trzema mapami PBR w materiale "+materialName+": "+w+" × "+h+" px, "+primitiveCount+" prymitywów z UV0. Zachowałem geometrię, pozostałe materiały i wcześniejsze bajty BIN. "+(preview.equals("basecolor_uv0")?"Podgląd koloru UV0; ":"Podgląd geometrii bez koloru; ")+"nie renderowałem pełnego PBR ani nie sprawdziłem kierunku normalnych w silniku. ORM: R AO, G roughness, B metallic. Oryginały bez zmian. Pobierz ZIP.";
   return r;
  }finally{a.delete();if(b!=null)b.delete();}
 }
 static JSONObject info(int i)throws Exception{return new JSONObject().put("index",i).put("texCoord",0);}
}
