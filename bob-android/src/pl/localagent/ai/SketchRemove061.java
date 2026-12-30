package pl.localagent.ai;
import java.io.File;
import java.util.regex.*;
import org.json.*;
final class SketchRemove061{
 static final String HELP="Podaj nazwę części, np. „Usuń część uchwyt ze szkicu 3D”.";
 static final String BAD="Nie usunąłem części szkicu: nie istnieje, jest ostatnia lub może podpierać inną bryłę.";
 static final double EPS=1e-8;
 static final Pattern PAT=Pattern.compile("(?:usun|wyjmij) czesc ([a-z0-9_-]{1,36}) (?:ze |z )?(?:ostatniego )?szkicu 3d");
 static String[] request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1)};
  if((t.startsWith("usun czesc ")||t.startsWith("wyjmij czesc "))&&t.contains("szkicu 3d"))return new String[]{""};return null;
 }
 static JSONObject removed(JSONObject source,String name)throws Exception{
  JSONObject result=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=result.getJSONArray("parts");
  int i=-1;for(int j=0;j<parts.length();j++)if(parts.getJSONObject(j).getString("name").equalsIgnoreCase(name)){if(i!=-1)throw new IllegalArgumentException(BAD);i=j;}
  if(i<0||parts.length()<=1)throw new IllegalArgumentException(BAD);
  double[][] b=SketchParts060.bounds(parts.getJSONObject(i));
  for(int j=0;j<parts.length();j++)if(j!=i){double[][] q=SketchParts060.bounds(parts.getJSONObject(j));
   if(SketchResize060.overlap(b[0],q[0])>EPS&&SketchResize060.overlap(b[1],q[1])>EPS&&q[2][0]<=b[2][1]+EPS&&q[2][1]>b[2][1]+EPS)throw new IllegalArgumentException(BAD);
  }
  parts.remove(i);return CreativeProtocol.validate(result);
 }
 static String difference(JSONObject before,JSONObject after)throws Exception{
  JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");
  if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||a.length()!=b.length()+1)return null;
  for(int i=0;i<a.length();i++){String name=a.getJSONObject(i).getString("name");try{if(SketchEdit059.same(removed(before,name),after))return "Usunięto część "+name+".";}catch(IllegalArgumentException ex){}}
  return null;
 }
 static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
  if(c[0].isEmpty())return new SketchPreview059.Result(HELP,null,null);
  JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
  try{
   LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe")),after=removed(before,c[0]);
   String change=difference(before,after);if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
   SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem pozostałe części i poprzednią wersję. Nie usunąłem żadnego pliku.");if(r.anchor!=null)r.anchor.put("previous_sketch",previous);return r;
  }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
 }
}
