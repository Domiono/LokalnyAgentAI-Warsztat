package pl.localagent.ai;
import org.json.*;
/** Portable local source manifest, never downloads webpages again. */
final class ResearchExport054 {
 static boolean requested(String text){return ResearchPolicy.fold(text).matches("(?:zapisz|eksportuj|pobierz) (?:raport z researchu|raport z wyszukiwania|liste zrodel|zrodla do pliku)[.!?]*");}
 static JSONObject marked(JSONObject a,String text)throws JSONException{return a==null?null:new JSONObject(a.toString()).put("research_export",true).put(ResearchReport068.KEY,ResearchPolicy.fold(text).contains("raport z")?"evidence":"list");}
 static String report(JSONObject a)throws JSONException{
  if(a!=null&&"evidence".equals(a.optString(ResearchReport068.KEY))&&!a.has("verification_claim066"))return ResearchReport068.report(a);
  if(a!=null&&a.has("verification_claim066"))return ResearchConflicts066.savedReport(a);
  if(a==null||!"research".equals(a.optString("kind"))||!(a.opt("research_query") instanceof String))return null;
  JSONArray rows=ResearchBundle054.rows(a.optJSONArray("research_all"),null,a.getString("research_query"));if(rows.length()==0)return null;
  StringBuilder b=new StringBuilder("Bob AI — źródła zapisanego researchu\nLiczba potwierdzonych odczytów: "+rows.length()+"\nZapis lokalny, bez ponownego pobierania i bez oceny aktualności.\n");
  for(int n=0;n<rows.length();n++){JSONObject r=rows.getJSONObject(n);b.append("\n[S").append(n+1).append("] ").append(r.getString("url")).append("\n").append(CaptureTime053.label(r)).append("\n");}
  return b.toString();
 }
}
