package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.Files;
import android.os.Debug;
import org.json.*;
/** Native ART benchmark of exact old scene method vs new method, actual GLB files. */
public final class TestGlbAliasValidation069 {
 static final int CAP=SceneRender066.CAP;static final String BAD=SceneRender066.BAD;
 static void need(boolean b)throws IOException{SceneRender066.need(b);}
 static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static List<double[][]> oldScene(File cache,byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||GlbScene060.idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  ByteBuffer bin=ByteBuffer.wrap(raw,28+n,raw.length-28-n).slice().order(ByteOrder.LITTLE_ENDIAN);
  File f=File.createTempFile("scene-render-",".glb",cache);
  try{
   GlbFit062.write(f,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),tris,null,m);}
   need(tris.size()>=1&&tris.size()<=20000);double max=0;for(int k=0;k<3;k++){max=Math.max(max,m.dims[k]);need(Math.abs(m.lo[k])<=100&&Math.abs(m.hi[k])<=100);}need(max>=.001&&max<=100);
   JSONArray imgs=doc.optJSONArray("images");need(!doc.has("images")||imgs!=null);if(imgs!=null){need(imgs.length()<=8);long total=0;for(int i=0;i<imgs.length();i++){
    JSONObject im=imgs.getJSONObject(i);Iterator<String> keys=im.keys();while(keys.hasNext())need(Arrays.asList("mimeType","bufferView","name","extras").contains(keys.next()));
    JSONObject v=doc.getJSONArray("bufferViews").getJSONObject(GlbScene060.idx(im.get("bufferView")));need(GlbScene060.idx(v.get("buffer"))==0&&!v.has("byteStride"));int start=v.optInt("byteOffset",0),length=GlbScene060.idx(v.get("byteLength"));need(start>=0&&length>=16&&(long)start+length<=doc.getJSONArray("buffers").getJSONObject(0).getLong("byteLength")&&(long)start+length<=bin.capacity());
    byte[] b=new byte[length];ByteBuffer q=bin.duplicate();q.position(start);q.get(b);int w,t;String type=im.getString("mimeType");
    if(type.equals("image/png")){PngAlpha056.Decoded g=PngAlpha056.decode(b);w=g.w;t=g.h;}
    else if(type.equals("image/jpeg")){JpegInfo056.Geometry g=JpegInfo056.inspect(new ByteArrayInputStream(b));need(g.p==8&&(g.c==1||g.c==3)&&(g.ori==null||g.ori==1)&&b[b.length-2]==(byte)255&&b[b.length-1]==(byte)217);w=g.w;t=g.h;}
    else throw new IOException(BAD);
    need(w>=1&&w<=1024&&t>=1&&t<=1024);total+=(long)w*t;need(total<=4L*1024*1024);
   }}
   return tris;
  }finally{f.delete();}
 }

 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static void equal(List<double[][]> a,List<double[][]> b){yes(a.size()==b.size(),"triangle count");for(int i=0;i<a.size();i++)yes(Arrays.deepEquals(a.get(i),b.get(i)),"geometry");}
 static byte[] read(File root,String name)throws Exception{return Files.readAllBytes(new File(root,name).toPath());}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);byte[] source=read(root,"prop.glb");String sha=ArtifactPhoto.sha(source);
  equal(oldScene(root,source),SceneRender066.scene(root,source)); // warm both actual paths
  long[] oldNs=new long[3],newNs=new long[3],oldAlloc=new long[3],newAlloc=new long[3];
  for(int i=0;i<3;i++){
   long a=allocated(),t=System.nanoTime();List<double[][]> before=oldScene(root,source);oldNs[i]=System.nanoTime()-t;oldAlloc[i]=allocated()-a;
   a=allocated();t=System.nanoTime();List<double[][]> after=SceneRender066.scene(root,source);newNs[i]=System.nanoTime()-t;newAlloc[i]=allocated()-a;equal(before,after);
  }
  long o=median(oldNs),n=median(newNs),oa=median(oldAlloc),na=median(newAlloc);
  yes(oa>na*2,"actual allocation reduction");yes(o>n*15/10,"actual latency reduction");
  // Actual portable output stays exact (raw source plus preview computed from old scene).
  SceneRender066.Result product=SceneRender066.build(root,source,new String[]{"prepare","prop.glb","threequarter","studio"});byte[] oldPreview=GlbPreview060.raster(oldScene(root,source),"iso",null);yes(Arrays.equals(oldPreview,product.png),"preview exact");
  Map<String,byte[]> result=new HashMap<>();
  try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(product.archive))){ZipEntry entry;while((entry=zip.getNextEntry())!=null){result.put(entry.getName(),ArtifactPhoto.readBounded(zip,CAP));zip.closeEntry();}}
  yes(result.size()==3&&Arrays.equals(result.get("model.glb"),source)&&Arrays.equals(result.get("preview.png"),oldPreview),"ZIP exact source and preview");
  yes(SketchEdit059.same(new JSONObject(new String(result.get("render.json"),StandardCharsets.UTF_8)),SceneRender066.recipe(source,"threequarter","studio")),"recipe exact");
  for(String name:new String[]{"wrongmime.glb","limit.glb","corrupt.glb"}){
   byte[] malformed=read(root,name);
   try{SceneRender066.scene(root,malformed);throw new AssertionError("accepted "+name);}catch(Exception expected){}
   try{oldScene(root,malformed);throw new AssertionError("old accepted "+name);}catch(Exception expected){}
  }
  yes(ArtifactPhoto.sha(read(root,"prop.glb")).equals(sha),"source unchanged");yes(ArtifactPhoto.sha(source).equals(sha),"input unchanged");
  yes(Arrays.stream(root.list()).noneMatch(nm->nm.startsWith("scene-render-")),"temp deleted");
  System.out.println("GLB alias validation069 actual ART old_ns="+o+" new_ns="+n+" old_alloc="+oa+" new_alloc="+na+" source_sha="+sha+" exact preview/recipe/source + logical bound/mime/corruption PASS");
 }
}
