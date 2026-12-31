package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.json.*;

final class GlbFit062 {
 static final int CAP=6*1024*1024;
 static final String BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej sceny, bez animacji, skinningu, morphów i rozszerzeń; wysokość 1–10000 cm, skala 0,001–1000 i do 20 tys. trójkątów.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:dopasuj|przeskaluj)\\s+model\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+do\\s+(?:wysokości|wysokosci)\\s+([0-9]{1,5})\\s*cm(\\s+i\\s+ustaw\\s+na\\s+ziemi)?[?!]?").matcher(t.trim());
  return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)==null?"no":"yes"}:null;
 }
 static void check(Object o,int d)throws Exception{
  if(d>64)throw new IOException(BAD);
  if(o instanceof JSONObject){JSONObject j=(JSONObject)o;Iterator<String> it=j.keys();while(it.hasNext()){String k=it.next();if(Arrays.asList("uri","skin","skins","animations","weights","targets","camera","cameras","extensions","extensionsUsed","extensionsRequired").contains(k))throw new IOException(BAD);check(j.get(k),d+1);}}
  else if(o instanceof JSONArray){JSONArray a=(JSONArray)o;for(int i=0;i<a.length();i++)check(a.get(i),d+1);}
 }
 static final class Result {byte[] png,archive;String answer;}
 static void write(File f,byte[] b)throws IOException{try(FileOutputStream s=new FileOutputStream(f)){s.write(b);}}
 static void zip(ZipOutputStream z,String name,byte[] b)throws IOException{z.putNextEntry(new ZipEntry(name));z.write(b);z.closeEntry();}
 static boolean same(double a,double b){return Math.abs(a-b)<=Math.max(1e-8,Math.abs(b)*1e-8);}
 static JSONArray array(double[] a)throws JSONException{JSONArray j=new JSONArray();for(double x:a)j.put(x);return j;}
 static Result fit(File cache,FileChannel ch,int cm,boolean ground)throws Exception{
  long size=ch.size();if(size<28||size>CAP||cm<1||cm>10000)throw new IOException(BAD);
  byte[] raw=new byte[(int)size];GlbScene060.read(ch,0,(int)size).get(raw);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  if(h.getInt()!=0x46546c67||h.getInt()!=2||h.getInt()!=raw.length)throw new IOException(BAD);
  int n=h.getInt();if(h.getInt()!=0x4e4f534a||n<0||n>2000000||n%4!=0||28+n>size)throw new IOException(BAD);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JSONObject doc=new JSONObject(s);if(!"2.0".equals(doc.getJSONObject("asset").getString("version"))||doc.getJSONArray("scenes").length()!=1||(doc.has("scene")&&GlbScene060.idx(doc.get("scene"))!=0))throw new IOException(BAD);check(doc,0);
  File a=File.createTempFile("fit-src-",".glb",cache),b=null;
  try {
   write(a,raw);GlbScene060.Metrics old=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),null,null,old);}
   double target=cm/100.,height=old.dims[1],factor=target/height;
   if(height<=1e-10||!Double.isFinite(factor)||factor<.001||factor>1000)throw new IOException(BAD);
   JSONArray nodes=doc.getJSONArray("nodes");JSONObject scene=doc.getJSONArray("scenes").getJSONObject(0);
   JSONObject wrapper=new JSONObject().put("name","Bob uniform fit").put("scale",array(new double[]{factor,factor,factor})).put("children",scene.getJSONArray("nodes"));
   if(ground)wrapper.put("translation",array(new double[]{0,-old.lo[1]*factor,0}));
   scene.put("nodes",new JSONArray().put(nodes.length()));nodes.put(wrapper);
   byte[] json=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-json.length%4)%4,bin=raw.length-20-n,total=20+json.length+pad+bin;
   if(total>CAP)throw new IOException(BAD);
   ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(json.length+pad).putInt(0x4e4f534a).put(json);for(int i=0;i<pad;i++)out.put((byte)32);out.put(raw,20+n,bin);
   byte[] data=out.array();b=File.createTempFile("fit-result-",".glb",cache);write(b,data);
   GlbScene060.Metrics now=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();
   try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),tris,null,now);}
   for(int i=0;i<3;i++)if(!same(now.dims[i],old.dims[i]*factor))throw new IOException(BAD);
   if(!same(now.dims[1],target)||(ground&&Math.abs(now.lo[1])>1e-8)||now.triangles!=old.triangles)throw new IOException(BAD);
   Result r=new Result();r.png=GlbPreview060.raster(tris,"iso",null);
   JSONObject report=new JSONObject().put("original_dims_m",array(old.dims)).put("new_dims_m",array(now.dims)).put("original_min_y_m",old.lo[1]).put("new_min_y_m",now.lo[1]).put("scale",factor).put("triangles",now.triangles).put("bin_unchanged",true);
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){zip(z,"model.glb",data);zip(z,"preview.png",r.png);zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();if(r.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   r.answer=String.format(Locale.ROOT,"Przygotowałem kopię GLB: wysokość %.3f → %.3f m, skala jednolita %.4f, minimum Y %.3f m. ",height,now.dims[1],factor,now.lo[1])+(ground?"Model ustawiony na Y=0. ":"")+"Zachowane proporcje, geometria i osadzone dane materiałów (BIN bez zmian); dodana transformacja nadrzędna. Podgląd bez tekstur; nie testowałem silnika gry. Oryginał bez zmian. Pobierz ZIP z model.glb i pomiarem.";
   return r;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
