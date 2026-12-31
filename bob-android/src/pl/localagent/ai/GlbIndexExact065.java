package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbIndexExact065{
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kopii GLB. Obsługuję samodzielny statyczny GLB 2.0 do 6 MiB, rozłączne zakresy BIN i nieindeksowane TRIANGLES z gęstymi atrybutami float32. Nie zmieniam animacji, skinningu, morphów ani rozszerzeń. Oryginał bez zmian.";
 static final String SAME="Nie znalazłem nieindeksowanej siatki z bezpiecznym zyskiem bajtów przy łączeniu identycznych wierzchołków. Nie utworzyłem kopii.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:zoptymalizuj|zindeksuj)\\s+(?:bezstratnie\\s+)?(?:wierzchołki|wierzcholki|siatkę|siatke)\\s+GLB\\s+(?:w\\s+pliku\\s+)?([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static int idx(Object v)throws Exception{return GlbScene060.idx(v);}
 static JSONObject get(JSONArray a,Object i)throws Exception{return a.getJSONObject(idx(i));}
 static int field(JSONObject o,String k,int fallback)throws Exception{return o.has(k)?idx(o.get(k)):fallback;}
 static int width(String name,JSONObject a)throws Exception{
  if(idx(a.get("componentType"))!=5126||a.optBoolean("normalized",false)||a.has("sparse"))throw new IOException(BAD);
  String t=a.getString("type");
  if((name.equals("POSITION")||name.equals("NORMAL"))&&t.equals("VEC3"))return 12;
  if(name.equals("TANGENT")&&t.equals("VEC4"))return 16;
  if(name.matches("TEXCOORD_[0-3]")&&t.equals("VEC2"))return 8;
  if(name.matches("COLOR_[0-1]")&&(t.equals("VEC3")||t.equals("VEC4")))return t.equals("VEC3")?12:16;
  throw new IOException(BAD);
 }
 static final class Field{final int a,v,o,w,s;Field(int a,int v,int o,int w,int s){this.a=a;this.v=v;this.o=o;this.w=w;this.s=s;}}
 static final class BytesKey{final byte[] key;final int hash;BytesKey(byte[] k){key=k;hash=Arrays.hashCode(k);}public int hashCode(){return hash;}public boolean equals(Object o){return o instanceof BytesKey&&Arrays.equals(key,((BytesKey)o).key);}}
 static final class Plan{List<Field> fields;Map<Integer,List<Field>> groups;List<Integer> first;int[] order;int oldBytes,newBytes;}
 static Plan plan(JSONObject p,JSONArray acc,JSONArray views,List<int[]> segments,Map<Integer,Set<Integer>> viewAccess,Map<Integer,Integer> refs,Set<Integer> imageViews,byte[] oldbin)throws Exception{
  JSONObject attrs=p.getJSONObject("attributes");int count=idx(get(acc,attrs.get("POSITION")).get("count"));
  if(count<3||count>60000||count%3!=0||attrs.length()<1||attrs.length()>12)throw new IOException(BAD);
  List<String> names=new ArrayList<>();Iterator<String> it=attrs.keys();while(it.hasNext())names.add(it.next());Collections.sort(names);
  List<Field> fields=new ArrayList<>();Map<Integer,List<Field>> groups=new LinkedHashMap<>();int keySize=0;
  for(String name:names){
   int i=idx(attrs.get(name));JSONObject a=acc.getJSONObject(i);int w=width(name,a),v=idx(a.get("bufferView"));JSONObject view=views.getJSONObject(v);
   int o=field(a,"byteOffset",0),stride=field(view,"byteStride",w);int[] range=segments.get(v);
   if(refs.getOrDefault(i,0)!=1||idx(a.get("count"))!=count||imageViews.contains(v)||stride<w||stride>252||stride%4!=0||o%4!=0||o+w>stride||range[1]-range[0]!=stride*count)throw new IOException(BAD);
   Field f=new Field(i,v,o,w,stride);fields.add(f);groups.computeIfAbsent(v,k->new ArrayList<>()).add(f);keySize+=w;
  }
  for(Map.Entry<Integer,List<Field>> e:groups.entrySet()){
   Set<Integer> ids=new HashSet<>(),strides=new HashSet<>();for(Field f:e.getValue()){ids.add(f.a);strides.add(f.s);}
   if(!ids.equals(viewAccess.get(e.getKey()))||strides.size()!=1||(ids.size()>1&&!views.getJSONObject(e.getKey()).has("byteStride")))throw new IOException(BAD);
  }
  HashMap<BytesKey,Integer> table=new HashMap<>();List<Integer> first=new ArrayList<>();int[] order=new int[count];
  for(int j=0;j<count;j++){
   byte[] key=new byte[keySize];int k=0;
   for(Field f:fields){System.arraycopy(oldbin,segments.get(f.v)[0]+j*f.s+f.o,key,k,f.w);k+=f.w;}
   ByteBuffer floats=ByteBuffer.wrap(key).order(ByteOrder.LITTLE_ENDIAN);while(floats.hasRemaining())if(!Float.isFinite(floats.getFloat()))throw new IOException(BAD);
   BytesKey b=new BytesKey(key);Integer index=table.get(b);
   if(index==null){index=first.size();first.add(j);table.put(b,index);}order[j]=index;
  }
  int oldBytes=0,newBytes=0;for(Map.Entry<Integer,List<Field>> e:groups.entrySet()){int[] s=segments.get(e.getKey());oldBytes+=s[1]-s[0];newBytes+=first.size()*e.getValue().get(0).s;}
  if(first.size()>=count||oldBytes<=newBytes+2*count)throw new IOException(SAME);
  Plan plan=new Plan();plan.fields=fields;plan.groups=groups;plan.first=first;plan.order=order;plan.oldBytes=oldBytes;plan.newBytes=newBytes;return plan;
 }
 static byte[] value(JSONObject doc,byte[] data,int index,int j,int w)throws Exception{
  JSONObject a=get(doc.getJSONArray("accessors"),index),v=get(doc.getJSONArray("bufferViews"),a.get("bufferView"));
  int i=field(v,"byteOffset",0)+field(a,"byteOffset",0)+j*field(v,"byteStride",w);return Arrays.copyOfRange(data,i,i+w);
 }
 static void pad(ByteArrayOutputStream d){while(d.size()%4!=0)d.write(0);}
 static GlbFit062.Result optimize(File cache,byte[] raw)throws Exception{
  if(raw.length<28||raw.length>CAP)throw new IOException(BAD);ByteBuffer head=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(head.getInt()!=0x46546c67||head.getInt()!=2||head.getInt()!=raw.length)throw new IOException(BAD);
  int n=head.getInt();if(head.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);
  JSONObject doc=new JSONObject(s),original=new JSONObject(s);
  if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer bh=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);int binLen=bh.getInt();if(bh.getInt()!=0x004e4942||binLen<0||binLen%4!=0||binLen!=raw.length-28-n)throw new IOException(BAD);
  byte[] oldbin=Arrays.copyOfRange(raw,28+n,raw.length);JSONArray views=doc.getJSONArray("bufferViews"),acc=doc.getJSONArray("accessors"),buffers=doc.getJSONArray("buffers"),meshes=doc.getJSONArray("meshes");
  if(buffers.length()!=1||views.length()<1||views.length()>3000||acc.length()<1||acc.length()>3000)throw new IOException(BAD);
  int bs=idx(buffers.getJSONObject(0).get("byteLength"));if(binLen<bs||binLen-bs>3)throw new IOException(BAD);
  List<int[]> segments=new ArrayList<>();
  for(int i=0;i<views.length();i++){JSONObject v=views.getJSONObject(i);int start=field(v,"byteOffset",0),len=idx(v.get("byteLength"));if(idx(v.get("buffer"))!=0||len<=0||(long)start+len>bs)throw new IOException(BAD);segments.add(new int[]{start,start+len});}
  List<int[]> sorted=new ArrayList<>(segments);sorted.sort(Comparator.comparingInt(a->a[0]));for(int i=1;i<sorted.size();i++)if(sorted.get(i-1)[1]>sorted.get(i)[0])throw new IOException(BAD);
  Map<Integer,Set<Integer>> viewAccess=new HashMap<>();for(int i=0;i<acc.length();i++){JSONObject a=acc.getJSONObject(i);if(a.has("sparse"))throw new IOException(BAD);if(a.has("bufferView"))viewAccess.computeIfAbsent(idx(a.get("bufferView")),k->new HashSet<>()).add(i);}
  Set<Integer> imageViews=new HashSet<>();JSONArray imgs=doc.optJSONArray("images");if(imgs!=null)for(int i=0;i<imgs.length();i++)imageViews.add(idx(imgs.getJSONObject(i).get("bufferView")));
  Map<Integer,Integer> refs=new HashMap<>();
  for(int mi=0;mi<meshes.length();mi++){JSONArray ps=meshes.getJSONObject(mi).getJSONArray("primitives");for(int pi=0;pi<ps.length();pi++){
   JSONObject p=ps.getJSONObject(pi),a=p.getJSONObject("attributes");Iterator<String> it=a.keys();while(it.hasNext()){int i=idx(a.get(it.next()));refs.put(i,refs.getOrDefault(i,0)+1);}
   if(p.has("indices")){int i=idx(p.get("indices"));refs.put(i,refs.getOrDefault(i,0)+1);}
  }}
  File input=File.createTempFile("index-src-",".glb",cache),output=null;
  try{
   GlbFit062.write(input,raw);GlbScene060.Metrics old=new GlbScene060.Metrics();List<double[][]> oldTris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(input)){GlbScene060.inspect(in.getChannel(),oldTris,null,old);}
   Map<Integer,byte[]> mods=new HashMap<>();List<byte[]> newIndices=new ArrayList<>();JSONArray changes=new JSONArray();int skipped=0,originalVerts=0,uniqueVerts=0,vertexBytesBefore=0,vertexBytesAfter=0;
   for(int mi=0;mi<meshes.length();mi++){JSONArray ps=meshes.getJSONObject(mi).getJSONArray("primitives");for(int pi=0;pi<ps.length();pi++){
    JSONObject p=ps.getJSONObject(pi);if(p.has("indices")||field(p,"mode",4)!=4){skipped++;continue;}
    Plan plan;try{plan=plan(p,acc,views,segments,viewAccess,refs,imageViews,oldbin);}catch(Exception e){skipped++;continue;}
    for(Map.Entry<Integer,List<Field>> e:plan.groups.entrySet()){
     int stride=e.getValue().get(0).s,start=segments.get(e.getKey())[0];
     byte[] bytes=new byte[plan.first.size()*stride];for(int i=0;i<plan.first.size();i++)System.arraycopy(oldbin,start+plan.first.get(i)*stride,bytes,i*stride,stride);mods.put(e.getKey(),bytes);
    }
    for(Field f:plan.fields)acc.getJSONObject(f.a).put("count",plan.first.size());
    int ai=acc.length(),vi=views.length()+newIndices.size(),count=plan.order.length;
    acc.put(new JSONObject().put("bufferView",vi).put("componentType",5123).put("count",count).put("type","SCALAR").put("min",new JSONArray().put(0)).put("max",new JSONArray().put(plan.first.size()-1)));p.put("indices",ai);
    ByteBuffer ids=ByteBuffer.allocate(count*2).order(ByteOrder.LITTLE_ENDIAN);for(int i:plan.order)ids.putShort((short)i);newIndices.add(ids.array());
    changes.put(new JSONObject().put("mesh",mi).put("primitive",pi).put("old_vertices",count).put("new_vertices",plan.first.size()).put("vertex_bytes_before",plan.oldBytes).put("vertex_and_index_bytes_after",plan.newBytes+count*2));
    originalVerts+=count;uniqueVerts+=plan.first.size();vertexBytesBefore+=plan.oldBytes;vertexBytesAfter+=plan.newBytes+count*2;
   }}
   if(mods.isEmpty())throw new IOException(SAME);
   ByteArrayOutputStream data=new ByteArrayOutputStream();for(int i=0;i<segments.size();i++){int[] range=segments.get(i);pad(data);byte[] blob=mods.get(i);if(blob==null)blob=Arrays.copyOfRange(oldbin,range[0],range[1]);views.getJSONObject(i).put("byteOffset",data.size()).put("byteLength",blob.length);data.write(blob);}
   for(byte[] blob:newIndices){pad(data);views.put(new JSONObject().put("buffer",0).put("byteOffset",data.size()).put("byteLength",blob.length).put("target",34963));data.write(blob);}
   pad(data);buffers.getJSONObject(0).put("byteLength",data.size());byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8),bin=data.toByteArray();int jp=(4-js.length%4)%4,total=28+js.length+jp+bin.length;
   if(total>CAP)throw new IOException(BAD);if(total>=raw.length)throw new IOException(SAME);
   ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)packed.put((byte)32);
   packed.putInt(bin.length).putInt(0x004e4942).put(bin);byte[] result=packed.array();
   int base=28+js.length+jp;JSONObject verified=new JSONObject(new String(result,20,js.length,StandardCharsets.UTF_8));byte[] nb=Arrays.copyOfRange(result,base,result.length);
   for(int i=0;i<segments.size();i++){int[] range=segments.get(i);byte[] expect=mods.get(i);if(expect==null)expect=Arrays.copyOfRange(oldbin,range[0],range[1]);JSONObject v=verified.getJSONArray("bufferViews").getJSONObject(i);int off=idx(v.get("byteOffset")),len=idx(v.get("byteLength"));if(!Arrays.equals(expect,Arrays.copyOfRange(nb,off,off+len)))throw new IOException(BAD);}
   for(String k:new String[]{"nodes","scenes","materials","textures","images"})if(!Objects.equals(original.has(k)?original.get(k).toString():null,verified.has(k)?verified.get(k).toString():null))throw new IOException(BAD);
   for(int c=0;c<changes.length();c++){
    JSONObject change=changes.getJSONObject(c);int mi=change.getInt("mesh"),pi=change.getInt("primitive"),count=change.getInt("old_vertices"),unique=change.getInt("new_vertices");
    JSONObject p=original.getJSONArray("meshes").getJSONObject(mi).getJSONArray("primitives").getJSONObject(pi),q=verified.getJSONArray("meshes").getJSONObject(mi).getJSONArray("primitives").getJSONObject(pi);
    JSONObject ia=get(verified.getJSONArray("accessors"),q.get("indices")),iv=get(verified.getJSONArray("bufferViews"),ia.get("bufferView"));
    ByteBuffer ib=ByteBuffer.wrap(nb).order(ByteOrder.LITTLE_ENDIAN);int io=idx(iv.get("byteOffset"));if(idx(ia.get("count"))!=count)throw new IOException(BAD);
    JSONObject attrs=p.getJSONObject("attributes");Iterator<String> it=attrs.keys();while(it.hasNext()){
     String name=it.next();int ai=idx(attrs.get(name)),ni=idx(q.getJSONObject("attributes").get(name)),w=width(name,get(original.getJSONArray("accessors"),ai));
     for(int j=0;j<count;j++){int ix=Short.toUnsignedInt(ib.getShort(io+2*j));if(ix>=unique||!Arrays.equals(value(original,oldbin,ai,j,w),value(verified,nb,ni,ix,w)))throw new IOException(BAD);}
    }
   }
   output=File.createTempFile("index-copy-",".glb",cache);GlbFit062.write(output,result);GlbScene060.Metrics now=new GlbScene060.Metrics();List<double[][]> newTris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(output)){GlbScene060.inspect(in.getChannel(),newTris,null,now);}
   if(oldTris.size()!=newTris.size()||!Arrays.equals(old.dims,now.dims)||!Arrays.equals(old.lo,now.lo)||!Arrays.equals(old.hi,now.hi)||old.triangles!=now.triangles||old.instances!=now.instances||old.primitives!=now.primitives)throw new IOException(BAD);
   for(int i=0;i<oldTris.size();i++)if(!Arrays.deepEquals(oldTris.get(i),newTris.get(i)))throw new IOException(BAD);
   byte[] png=GlbPreview060.raster(newTris,"iso",null);
   JSONObject report=new JSONObject().put("optimized_primitives",changes.length()).put("skipped_primitives",skipped).put("vertices_before",originalVerts).put("vertices_after",uniqueVerts).put("vertex_bytes_before",vertexBytesBefore).put("vertices_indices_bytes_after",vertexBytesAfter).put("file_before",raw.length).put("file_after",result.length).put("triangles",now.triangles).put("dimensions_m",GlbFit062.array(now.dims)).put("changes",changes).put("proof","expanded attribute bytes and world-space triangle order exactly match; no triangle simplification or FPS estimate");
   ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",result);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   GlbFit062.Result r=new GlbFit062.Result();r.png=png;r.archive=zbuf.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer="Zindeksowałem bezstratnie "+changes.length()+" prymitywów GLB, wierzchołki "+originalVerts+" → "+uniqueVerts+"; bajty wierzchołków z nowymi indeksami "+vertexBytesBefore+" → "+vertexBytesAfter+" B. Plik "+raw.length+" → "+result.length+" B. Wszystkie "+now.triangles+" trójkątów i rozwinięte atrybuty UV/normalnych pozostały identyczne; pominięte prymitywy "+skipped+". To nie redukcja trójkątów ani pomiar FPS. Oryginał bez zmian.";
   return r;
  }finally{input.delete();if(output!=null)output.delete();}
 }
}
