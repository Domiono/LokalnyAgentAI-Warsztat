package pl.localagent.ai;
import java.util.*;
import org.json.*;
import org.jsoup.nodes.Element;
/** Direct visible same-parent heading + following complete paragraph; never a heading-only claim. */
final class SectionEvidence066{
 static List<String[]> collect(Element root,Runnable checkpoint){
  List<String[]> rows=new ArrayList<>();int visited=0;
  for(Element h:root.select("h1,h2,h3,h4,h5,h6")){
   if((visited++&127)==0)checkpoint.run();if(rows.size()>=64)break;
   if(h.parent()==null||!Arrays.asList("body","main","section","article","div").contains(h.parent().normalName()))continue;
   String heading=h.text().trim().replaceAll("[\\s\\p{Z}]+"," ");if(heading.length()<3||heading.length()>120)continue;
   for(Element p=h.nextElementSibling();p!=null&&p.normalName().equals("p")&&rows.size()<64;p=p.nextElementSibling()){
    String body=p.text().trim().replaceAll("[\\s\\p{Z}]+"," ");if(body.length()>=30&&body.length()<=340&&body.split("\\s+",4).length>=4)rows.add(new String[]{heading,body});
   }
  }return rows;
 }
 static String[] choose(List<String[]> contexts,String query,List<String> body){
  Set<String> keys=ResearchPolicy.terms(query);if(keys.size()<2)return null;Set<String> actual=new HashSet<>(body);
  for(String[] r:contexts){if(r.length!=2||r[0].length()<3||r[0].length()>120||!actual.contains(r[1]))continue;Set<String> hk=new HashSet<>(),bk=new HashSet<>();ResearchPolicy.coverage(keys,PageEvidence.localWords(r[0],false),hk,true);ResearchPolicy.coverage(keys,PageEvidence.localWords(r[1],false),bk,true);Set<String> union=new HashSet<>(hk);union.addAll(bk);if(!union.equals(keys))continue;Set<String> hOnly=new HashSet<>(hk),bOnly=new HashSet<>(bk);hOnly.removeAll(bk);bOnly.removeAll(hk);if(!hOnly.isEmpty()&&!bOnly.isEmpty())return r;}return null;
 }
 static String label(JSONObject row){JSONObject c=row.optJSONObject("section_context066");if(c==null||!(c.opt("heading") instanceof String)||!(c.opt("body_index") instanceof Integer))return "";String h=c.optString("heading");int idx=c.optInt("body_index",-1);JSONArray parts=row.optJSONArray("excerpts"),ids=row.optJSONArray("citation_indexes");if(h.length()<3||h.length()>120||!h.equals(h.trim().replaceAll("[\\s\\p{Z}]+"," "))||parts==null||ids==null||idx<0||idx>=parts.length())return "";boolean cited=false;for(int i=0;i<ids.length();i++)cited|=ids.optInt(i,-1)==idx;return cited?"Nagłówek sekcji (kontekst cytatu, nie potwierdzenie): „"+h+"”":"";}
}
