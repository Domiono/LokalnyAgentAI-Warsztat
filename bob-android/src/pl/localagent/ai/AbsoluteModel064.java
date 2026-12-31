package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import java.util.zip.*;
import org.json.*;

final class AbsoluteModel064 {
 static final String LEAD="zbuduj model 3d wedlug wymiarow:";
 static final String HELP="Podaj 2–12 nazwanych brył (maks. 8 kolorów), wymiary szerokość×głębokość×wysokość, pozycję X/Y/wysokość podstawy i kolor. Przykład: Zbuduj model 3D według wymiarów: box blat 80x50x4 cm na 0/0/70 cm kolor #784c29; box noga 5x5x70 cm na -32/-17/0 cm kolor #333333. Pozycje X/Y oznaczają środek, trzecia liczba podstawę.";
 static final String BAD="Nie utworzyłem modelu. Sprawdź unikalne nazwy, zakres wymiarów, pozycje i brak nakładania obwiedni. Oryginały bez zmian.";
 static final String N="[0-9]{1,4}(?:[.,][0-9]{1,2})?", S="-?"+N;
 static final Pattern ROW=Pattern.compile("(box|prostopadloscian|walec|kula|stozek) ([a-z0-9_-]{1,32}) ("+N+")\\s*[x×]\\s*("+N+")\\s*[x×]\\s*("+N+") cm (?:na|w pozycji) ("+S+")\\s*/\\s*("+S+")\\s*/\\s*("+N+") cm kolor #?([0-9a-f]{6})");
 static List<String[]> request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;if(t.length()>1600)return Collections.emptyList();
  String[] rows=t.substring(LEAD.length()).trim().split(";",-1);if(rows.length<2||rows.length>12)return Collections.emptyList();
  ArrayList<String[]> out=new ArrayList<>();for(String row:rows){Matcher m=ROW.matcher(row.trim());if(!m.matches())return Collections.emptyList();String[] a=new String[m.groupCount()];for(int i=0;i<a.length;i++)a[i]=m.group(i+1);out.add(a);}return out;
 }
 static double cm(String s){return Double.parseDouble(s.replace(',','.'))/100.;}
 static double linear(String s){double v=Integer.parseInt(s,16)/255.;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);}
 static JSONObject recipe(List<String[]> rows)throws Exception{
  if(rows.size()<2||rows.size()>12)throw new IOException(BAD);
  JSONArray parts=new JSONArray();LinkedHashMap<String,JSONObject> mats=new LinkedHashMap<>();
  for(String[] r:rows){
   double[] size={cm(r[2]),cm(r[3]),cm(r[4])},pos={cm(r[5]),cm(r[6]),cm(r[7])};
   for(double v:size)if(v<.015||v>4)throw new IOException(BAD);
   if(Math.abs(pos[0])+size[0]/2>4||Math.abs(pos[1])+size[1]/2>4||pos[2]<0||pos[2]+size[2]>4)throw new IOException(BAD);
   String c=r[8],id="rgb_"+c;
   if(!mats.containsKey(id))mats.put(id,new JSONObject().put("id",id).put("color",new JSONArray().put(linear(c.substring(0,2))).put(linear(c.substring(2,4))).put(linear(c.substring(4,6)))).put("roughness",.65).put("metallic",0).put("texture","solid"));
   JSONObject p=new JSONObject().put("name",r[1]).put("shape",SketchParts060.shape(r[0])).put("size",GlbFit062.array(size)).put("position",new JSONArray().put(pos[0]).put(pos[1]).put(pos[2]+size[2]/2)).put("rotation",new JSONArray().put(0).put(0).put(0)).put("material",id).put("bevel",0);
   double[][] a=SketchParts060.bounds(p);
   for(int i=0;i<parts.length();i++){
    JSONObject q=parts.getJSONObject(i);if(q.getString("name").equalsIgnoreCase(r[1]))throw new IOException(BAD);
    double[][] b=SketchParts060.bounds(q);boolean overlap=true;
    for(int k=0;k<3;k++)overlap&=Math.min(a[k][1],b[k][1])-Math.max(a[k][0],b[k][0])>1e-8;
    if(overlap)throw new IOException(BAD);
   }parts.put(p);
  }
  JSONArray ms=new JSONArray();for(JSONObject m:mats.values())ms.put(m);
  return CreativeProtocol.validate(new JSONObject().put("name","wlasny_model_wymiarowy").put("parts",parts).put("materials",ms));
 }
 static class Result {JSONObject anchor; byte[] png,archive; String answer;}
 static Result build(File cache,List<String[]> rows)throws Exception{
  return pack(cache,recipe(rows));
 }
 static Result pack(File cache,JSONObject r)throws Exception{
  CreativeProtocol.validate(r);byte[] glb=SketchGlb060.build(r),png=SketchRenderer059.render(r,"studio");
  File f=File.createTempFile("absolute-model-",".glb",cache);
  try{
   GlbFit062.write(f,glb);GlbScene060.Metrics m=new GlbScene060.Metrics();
   try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   if(m.triangles<=0)throw new IOException(BAD);
   int parts=r.getJSONArray("parts").length(),materials=r.getJSONArray("materials").length();
   JSONObject report=new JSONObject().put("dimensions_m",GlbFit062.array(m.dims)).put("triangles",m.triangles).put("parts",parts).put("materials",materials).put("coordinates","X right, Y back, Z base height in recipe; GLB Y up; independent meshes, conservative AABB overlap checked; no physics support test");
   ByteArrayOutputStream data=new ByteArrayOutputStream();
   try(ZipOutputStream z=new ZipOutputStream(data)){GlbFit062.zip(z,"model.glb",glb);GlbFit062.zip(z,"preview.png",png);GlbFit062.zip(z,"recipe.json",r.toString().getBytes(StandardCharsets.UTF_8));GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   Result result=new Result();result.anchor=LocalBlender059.snapshot(r);result.png=png;result.archive=data.toByteArray();if(result.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
   result.answer="Utworzyłem własny model 3D: "+parts+" części, kolory: "+materials+", "+m.triangles+" trójkątów. Rzeczywisty GLB i edytowalna recepta. Podgląd uproszczony, części są osobnymi siatkami; nie sprawdzałem fizycznego podparcia. Pobierz ZIP z modelem.";
   return result;
  }finally{f.delete();}
 }
}
