package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Suggestion text only, not a command executor. */
final class ChatStarters053 {
 static final String RESEARCH="Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury.";
 static final class Starter {final String label,message;Starter(String label,String message){this.label=label;this.message=message;}}
 static int sourceIndex(JSONObject a){
  if(a==null||!"research".equals(a.optString("kind")))return 0;
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");if(links==null||rows==null)return 0;
  for(int i:new int[]{2,1,3}){
   if(i>Math.min(links.length(),rows.length()))continue;
   JSONObject row=rows.optJSONObject(i-1);Object raw=links.opt(i-1);
   if(!(raw instanceof String)||row==null||!"web".equals(row.optString("kind"))||!raw.equals(row.optString("url")))continue;
   JSONArray excerpts=row.optJSONArray("excerpts");boolean nonempty=false;
   if(excerpts!=null)for(int j=0;j<Math.min(128,excerpts.length());j++)if(excerpts.opt(j) instanceof String&&!excerpts.optString(j).trim().isEmpty()){nonempty=true;break;}
   if(!nonempty)continue;
   try{PublicWeb.validate(new URI((String)raw));return i;}catch(Exception ignored){}
  }
  return 0;
 }
 static List<Starter> starters(boolean projectReady,JSONObject anchor){
  List<Starter> out=new ArrayList<>();out.add(new Starter("Sprawdź pamięć telefonu","Sprawdź, co uruchomi się na tym telefonie"));
  if(projectReady)out.add(new Starter("Sprawdzenie projektu (tylko odczyt)","Sprawdź składnię projektu"));
  int i=sourceIndex(anchor);
  if(i>0)out.add(new Starter("Przeczytany fragment S"+i,"Pokaż odczyt źródła S"+i));
  else out.add(new Starter("Przykładowe pytanie z internetu",RESEARCH));
  return out;
 }
}
