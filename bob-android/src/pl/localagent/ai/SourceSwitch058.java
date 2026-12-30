package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
import org.json.*;
final class SourceSwitch058{
 static String request(String text){
  if(text==null||text.length()>120)return null;
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![ .!?])[ .!?]+$","");
  Matcher m=Pattern.compile("(?:(?:a|to|teraz)\\s+)?(?:(?:sprawdz|poszukaj|wyszukaj|szukaj)(?:\\s+(?:tego|to|tez|takze))?\\s+)?(?:w|na)\\s+(wikipedii|githubie|github|stack\\s*overflow|crossref|internecie|sieci)").matcher(t);
  if(!m.matches())return null;String name=m.group(1);if((name.equals("internecie")||name.equals("sieci"))&&!t.matches("a (?:w|na) (?:internecie|sieci)"))return null;return name.equals("wikipedii")?"wiki":name.startsWith("github")?"github":name.startsWith("stack")?"stack":name.equals("crossref")?"crossref":"web";
 }
 static String query(JSONObject a){
  if(a==null)return null;String kind=a.optString("kind"),q;
  if(kind.equals("search")){
   String scope=a.optString("scope","web");JSONArray links=a.optJSONArray("links");
   if(!java.util.Arrays.asList("web","wiki","github","stack","crossref").contains(scope)||links==null||links.length()==0)return null;q=a.optString("query",null);
  }else if(kind.equals("research")){
   JSONArray links=a.optJSONArray("sources");if(links==null||links.length()==0)return null;q=a.optString("research_query",null);
  }else return null;
  try{return PublicSearchPolicy.check(q);}catch(Exception e){return null;}
 }
 static JSONObject run(String scope,String q)throws Exception{
  if("crossref".equals(scope))return Crossref057.search(q);
  if("web".equals(scope))return PublicSearch.search(q);
  return PublicSearch.specialized(scope,q);
 }
}
