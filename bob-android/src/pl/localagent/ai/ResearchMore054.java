package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
/** Explicit continuation of the last public research query, excluding known URLs. */
final class ResearchMore054{
 static final int MAX_ROUNDS=3;
 static boolean requested(String text){return Pattern.matches("(?:(?:prosze|to|teraz) )?(?:(?:poszukaj|szukaj|wyszukaj|znajdz|sprawdz) (?:innych|nowych|kolejnych|wiecej) zrodel|szukaj dalej|poszukaj dalej)[.!?]*",ResearchPolicy.fold(text));}
 static final class Prior{final String query;final int round;final Set<String> seen;Prior(String q,int r,Set<String>s){query=q;round=r;seen=s;}}
 static Prior saved(JSONObject a){
  if(a==null||!"research".equals(a.optString("kind")))return null;
  try{
   String q=PublicSearchPolicy.check(a.getString("research_query"));int rounds=a.optInt("research_round",1);
   if(rounds<1||rounds>MAX_ROUNDS)return null;
   Set<String> seen=new LinkedHashSet<>();
   for(String k:new String[]{"research_seen","sources"}){JSONArray rows=a.optJSONArray(k);if(rows==null)continue;for(int i=0;i<Math.min(12,rows.length())&&seen.size()<12;i++){String u=rows.optString(i);try{PublicWeb.validate(new URI(u));seen.add(u);}catch(Exception ignored){}}}
   return new Prior(q,rounds,seen);
  }catch(Exception e){return null;}
 }
 static JSONObject anchor(String q,PublicResearch.Result r,Set<String> prior,int rounds)throws JSONException{return anchor(q,r,prior,rounds,null);}
 static JSONObject anchor(String q,PublicResearch.Result r,Set<String> prior,int rounds,JSONArray allRows)throws JSONException{
  LinkedHashSet<String> seen=new LinkedHashSet<>(prior);for(int i=0;i<r.links.length()&&seen.size()<12;i++)seen.add(r.links.optString(i));
  return new JSONObject().put("kind","research").put("sources",r.links).put("read_sources",r.readSources).put("research_query",q).put("research_round",rounds).put("research_seen",new JSONArray(seen)).put("research_all",ResearchBundle054.rows(allRows,r.readSources,q));
 }
}
