package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class SceneRender066 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem renderu sceny. Wymagam samodzielnego statycznego GLB 2.0 do 6 MiB, do 20 tys. trójkątów, małych osadzonych tekstur PNG/JPG, bez animacji, rozszerzeń i plików zewnętrznych. Oryginał bez zmian.",INVALID="Nie wczytałem przenośnego zadania renderu. Wymagam ZIP z model.glb, render.json i preview.png (oraz environment.hdr dla HDRI), niezmienionych hashy i poprawnego profilu 512 px.",PREPARED="Przygotowałem przenośne zadanie renderu sceny 512 × 512. Załączony podgląd pokazuje wyłącznie geometrię, nie gotowy render. ZIP zawiera oryginalny GLB i receptę. W Windows wczytaj zadanie lub potwierdź użycie zaufanego Blendera, aby otrzymać rzeczywisty render. Nic nie wysyłam do internetu.";
 static final Pattern P=Pattern.compile("(?iu)(?:przygotuj|zrób|zrob|wyrenderuj)\\s+(?:mi\\s+)?render\\s+(?:sceny\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(z przodu|z ty[lł]u|z lewej|z prawej|z g[óo]ry|z ukosa)\\s+[śs]wiat[lł]o\\s+(studyjne|ciep[lł]e|mi[ęe]kkie)[?!]?");
 static final Pattern HDR=Pattern.compile("(?iu)(?:przygotuj|zrób|zrob|wyrenderuj)\\s+(?:mi\\s+)?render\\s+(?:sceny\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(z przodu|z ty[lł]u|z lewej|z prawej|z g[óo]ry|z ukosa)\\s+[śs]wiat[lł]o\\s+HDRI\\s+([A-Za-z0-9_./-]{1,160}\\.hdr)[?!]?");
 static final Pattern I=Pattern.compile("(?iu)(?:wczytaj|zaimportuj)\\s+zadanie\\s+renderu\\s+sceny\\s+z\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.zip)[?!]?");
 static String view(String s){switch(NaturalChat.fold(s)){case "z przodu":return "front";case "z tylu":return "back";case "z lewej":return "left";case "z prawej":return "right";case "z gory":return "top";case "z ukosa":return "threequarter";default:throw new IllegalArgumentException(BAD);}}
 static String light(String s){switch(NaturalChat.fold(s)){case "studyjne":return "studio";case "cieple":return "warm";case "miekkie":return "soft";default:throw new IllegalArgumentException(BAD);}}
 static String[] request(String text){Matcher m=P.matcher(text.trim());if(m.matches())return new String[]{"prepare",m.group(1),view(m.group(2)),light(m.group(3))};m=HDR.matcher(text.trim());if(m.matches())return new String[]{"prepare_hdri",m.group(1),view(m.group(2)),m.group(3)};m=I.matcher(text.trim());return m.matches()?new String[]{"import",m.group(1)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject recipe(byte[] raw,String view,String light)throws Exception{
  need(Arrays.asList("front","back","left","right","top","threequarter").contains(view)&&Arrays.asList("studio","warm","soft").contains(light));
  return new JSONObject().put("version",1).put("source_sha256",ArtifactPhoto.sha(raw)).put("camera",view).put("lighting",light).put("width",512).put("height",512).put("samples",48);
 }
 static JSONObject recipeHdri(byte[] raw,String view,byte[] env)throws Exception{
  need(Arrays.asList("front","back","left","right","top","threequarter").contains(view));int[] size=SceneHdri067.check(env);
  return new JSONObject().put("version",2).put("source_sha256",ArtifactPhoto.sha(raw)).put("camera",view).put("lighting","hdri").put("width",512).put("height",512).put("samples",48).put("hdri_sha256",ArtifactPhoto.sha(env)).put("hdri_size",new JSONArray().put(size[0]).put(size[1]));
 }
 static JSONObject checked(byte[] raw,JSONObject r)throws Exception{return checked(raw,r,null);}
 static JSONObject checked(byte[] raw,JSONObject r,byte[] env)throws Exception{
  JSONObject a=env==null?recipe(raw,r.getString("camera"),r.getString("lighting")):recipeHdri(raw,r.getString("camera"),env);
  need(r.length()==a.length()&&r.get("version") instanceof Integer&&r.get("width") instanceof Integer&&r.get("height") instanceof Integer&&r.get("samples") instanceof Integer&&SketchEdit059.same(a,r));return a;
 }
 static List<double[][]> scene(File cache,byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||GlbScene060.idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,28+n,raw.length-28-n).slice().order(ByteOrder.LITTLE_ENDIAN);
  File f=File.createTempFile("scene-render-",".glb",cache);
  try{
   GlbFit062.write(f,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),tris,null,m);}
   need(tris.size()>=1&&tris.size()<=20000);double max=0;for(int k=0;k<3;k++){max=Math.max(max,m.dims[k]);need(Math.abs(m.lo[k])<=100&&Math.abs(m.hi[k])<=100);}need(max>=.001&&max<=100);
   JSONArray imgs=doc.optJSONArray("images");need(!doc.has("images")||imgs!=null);if(imgs!=null){need(imgs.length()<=8);long total=0;Map<String,int[]> verifiedDimensions=new HashMap<>();for(int i=0;i<imgs.length();i++){
    JSONObject im=imgs.getJSONObject(i);Iterator<String> keys=im.keys();while(keys.hasNext())need(Arrays.asList("mimeType","bufferView","name","extras").contains(keys.next()));
    JSONObject v=doc.getJSONArray("bufferViews").getJSONObject(GlbScene060.idx(im.get("bufferView")));need(GlbScene060.idx(v.get("buffer"))==0&&!v.has("byteStride"));int start=v.optInt("byteOffset",0),length=GlbScene060.idx(v.get("byteLength"));need(start>=0&&length>=16&&(long)start+length<=doc.getJSONArray("buffers").getJSONObject(0).getLong("byteLength")&&(long)start+length<=bin.capacity());
    String type=im.getString("mimeType");need(type.equals("image/png")||type.equals("image/jpeg"));
    // Same exact byte range and MIME inside the same private input, not a
    // persistent cache. Every alias still counts toward the texel bound.
    String key=start+":"+length+":"+type;int[] dimensions=verifiedDimensions.get(key);int w,t;
    if(dimensions==null){
     byte[] b=new byte[length];ByteBuffer q=bin.duplicate();q.position(start);q.get(b);
     if(type.equals("image/png")){PngAlpha056.Decoded g=PngAlpha056.decode(b);w=g.w;t=g.h;}
     else{JpegInfo056.Geometry g=JpegInfo056.inspect(new ByteArrayInputStream(b));need(g.p==8&&(g.c==1||g.c==3)&&(g.ori==null||g.ori==1)&&b[b.length-2]==(byte)255&&b[b.length-1]==(byte)217);w=g.w;t=g.h;}
     need(w>=1&&w<=1024&&t>=1&&t<=1024);verifiedDimensions.put(key,new int[]{w,t});
    }else{w=dimensions[0];t=dimensions[1];}
    total+=(long)w*t;need(total<=4L*1024*1024);
   }}
   return tris;
  }finally{f.delete();}
 }
 static class Imported {byte[] raw,env;JSONObject recipe;Imported(byte[] raw,JSONObject r,byte[] env){this.raw=raw;recipe=r;this.env=env;}}
 static Imported imported(byte[] blob)throws Exception{
  need(blob.length>=1&&blob.length<=ArtifactPhoto.MAX_ZIP);Map<String,byte[]> entries=new HashMap<>();
  try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(blob))){
   ZipEntry e;while((e=zip.getNextEntry())!=null){String name=e.getName();need(!e.isDirectory()&&!entries.containsKey(name)&&Arrays.asList("model.glb","render.json","preview.png","environment.hdr").contains(name));
    int limit=name.equals("model.glb")?CAP:name.equals("render.json")?1024:name.equals("environment.hdr")?SceneHdri067.CAP:6*1024*1024;
    byte[] raw=ArtifactPhoto.readBounded(zip,limit);need(raw.length>=1);entries.put(name,raw);zip.closeEntry();}
  }
  need(entries.containsKey("model.glb")&&entries.containsKey("render.json")&&entries.containsKey("preview.png")&&(entries.size()==3||entries.size()==4&&entries.containsKey("environment.hdr")));String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(entries.get("render.json"))).toString();JsonFormat052.validate(s);
  byte[] raw=entries.get("model.glb"),env=entries.get("environment.hdr");return new Imported(raw,checked(raw,new JSONObject(s),env),env);
 }
 static class Result{byte[] archive,png;JSONObject recipe;}
 static Result build(File cache,byte[] raw,String[] cmd)throws Exception{return build(cache,raw,cmd,null);}
 static Result build(File cache,byte[] raw,String[] cmd,byte[] env)throws Exception{
  JSONObject r;if(cmd[0].equals("prepare"))r=recipe(raw,cmd[2],cmd[3]);else if(cmd[0].equals("prepare_hdri"))r=recipeHdri(raw,cmd[2],env);else{Imported i=imported(raw);raw=i.raw;r=i.recipe;env=i.env;}
  checked(raw,r,env);List<double[][]> tris=scene(cache,raw);Result result=new Result();result.recipe=r;result.png=GlbPreview060.raster(tris,"iso",null);
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",raw);GlbFit062.zip(zip,"render.json",r.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(zip,"preview.png",result.png);if(env!=null)GlbFit062.zip(zip,"environment.hdr",env);}
  result.archive=bytes.toByteArray();need(result.archive.length<=ArtifactPhoto.MAX_ZIP);return result;
 }
}
