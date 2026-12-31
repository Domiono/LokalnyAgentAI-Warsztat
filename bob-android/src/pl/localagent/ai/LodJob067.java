package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class LodJob067 {
 static final String BAD="Nie przygotowałem LOD. Potrzebuję jednego statycznego GLB z jedną siatką trójkątów, jednym materiałem, normalnymi i UV0; do 20 tys. trójkątów i 6 MiB, cel mniejszy od oryginału. Oryginał bez zmian.";
 static final String PREPARED="Przygotowałem przenośne zadanie uproszczenia LOD. Podgląd pokazuje geometrię oryginału, nie wynik. W Windows zatwierdź użycie zaufanego Blendera. Wynik otrzymasz tylko po pomiarze odchylenia powierzchni, UV, obrysu oraz potwierdzeniu oryginalnego materiału i osadzonych tekstur.";
 static final Pattern P=Pattern.compile("(?iu)(?:przygotuj|zrób|zrob)\\s+LOD\\s+(?:modelu\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+do\\s+(\\d{1,5})\\s+tr[oó]jk[aą]t[oó]w[?!]?");
 static final Pattern I=Pattern.compile("(?iu)(?:wczytaj|zaimportuj)\\s+zadanie\\s+LOD\\s+z\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.zip)[?!]?");
 static String[] request(String s){Matcher m=P.matcher(s.trim());if(m.matches())return new String[]{"prepare",m.group(1),m.group(2)};m=I.matcher(s.trim());return m.matches()?new String[]{"import",m.group(1)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static List<double[][]> profile(File cache,byte[] raw)throws Exception{
  List<double[][]> tris=SceneRender066.scene(cache,raw);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);JSONObject d=new JSONObject(new String(raw,20,h.getInt(12),StandardCharsets.UTF_8));
  JSONArray nodes=d.getJSONArray("nodes"),meshes=d.getJSONArray("meshes"),roots=d.getJSONArray("scenes").getJSONObject(0).getJSONArray("nodes");
  need(nodes.length()==1&&nodes.getJSONObject(0).optInt("mesh",-1)==0&&(!nodes.getJSONObject(0).has("children")||nodes.getJSONObject(0).getJSONArray("children").length()==0)&&roots.length()==1&&roots.getInt(0)==0&&meshes.length()==1&&d.getJSONArray("materials").length()==1);
  JSONArray prims=meshes.getJSONObject(0).getJSONArray("primitives");need(prims.length()==1);JSONObject p=prims.getJSONObject(0),attrs=p.getJSONObject("attributes");need(p.optInt("mode",4)==4&&p.optInt("material",-1)==0&&attrs.length()==3);
  for(String key:Arrays.asList("POSITION","NORMAL","TEXCOORD_0")){JSONObject a=d.getJSONArray("accessors").getJSONObject(GlbScene060.idx(attrs.get(key)));need(a.getInt("componentType")==5126&&a.getString("type").equals(key.equals("TEXCOORD_0")?"VEC2":"VEC3")&&!a.optBoolean("normalized")&&!a.has("sparse"));}
  return tris;
 }
 static JSONObject recipe(byte[] raw,int n,List<double[][]> tris)throws Exception{need(n>=4&&n<=10000&&n<tris.size());return new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("target",n);}
 static class Result{byte[] png,archive;}
 static Result build(File cache,byte[] raw,String[] cmd)throws Exception{
  JSONObject r=null;
  if(cmd[0].equals("import")){
   need(raw.length<=ArtifactPhoto.MAX_ZIP);Map<String,byte[]> entries=new HashMap<>();
   try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(raw))){ZipEntry e;while((e=zip.getNextEntry())!=null){String n=e.getName();need(!e.isDirectory()&&!entries.containsKey(n)&&Arrays.asList("model.glb","lod.json","preview.png").contains(n));byte[] data=ArtifactPhoto.readBounded(zip,n.equals("model.glb")?SceneRender066.CAP:n.equals("lod.json")?1024:6*1024*1024);need(data.length>=1);entries.put(n,data);zip.closeEntry();}}
   need(entries.size()==3);raw=entries.get("model.glb");String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(entries.get("lod.json"))).toString();JsonFormat052.validate(s);r=new JSONObject(s);need(r.length()==2&&r.get("target") instanceof Integer);
  }
  List<double[][]> tris=profile(cache,raw);JSONObject expected=recipe(raw,r==null?Integer.parseInt(cmd[2]):r.getInt("target"),tris);need(r==null||SketchEdit059.same(r,expected));
  Result res=new Result();res.png=GlbPreview060.raster(tris,"iso",null);ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(out)){GlbFit062.zip(zip,"model.glb",raw);GlbFit062.zip(zip,"lod.json",expected.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(zip,"preview.png",res.png);}res.archive=out.toByteArray();need(res.archive.length<=ArtifactPhoto.MAX_ZIP);return res;
 }
}
