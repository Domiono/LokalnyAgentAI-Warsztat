package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
import org.json.*;

final class PresetLocal066 {
 static final String BAD="Nie udało się utworzyć lokalnego GLB. Niczego nie wysyłam do GitHuba; spróbuj ponownie z jednym prostym modelem.";
 static boolean explicitRender(String text){return ChatProtocol.has(ChatProtocol.folded(text),"\\b(?:render\\w*|wizualizacj\\w*|w blenderze)\\b");}
 static AbsoluteModel064.Result build(File cache,JSONObject recipe,String description)throws Exception{
  JSONObject r=CreativeProtocol.validate(recipe);byte[] glb=SketchGlb060.build(r),png=SketchRenderer059.render(r,"studio");
  File f=File.createTempFile("preset-model-",".glb",cache);
  try{
   GlbFit062.write(f,glb);GlbScene060.Metrics m=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   int parts=r.getJSONArray("parts").length(),materials=r.getJSONArray("materials").length();
   if(m.triangles<=0||m.triangles>20000||m.instances!=parts)throw new IOException(BAD);
   JSONObject report=new JSONObject().put("dimensions_m",GlbFit062.array(m.dims)).put("triangles",m.triangles).put("parts",parts).put("materials",materials).put("preview","local_sketch").put("notes","Parametric geometry, independent meshes, procedural colour textures; no load-bearing or photorealism claim");
   ByteArrayOutputStream data=new ByteArrayOutputStream();
   try(ZipOutputStream z=new ZipOutputStream(data)){GlbFit062.zip(z,"model.glb",glb);GlbFit062.zip(z,"preview.png",png);GlbFit062.zip(z,"recipe.json",r.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   AbsoluteModel064.Result result=new AbsoluteModel064.Result();result.anchor=LocalBlender059.snapshot(r);result.png=png;result.archive=data.toByteArray();if(result.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   result.answer=("chair".equals(r.optString("name"))?"Krzesło 3D z oparciem. ":"")+description+" Utworzyłem rzeczywisty GLB lokalnie: "+parts+" części, "+m.triangles+" trójkątów. Pobierz ZIP z modelem i edytowalną receptą. To lokalny szkic z prostymi teksturami, nie fotorealistyczny render. Nie potrzebujesz GitHuba ani folderu projektu.";
   return result;
  }finally{f.delete();}
 }
}
