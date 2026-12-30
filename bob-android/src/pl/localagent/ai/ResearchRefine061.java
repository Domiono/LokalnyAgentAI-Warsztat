package pl.localagent.ai;
import java.util.regex.Pattern;
import java.util.regex.Matcher;
import org.json.JSONObject;
final class ResearchRefine061{
 static final String HOLD="Najpierw podaj publiczny temat lub dokładne pytanie. Nie zgaduję, do czego się odnosisz, ani nie rozszerzam wcześniejszego zakresu.";
 static final String[][] ASPECTS={
  {"ile(?: to| on| ona)? kosztuje","cena koszt"},
  {"czy (?:to |on |ona )?(?:jest )?(?:darmow[eya]|bezplatn[eya])","cena bezpłatny"},
  {"jakie (?:ma |sa )?wymagania(?: sprzetowe| systemowe)?","wymagania sprzętowe systemowe"},
  {"jaka (?:jest |ma )?licencja","licencja"},
  {"(?:jak |gdzie )?(?:go |ja |to )?zainstalowac","instalacja"},
  {"kiedy (?:to )?powstal[ao]?","data powstania"}
 };
 static String request(String text){
  if(text==null||text.length()>150)return null;
  String t=ResearchPolicy.fold(text).replaceFirst("[ .!?]+$","");
  if(!t.startsWith("a "))return null;String tail=t.substring(2);
  for(String[] x:ASPECTS)if(tail.matches(x[0]))return x[1];
  Matcher m=Pattern.compile("co z\\s+(.{2,65})").matcher(tail);return m.matches()?m.group(1):null;
 }
 static String safe(String q){
  if(q==null||!PublicWeb.domains(q).isEmpty()||Pattern.compile("(?i)\\b(?:site|repo|inurl|filetype)\\s*:|[\\\\/:<>\\x00-\\x1f]").matcher(q).find())return null;
  String checked=ResearchPolicy.explicitReadQuery("Przeszukaj internet "+q);return checked==null||checked.isEmpty()?null:checked;
 }
 static final class Plan{final String root,query,site;Plan(String r,String q,String s){root=r;query=q;site=s;}}
 static JSONObject carry(JSONObject old,JSONObject fresh)throws org.json.JSONException{
  if(old==null||fresh==null||old==fresh||!"research".equals(fresh.optString("kind")))return fresh;
  String prior="research".equals(old.optString("kind"))?old.optString("research_query"):old.optString("query");
  if(!prior.equals(fresh.optString("research_query")))return fresh;
  String root=safe(old.optString("research_topic061",null));if(root!=null)fresh.put("research_topic061",root);
  String scope=old.optString("research_provider061",old.optString("scope","web"));
  if(java.util.Arrays.asList("wiki","github","stack","crossref").contains(scope))fresh.put("research_provider061",scope);
  return fresh;
 }
 static Plan plan(JSONObject a,String aspect){
  if(a==null)return null;
  if("search".equals(a.optString("kind"))&&!"web".equals(a.optString("scope","web")))return null;
  if("research".equals(a.optString("kind"))&&(a.has("research_direct")||!"web".equals(a.optString("research_provider061","web"))))return null;
  String previous=SourceSwitch058.query(a);if(previous==null)return null;
  String r=safe(a.optString("research_topic061",previous)),f=safe(aspect);
  if(r==null||f==null)return null;String q=safe(r+" "+f);if(q==null||q.length()>180)return null;
  try{return new Plan(r,q,a.has("research_site")?SiteResearch055.host(a.getString("research_site")):null);}
  catch(Exception unavailable){return null;}
 }
}
