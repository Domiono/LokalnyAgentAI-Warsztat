package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User-requested single public site research; no broader fallback. */
final class SiteResearch055 {
 static final String DOMAIN="[A-Za-z0-9](?:[A-Za-z0-9.-]{1,250}[A-Za-z0-9])?";
 static final String HEAD="(?:sprawdź|sprawdz|znajdź|znajdz|wyszukaj|poszukaj|szukaj)(?:\\s+mi)?";
 static final String SCOPE="(?:na\\s+stronie|w\\s+witrynie)";
 static String host(String value)throws Exception{
  String h=value.toLowerCase(Locale.ROOT).replaceFirst("^www\\.","");PublicWeb.validate(new URI("https://"+h));if(h.length()>100)throw new IllegalArgumentException("Domena");return h;
 }
 static String[] request(String input){
  Matcher m=Pattern.compile("(?iu)"+HEAD+"\\s+"+SCOPE+"\\s+("+DOMAIN+")(?:\\s*[,;:]\\s*|\\s+)(.+)").matcher(input.trim());String domain,q;
  if(m.matches()){domain=m.group(1);q=m.group(2);}
  else{m=Pattern.compile("(?iu)"+HEAD+"\\s+(.+?)\\s+"+SCOPE+"\\s+("+DOMAIN+")[.!?]?").matcher(input.trim());if(!m.matches())return null;q=m.group(1);domain=m.group(2);}
  try{return new String[]{host(domain),query(q.replaceFirst("(?<![ .!?])[ .!?]+$",""))};}catch(Exception e){return new String[]{"",""};}
 }
 static String query(String q)throws Exception{
  q=PublicSearchPolicy.check(q);
  if(q.length()>180||Pattern.compile("(?i)\\bsite\\s*:|[\\\\/]").matcher(q).find()||!PublicWeb.domains(q).isEmpty())throw new IllegalArgumentException("Jedna domena i hasło.");
  return q;
 }
 static boolean matches(String url,String domain){
  try{URI u=new URI(url);PublicWeb.validate(u);return host(u.getHost()).equals(host(domain));}catch(Exception e){return false;}
 }
 static JSONObject search(String site,String q)throws Exception{
  String domain=host(site);q=query(q);JSONArray links=new JSONArray();
  for(String[] row:PublicHtmlSearch.query("site:"+domain+" "+q))if(matches(row[0],domain)){links.put(new JSONObject().put("url",row[0]).put("label",row[1]).put("snippet",row[2]));if(links.length()>=5)break;}
  if(links.length()==0)throw new IllegalArgumentException("Brak wyników w domenie.");
  return new JSONObject().put("query",q).put("links",links).put("provider","Wyłącznie "+domain+" (publiczne wyszukiwanie HTML)").put("site_host",domain);
 }
 static JSONObject anchor(String site,String q,PublicResearch.Result r,Set<String> prior,int rounds,JSONArray allRows)throws Exception{
  return ResearchMore054.anchor(q,r,prior,rounds,allRows).put("research_site",host(site));
 }
}
