package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class GlbTextureReduce065{
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, rozłącznych zakresów BIN, osadzonych PNG RGB/RGBA 8-bit do 1 MP oraz jednoznacznego zastosowania map. Oryginał bez zmian.";
 static final String SAME="Żadna obsługiwana mapa PNG nie wymaga zmniejszenia. Nie utworzyłem kopii.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:zmniejsz|zoptymalizuj)\\s+(?:osadzone\\s+)?tekstury\\s+PNG\\s+w\\s+modelu\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+do\\s+(?:maksymalnie\\s+)?([0-9]{1,4})\\s*px[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static JSONArray arr(JSONObject d,String k)throws Exception{return d.has(k)?d.getJSONArray(k):new JSONArray();}
 static void role(JSONObject m,String key,String kind,JSONArray textures,List<Set<String>> roles)throws Exception{
  if(!m.has(key))return;JSONObject info=m.getJSONObject(key),t=textures.getJSONObject(GlbScene060.idx(info.get("index")));roles.get(GlbScene060.idx(t.get("source"))).add(kind);
 }
 static List<Set<String>> roles(JSONObject d)throws Exception{
  JSONArray tx=arr(d,"textures"),imgs=arr(d,"images"),mats=arr(d,"materials");
  if(tx.length()>100||imgs.length()>100||mats.length()>100)throw new IOException(BAD);
  List<Set<String>> out=new ArrayList<>();for(int i=0;i<imgs.length();i++)out.add(new HashSet<>());
  for(int i=0;i<mats.length();i++){
   JSONObject m=mats.getJSONObject(i),p=m.has("pbrMetallicRoughness")?m.getJSONObject("pbrMetallicRoughness"):new JSONObject();
   role(p,"baseColorTexture","srgb",tx,out);role(m,"emissiveTexture","srgb",tx,out);
   role(m,"normalTexture","normal",tx,out);role(p,"metallicRoughnessTexture","linear",tx,out);role(m,"occlusionTexture","linear",tx,out);
  }return out;
 }
 static int rounded(double x){return (int)Math.max(0,Math.min(255,Math.floor(x+.5)));}
 static byte[] half(int w,int h,int ch,byte[] pixels,String kind)throws Exception{
  int W=(w+1)/2,H=(h+1)/2;byte[] out=new byte[W*H*ch];int[] idx=new int[4];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int n=0,off=(y*W+x)*ch;
   for(int sy=2*y;sy<Math.min(h,2*y+2);sy++)for(int sx=2*x;sx<Math.min(w,2*x+2);sx++)idx[n++]=(sy*w+sx)*ch;
   if(kind.equals("srgb")){
    double weight=0;for(int j=0;j<n;j++)weight+=ch==4?(pixels[idx[j]+3]&255)/255.:1.;
    for(int k=0;k<3;k++){
     double sum=0;for(int j=0;j<n;j++){double a=ch==4?(pixels[idx[j]+3]&255)/255.:1.;sum+=GlbBaseColor060.LUT[pixels[idx[j]+k]&255]*a;}
     out[off+k]=(byte)(weight>0?GlbBaseColor060.encode(sum/weight):0);
    }
    if(ch==4)out[off+3]=(byte)rounded(255*weight/n);
   }else if(kind.equals("normal")){
    double[] v=new double[3];double sq=0;
    for(int k=0;k<3;k++){for(int j=0;j<n;j++)v[k]+=(pixels[idx[j]+k]&255)/255.*2-1;v[k]/=n;sq+=v[k]*v[k];}
    double length=Math.sqrt(sq);if(length<=1e-3){v[0]=0;v[1]=0;v[2]=1;}else for(int k=0;k<3;k++)v[k]/=length;
    for(int k=0;k<3;k++)out[off+k]=(byte)rounded((v[k]+1)*127.5);if(ch==4)out[off+3]=(byte)255;
   }else if(kind.equals("linear")){
    for(int k=0;k<ch;k++){int sum=0;for(int j=0;j<n;j++)sum+=pixels[idx[j]+k]&255;out[off+k]=(byte)rounded(sum/(double)n);}
   }else throw new IOException(BAD);
  }return out;
 }
 static byte[] png(int w,int h,int ch,byte[] pixels)throws Exception{
  if((ch!=3&&ch!=4)||pixels.length!=w*h*ch)throw new IOException(BAD);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(w);b.writeInt(h);b.write(new byte[]{8,(byte)(ch==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(pixels,y*w*ch,w*ch);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}return bytes.toByteArray();
 }
 static final class Img {byte[] raw;int w,h,W,H;}
 static Img reduce(byte[] raw,int limit,String kind)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);
  if((d.ch!=3&&d.ch!=4)||(!kind.equals("srgb")&&(d.zero!=0||d.partial!=0||d.opaque!=(long)d.w*d.h)))throw new IOException(BAD);
  Img r=new Img();r.w=d.w;r.h=d.h;r.W=d.w;r.H=d.h;byte[] pixels=d.pixels;
  while(Math.max(r.W,r.H)>limit){pixels=half(r.W,r.H,d.ch,pixels,kind);r.W=(r.W+1)/2;r.H=(r.H+1)/2;}
  if(r.W==r.w&&r.H==r.h){r.raw=raw;return r;}
  r.raw=png(r.W,r.H,d.ch,pixels);PngAlpha056.Decoded check=PngAlpha056.decode(r.raw);
  if(check.w!=r.W||check.h!=r.H||check.ch!=d.ch||!Arrays.equals(check.pixels,pixels))throw new IOException(BAD);
  return r;
 }
 static void pad(ByteArrayOutputStream d){while(d.size()%4!=0)d.write(0);}
 static GlbFit062.Result optimize(File cache,byte[] raw,int limit)throws Exception{
  if(raw.length<28||raw.length>CAP||limit<16||limit>1024)throw new IOException(BAD);
  ByteBuffer head=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(head.getInt()!=0x46546c67||head.getInt()!=2||head.getInt()!=raw.length)throw new IOException(BAD);
  int n=head.getInt();if(head.getInt()!=0x4e4f534a||n<0||n>80000||n%4!=0||28+n>raw.length)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);
  JSONObject doc=new JSONObject(s);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);GlbFit062.check(doc,0);
  ByteBuffer bh=ByteBuffer.wrap(raw,20+n,8).order(ByteOrder.LITTLE_ENDIAN);int binLen=bh.getInt();if(bh.getInt()!=0x004e4942||binLen<0||binLen%4!=0||binLen!=raw.length-28-n)throw new IOException(BAD);
  byte[] oldbin=Arrays.copyOfRange(raw,28+n,raw.length);
  JSONArray buffers=doc.getJSONArray("buffers"),views=doc.getJSONArray("bufferViews"),images=doc.getJSONArray("images"),access=doc.getJSONArray("accessors");
  if(buffers.length()!=1||views.length()<1||views.length()>3000||images.length()<1)throw new IOException(BAD);
  int bs=GlbScene060.idx(buffers.getJSONObject(0).get("byteLength"));if(binLen<bs||binLen-bs>3)throw new IOException(BAD);
  List<int[]> segments=new ArrayList<>();
  for(int i=0;i<views.length();i++){JSONObject v=views.getJSONObject(i);int start=v.has("byteOffset")?GlbScene060.idx(v.get("byteOffset")):0,len=GlbScene060.idx(v.get("byteLength"));
   if(GlbScene060.idx(v.get("buffer"))!=0||len<=0||(long)start+len>bs)throw new IOException(BAD);segments.add(new int[]{start,start+len});}
  List<int[]> sorted=new ArrayList<>(segments);sorted.sort(Comparator.comparingInt(a->a[0]));
  for(int i=1;i<sorted.size();i++)if(sorted.get(i-1)[1]>sorted.get(i)[0])throw new IOException(BAD);
  Set<Integer> accessviews=new HashSet<>();for(int i=0;i<access.length();i++){JSONObject a=access.getJSONObject(i);if(a.has("sparse"))throw new IOException(BAD);if(a.has("bufferView"))accessviews.add(GlbScene060.idx(a.get("bufferView")));}
  Set<Integer> iviews=new HashSet<>();Map<Integer,byte[]> mods=new HashMap<>();JSONArray rows=new JSONArray();long before=0,after=0;int skips=0;
  List<Set<String>> usage=roles(doc);Map<Integer,Set<String>> shared=new HashMap<>();Map<Integer,String> types=new HashMap<>();
  for(int i=0;i<images.length();i++){JSONObject img=images.getJSONObject(i);if(img.has("uri"))throw new IOException(BAD);int view=GlbScene060.idx(img.get("bufferView"));String mime=img.optString("mimeType");if(types.containsKey(view)&&!types.get(view).equals(mime))throw new IOException(BAD);types.put(view,mime);shared.computeIfAbsent(view,k->new HashSet<>()).addAll(usage.get(i));}
  for(int i=0;i<images.length();i++){
   JSONObject img=images.getJSONObject(i);if(img.has("uri"))throw new IOException(BAD);
   int view=GlbScene060.idx(img.get("bufferView"));if(view>=views.length()||accessviews.contains(view)||views.getJSONObject(view).has("byteStride")||views.getJSONObject(view).has("target"))throw new IOException(BAD);
   if(!iviews.add(view))continue;int[] range=segments.get(view);
   Set<String> kinds=shared.get(view);if(!"image/png".equals(img.optString("mimeType"))||kinds.isEmpty()){skips++;continue;}
   if(kinds.size()!=1)throw new IOException(BAD);String kind=kinds.iterator().next();
   Img r=reduce(Arrays.copyOfRange(oldbin,range[0],range[1]),limit,kind);
   before+=(long)r.w*r.h*4;after+=(long)r.W*r.H*4;
   rows.put(new JSONObject().put("image",i).put("role",kind).put("old_size",new JSONArray().put(r.w).put(r.h)).put("new_size",new JSONArray().put(r.W).put(r.H)));
   if(r.w!=r.W||r.h!=r.H)mods.put(view,r.raw);
  }
  if(mods.isEmpty())throw new IOException(SAME);
  Map<String,String> preserve=new HashMap<>();for(String k:new String[]{"accessors","meshes","nodes","scenes","materials","textures","images"})preserve.put(k,doc.has(k)?doc.get(k).toString():null);
  ByteArrayOutputStream data=new ByteArrayOutputStream();
  for(int i=0;i<segments.size();i++){int[] range=segments.get(i);pad(data);JSONObject v=views.getJSONObject(i);byte[] blob=mods.get(i);if(blob==null)blob=Arrays.copyOfRange(oldbin,range[0],range[1]);v.put("byteOffset",data.size()).put("byteLength",blob.length);data.write(blob);}
  pad(data);buffers.getJSONObject(0).put("byteLength",data.size());byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8),bin=data.toByteArray();int jp=(4-js.length%4)%4,total=28+js.length+jp+bin.length;
  if(total>CAP)throw new IOException(BAD);
  ByteBuffer packed=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);packed.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+jp).putInt(0x4e4f534a).put(js);for(int i=0;i<jp;i++)packed.put((byte)32);
  packed.putInt(bin.length).putInt(0x004e4942).put(bin);byte[] result=packed.array();
  JSONObject verified=new JSONObject(new String(result,20,js.length,StandardCharsets.UTF_8));int base=28+js.length+jp;
  for(Map.Entry<String,String> entry:preserve.entrySet()){String k=entry.getKey(),v=verified.has(k)?verified.get(k).toString():null;if(!Objects.equals(entry.getValue(),v))throw new IOException(BAD);}
  for(int i=0;i<segments.size();i++){int[] range=segments.get(i);byte[] expect=mods.get(i);if(expect==null)expect=Arrays.copyOfRange(oldbin,range[0],range[1]);JSONObject v=verified.getJSONArray("bufferViews").getJSONObject(i);int offset=GlbScene060.idx(v.get("byteOffset")),len=GlbScene060.idx(v.get("byteLength"));if(!Arrays.equals(expect,Arrays.copyOfRange(result,base+offset,base+offset+len)))throw new IOException(BAD);}
  File original=File.createTempFile("tex-original-",".glb",cache),copy=null;
  try{
   GlbFit062.write(original,raw);GlbScene060.Metrics old=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(original)){GlbScene060.inspect(in.getChannel(),null,null,old);}
   copy=File.createTempFile("tex-reduced-",".glb",cache);GlbFit062.write(copy,result);GlbScene060.Metrics now=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(copy)){GlbScene060.inspect(in.getChannel(),tris,null,now);}
   if(!Arrays.equals(old.dims,now.dims)||!Arrays.equals(old.lo,now.lo)||!Arrays.equals(old.hi,now.hi)||old.triangles!=now.triangles||old.positions!=now.positions||old.instances!=now.instances||old.primitives!=now.primitives)throw new IOException(BAD);
   String preview="basecolor_uv0";byte[] png;
   try(FileInputStream in=new FileInputStream(copy)){png=GlbPreview060.build(in.getChannel(),"iso",true).png;}
   catch(Exception e){preview="geometry_only";png=GlbPreview060.raster(tris,"iso",null);}
   JSONObject report=new JSONObject().put("resized",mods.size()).put("png_rgba8_before",before).put("png_rgba8_after",after).put("file_before",raw.length).put("file_after",result.length).put("skipped_other_or_unreferenced",skips).put("maps",rows).put("triangles",now.triangles).put("dimensions_m",GlbFit062.array(now.dims)).put("preview",preview).put("filter","2x2 mip-like halves, sRGB premultiplied alpha, linear ORM, renormalized normals; not GPU measurement");
   ByteArrayOutputStream zbuf=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(zbuf)){GlbFit062.zip(zip,"model.glb",result);GlbFit062.zip(zip,"preview.png",png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   GlbFit062.Result r=new GlbFit062.Result();r.png=png;r.archive=zbuf.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer="Zmniejszyłem "+mods.size()+" osadzonych map PNG. Szacunek RGBA8 sprawdzonych map: "+before+" → "+after+" B; plik GLB "+raw.length+" → "+result.length+" B. Zachowana geometria i wszystkie odwołania materiałów. Pominięte inne formaty lub nieużywane obrazy: "+skips+". Nie mierzyłem RAM/GPU ani pełnego PBR. Oryginał bez zmian.";
   return r;
  }finally{original.delete();if(copy!=null)copy.delete();}
 }
}
