package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import org.json.*;
final class GlbGodotCollision065 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie przygotowałem kolizji. Wymagam samodzielnego statycznego GLB 2.0 do 6 MiB, do 5000 prawidłowych trójkątów, bez animacji i rozszerzeń. Oryginał bez zmian.";
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:utwórz|utworz|zbuduj|wygeneruj|zrób|zrob)\\s+statyczn[ąa]\\s+kolizj[ęe]\\s+Godot\\s+(?:z|dla)\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String hash(byte[] raw)throws Exception{StringBuilder s=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(raw))s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
 static GlbFit062.Result build(File cache,byte[] raw)throws Exception{
  need(raw.length>=28&&raw.length<=CAP);ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();JsonFormat052.validate(s);JSONObject doc=new JSONObject(s);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||GlbScene060.idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  File input=File.createTempFile("collision-source-",".glb",cache);
  try{
   GlbFit062.write(input,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();List<double[][]> tris=new ArrayList<>();try(FileInputStream in=new FileInputStream(input)){GlbScene060.inspect(in.getChannel(),tris,null,m);}
   need(tris.size()>=1&&tris.size()<=5000);for(int i=0;i<3;i++)need(Math.abs(m.lo[i])<=1000&&Math.abs(m.hi[i])<=1000);
   StringBuilder b=new StringBuilder("[gd_scene load_steps=2 format=3]\n\n[sub_resource type=\"ConcavePolygonShape3D\" id=\"ConcavePolygonShape3D_bob\"]\nbackface_collision = true\ndata = PackedVector3Array(");
   boolean first=true;
   for(double[][] tri:tris){double[][] f=new double[3][3];for(int i=0;i<3;i++)for(int k=0;k<3;k++)f[i][k]=(float)tri[i][k];double[] v=GlbLathe063.cross(GlbLathe063.sub(f[1],f[0]),GlbLathe063.sub(f[2],f[0]));need(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]>1e-20);
    for(int q:new int[]{0,2,1})for(double a:f[q]){if(!first)b.append(", ");first=false;b.append(Float.toString((float)a));}}
   b.append(")\n\n[node name=\"BobStaticCollision\" type=\"StaticBody3D\"]\n\n[node name=\"CollisionShape3D\" type=\"CollisionShape3D\" parent=\".\"]\nshape = SubResource(\"ConcavePolygonShape3D_bob\")\n");
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(tris,"iso",null);
   JSONObject report=new JSONObject().put("source_sha256",hash(raw)).put("triangles",tris.size()).put("coordinates","glTF default scene world-space transformed, float32, Y up, reverse winding").put("dimensions_m",GlbFit062.array(m.dims)).put("min_m",GlbFit062.array(m.lo)).put("max_m",GlbFit062.array(m.hi)).put("backface_collision",true).put("static_only",true).put("notes","Godot 4 ConcavePolygonShape3D in StaticBody3D. No visual mesh, no dynamic body, physics performance unmeasured.");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"collision.tscn",b.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   r.archive=bytes.toByteArray();r.answer="Utworzyłem statyczną siatkę kolizji do Godot 4: "+tris.size()+" trójkątów rzeczywistej geometrii po transformacjach. ZIP zawiera samodzielną scenę collision.tscn (StaticBody3D, ConcavePolygonShape3D), podgląd i raport. Otwory zostają otwarte. Nie używaj jako ruchomej bryły, wydajność fizyki niezmierzona. Oryginał bez zmian.";return r;
  }finally{input.delete();}
 }
}
