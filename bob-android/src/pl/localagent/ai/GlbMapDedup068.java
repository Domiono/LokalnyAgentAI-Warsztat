package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class GlbMapDedup068{
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB do 6 MiB, rozłącznych zakresów BIN, poprawnych osadzonych PNG/JPEG i bez dodatkowych rozszerzeń. Oryginał bez zmian.";
 static final String SAME="Nie znalazłem oddzielnie zapisanych identycznych map obrazu dających oszczędność rozmiaru. Nie utworzyłem kopii.";
 static final Pattern P=Pattern.compile("(?iu)(?:połącz|polacz|usuń|usun|zoptymalizuj)\\s+(?:bezstratnie\\s+)?(?:powtarzające się|powtarzajace sie|identyczne|zduplikowane|podwójne|podwojne)\\s+(?:osadzone\\s+)?(?:tekstury|mapy)(?:\\s+obrazu)?\\s+w\\s+modelu\\s+(?:GLB\\s+)?([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?");
 static String request(String text){Matcher m=P.matcher(text.trim());return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static byte[] slice(byte[] a,int[] r){return Arrays.copyOfRange(a,r[0],r[1]);}
 static int idx(JSONObject d,String k)throws Exception{return GlbScene060.idx(d.get(k));}
 static int start(JSONObject d)throws Exception{return d.has("byteOffset")?idx(d,"byteOffset"):0;}
 static JSONObject parse(byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||idx(doc,"scene")==0));GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);need(bin.getInt()==raw.length-28-n&&bin.getInt()==0x004e4942);return doc;
 }
 static byte[] bin(byte[] raw){int n=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).getInt(12);return Arrays.copyOfRange(raw,28+n,raw.length);}
 static byte[] pack(JSONObject doc,byte[] bin)throws Exception{byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int jp=(4-js.length%4)%4,total=28+js.length+jp+bin.length;need(total<=CAP);ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)out.put((byte)32);out.putInt(bin.length).putInt(0x004e4942).put(bin);return out.array();}
 static void equalTriangles(List<double[][]> a,List<double[][]> b)throws Exception{need(a.size()==b.size());for(int i=0;i<a.size();i++)need(Arrays.deepEquals(a.get(i),b.get(i)));}
 static GlbFit062.Result optimize(File cache,byte[] raw)throws Exception{
  JSONObject doc=parse(raw),original=new JSONObject(doc.toString());byte[] oldbin=bin(raw);List<double[][]> before=SceneRender066.scene(cache,raw);
  JSONArray views=doc.getJSONArray("bufferViews"),images=doc.getJSONArray("images"),access=doc.getJSONArray("accessors"),buffers=doc.getJSONArray("buffers");int bs=idx(buffers.getJSONObject(0),"byteLength");need(buffers.length()==1&&oldbin.length>=bs&&oldbin.length-bs<=3&&views.length()>=1&&views.length()<=3000);
  List<int[]> spans=new ArrayList<>();for(int i=0;i<views.length();i++){JSONObject v=views.getJSONObject(i);int s=start(v),len=idx(v,"byteLength");need(idx(v,"buffer")==0&&len>0&&(long)s+len<=bs);spans.add(new int[]{s,s+len});}
  List<int[]> sorted=new ArrayList<>(spans);sorted.sort(Comparator.comparingInt(a->a[0]));for(int i=1;i<sorted.size();i++)need(sorted.get(i-1)[1]<=sorted.get(i)[0]);
  Set<Integer> accessviews=new HashSet<>();for(int i=0;i<access.length();i++){JSONObject a=access.getJSONObject(i);need(!a.has("sparse"));if(a.has("bufferView"))accessviews.add(idx(a,"bufferView"));}
  Map<Integer,Integer> rep=new HashMap<>(),duplicates=new HashMap<>();Map<String,Integer> seen=new HashMap<>();
  for(int i=0;i<images.length();i++){JSONObject im=images.getJSONObject(i);int v=idx(im,"bufferView");need(v<views.length()&&!accessviews.contains(v));Iterator<String> keys=views.getJSONObject(v).keys();while(keys.hasNext())need(Arrays.asList("buffer","byteOffset","byteLength").contains(keys.next()));byte[] blob=slice(oldbin,spans.get(v));String key=im.getString("mimeType")+":"+ArtifactPhoto.sha(blob)+":"+blob.length;
   if(rep.containsKey(v))continue;if(seen.containsKey(key)){int first=seen.get(key);need(Arrays.equals(blob,slice(oldbin,spans.get(first))));rep.put(v,first);duplicates.put(v,first);}else{seen.put(key,v);rep.put(v,v);}
  }
  if(duplicates.isEmpty())throw new IOException(SAME);
  Map<Integer,Integer> remap=new HashMap<>();JSONArray newviews=new JSONArray();ByteArrayOutputStream data=new ByteArrayOutputStream();
  for(int i=0;i<spans.size();i++){if(duplicates.containsKey(i))continue;GlbTextureReduce065.pad(data);JSONObject v=new JSONObject(views.getJSONObject(i).toString());v.put("byteOffset",data.size());remap.put(i,newviews.length());newviews.put(v);data.write(slice(oldbin,spans.get(i)));}
  for(Map.Entry<Integer,Integer> e:duplicates.entrySet())remap.put(e.getKey(),remap.get(e.getValue()));GlbTextureReduce065.pad(data);buffers.getJSONObject(0).put("byteLength",data.size());doc.put("bufferViews",newviews);
  for(int i=0;i<access.length();i++){JSONObject a=access.getJSONObject(i);if(a.has("bufferView"))a.put("bufferView",remap.get(idx(a,"bufferView")));}
  for(int i=0;i<images.length();i++){JSONObject im=images.getJSONObject(i);im.put("bufferView",remap.get(idx(im,"bufferView")));}
  byte[] out=pack(doc,data.toByteArray());if(out.length>=raw.length)throw new IOException(SAME);JSONObject verified=parse(out);byte[] nb=bin(out);List<double[][]> after=SceneRender066.scene(cache,out);equalTriangles(before,after);
  for(String k:new String[]{"nodes","scenes","meshes","materials","textures","samplers"})need(Objects.equals(original.has(k)?original.get(k).toString():null,verified.has(k)?verified.get(k).toString():null));
  JSONArray vv=verified.getJSONArray("bufferViews");
  for(int i=0;i<spans.size();i++){JSONObject v=vv.getJSONObject(remap.get(i));int s=start(v),len=idx(v,"byteLength");need(Arrays.equals(slice(oldbin,spans.get(i)),Arrays.copyOfRange(nb,s,s+len)));}
  for(String field:new String[]{"images","accessors"}){JSONArray a=original.getJSONArray(field),b=verified.getJSONArray(field);need(a.length()==b.length());for(int i=0;i<a.length();i++){JSONObject aa=new JSONObject(a.getJSONObject(i).toString());if(aa.has("bufferView"))aa.put("bufferView",remap.get(idx(aa,"bufferView")));need(aa.toString().equals(b.getJSONObject(i).toString()));}}
  double[] low={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},high={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};for(double[][] t:after)for(double[] p:t)for(int k=0;k<3;k++){low[k]=Math.min(low[k],p[k]);high[k]=Math.max(high[k],p[k]);}double[] dims={high[0]-low[0],high[1]-low[1],high[2]-low[2]};
  JSONObject report=new JSONObject().put("file_before",raw.length).put("file_after",out.length).put("saved_bytes",raw.length-out.length).put("shared_payloads",duplicates.size()).put("image_aliases",images.length()).put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(out)).put("triangles",after.size()).put("dimensions_m",GlbFit062.array(dims)).put("all_image_and_accessor_bytes_identical",true);
  byte[] png=GlbPreview060.raster(after,"iso",null);ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",out);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  GlbFit062.Result r=new GlbFit062.Result();r.png=png;r.archive=zbuf.toByteArray();need(r.archive.length<=ArtifactPhoto.MAX_ZIP);r.answer="Połączyłem "+duplicates.size()+" powtarzanych zapisów obrazów bezstratnie. GLB "+raw.length+" → "+out.length+" B, zaoszczędzone "+(raw.length-out.length)+" B. Zachowane wszystkie "+images.length()+" obrazy i ich nazwy, materiały, UV oraz "+after.size()+" trójkątów. Podgląd geometrii; rozmiar pliku, nie pomiar RAM, VRAM ani FPS. Oryginał bez zmian.";return r;
 }
}
