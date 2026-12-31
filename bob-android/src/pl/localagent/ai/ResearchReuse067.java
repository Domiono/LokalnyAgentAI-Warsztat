package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Use exact previously read body for a new natural facet before extra network work. */
final class ResearchReuse067{
 static String answer(JSONObject a,ResearchRefine061.Plan plan){
  if(a==null||plan==null||plan.site!=null||!"research".equals(a.optString("kind"))||a.has("research_direct")||!"web".equals(a.optString("research_provider061","web")))return null;
  Set<String> keys=PageEvidence.localKeys(plan.query),root=PageEvidence.localKeys(plan.root),facet=new HashSet<>(keys);facet.removeAll(root);
  if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS||facet.isEmpty())return null;
  JSONArray urls=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");
  if(urls==null||rows==null||urls.length()!=rows.length()||urls.length()<1||urls.length()>(a.optBoolean("research_bundle")?9:3))return null;
  List<String> found=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<urls.length();i++){
   JSONObject row=rows.optJSONObject(i);String url=urls.optString(i),key=PublicResearch.resourceKey(url);
   if(row==null||key==null||!"web".equals(row.optString("kind"))||!url.equals(row.optString("url")))return null;
   if(!seen.add(key))continue;
   List<PageEvidence.Scored> matches=PageEvidence.matches(ResearchAudit059.passages(row),keys,true);
   for(PageEvidence.Scored hit:matches)if(hit.found.equals(keys)){found.add("[S"+(i+1)+"] "+url+"\n• „"+hit.text+"”");break;}
  }
  if(found.isEmpty())return null;
  return "W poprzednio odczytanych źródłach jest już fragment zawierający cały temat i nowe zagadnienie. Nie wysyłałem nowego zapytania ani nie pobierałem stron ponownie.\n"+String.join("\n",found.subList(0,Math.min(3,found.size())))+"\nTo zapisany odczyt, nie nowe potwierdzenie aktualności ani pełna ocena prawdziwości.";
 }
}
