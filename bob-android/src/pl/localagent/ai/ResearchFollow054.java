package pl.localagent.ai;
import java.util.regex.Pattern;
import org.json.*;
/** Follow up on an actual saved public search list; no new search. */
final class ResearchFollow054 {
 static boolean requested(String text){
  return text!=null&&text.length()<=160&&Pattern.matches("(?:(?:prosze|teraz|a teraz|to)[ ,:]+)*(?:przeczytaj|otworz|sprawdz|przejrzyj)\\s+(?:(?:te|wszystkie|znalezione|zapisane|powyzsze)\\s+)*(?:wyniki(?: wyszukiwania)?|strony z wynikow|zrodla z (?:tych )?wynikow)(?:\\s+i\\s+(?:podsumuj|porownaj je|podaj zrodla))?[.!?]*",ResearchPolicy.fold(text));
 }
 static JSONObject saved(JSONObject anchor){
  try{
   if(anchor==null||!"search".equals(anchor.optString("kind")))return null;
   String query=PublicSearchPolicy.check(anchor.getString("query"));JSONArray rows=anchor.getJSONArray("links"),bounded=new JSONArray();
   if(rows.length()==0)return null;
   for(int i=0;i<Math.min(5,rows.length());i++)bounded.put(rows.get(i));
   return new JSONObject().put("query",query).put("provider","Zapisana lista publicznych wyników (bez ponownego wyszukiwania)").put("links",bounded);
  }catch(Exception e){return null;}
 }
}
