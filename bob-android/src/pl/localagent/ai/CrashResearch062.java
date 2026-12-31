package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class CrashResearch062{
 static final String[] QUERIES={"out of memory application troubleshooting","native crash debugging SIGSEGV SIGABRT","graphics device lost VK_ERROR_DEVICE_LOST","application parser compilation error troubleshooting","application resource not found troubleshooting","Android application not responding ANR"};
 static final String HOLD="Najpierw porównaj dwa logi w bieżącym projekcie. Nie wysyłam prywatnych danych ani nie zgaduję rodzaju awarii.";
 static boolean request(String t){return Arrays.asList("poszukaj w internecie rozwiazania bledow z ostatnich logow","znajdz rozwiazanie w internecie dla awarii z logow","sprawdz w internecie bledy z ostatnich logow").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static List<Integer> plan(JSONObject a,String project){
  if(a==null||!"project_read".equals(a.optString("kind"))||!"crashcompare062".equals(a.optString("scope"))||!project.equals(a.optString("project")))return null;
  JSONArray arr=a.optJSONArray("crash_categories062");if(arr==null||arr.length()==0||arr.length()>6)return null;List<Integer> ids=new ArrayList<>();int last=-1;
  for(int j=0;j<arr.length();j++){Object o=arr.opt(j);if(!(o instanceof Integer))return null;int id=(Integer)o;if(id<=last||id>=6)return null;ids.add(id);last=id;}return ids;
 }
 static String quote(JSONObject row,int id){
  Pattern marker=Pattern.compile(CrashCompare062.RULES[id][1],Pattern.CASE_INSENSITIVE);
  for(String body:ResearchAudit059.passages(row)){Matcher m=marker.matcher(body);if(!m.find())continue;Matcher tok=Pattern.compile("\\S+").matcher(body);List<String> ts=new ArrayList<>();int index=-1;while(tok.find()){if(tok.start()<=m.start()&&m.start()<tok.end())index=ts.size();ts.add(tok.group());}if(index<0)continue;int start=Math.max(0,index-5);String v=String.join(" ",ts.subList(start,Math.min(ts.size(),start+22)));if(v.length()>=20&&v.length()<=350&&marker.matcher(v).find())return v;}return null;
 }
 static ResearchPair062.Result run(List<Integer> ids,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(ids==null||ids.isEmpty())return new ResearchPair062.Result(HOLD,null);
  StringBuilder out=new StringBuilder("Szukam publicznych informacji o maksymalnie dwóch rodzajach markerów z drugiego logu. Wysyłam tylko ogólne hasła techniczne, bez logów, nazw plików ani projektu.");
  JSONArray links=new JSONArray(),rows=new JSONArray();Set<String> seen=new HashSet<>();
  for(int id:ids.subList(0,Math.min(2,ids.size()))){ResearchStop059.check();progress.report("Sprawdzam: "+CrashCompare062.RULES[id][0]);String q=QUERIES[id];PublicResearch.Result r=PublicResearch.runQuestion(q,q,progress,(url,title,body)->preview.show(url,title,body.replace("źródło [S","odczyt [R")));
   out.append("\n\n").append(CrashCompare062.RULES[id][0]).append(":");boolean found=false;
   for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){String url=r.links.optString(j);JSONObject row=r.readSources.optJSONObject(j);if(row==null||!url.equals(row.optString("url")))continue;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}String v=quote(row,id);if(v==null||!seen.add(url))continue;
    links.put(url);JSONObject saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",new JSONArray().put(v)).put("citation_indexes",new JSONArray().put(0));if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));rows.put(saved);out.append("\n[S").append(links.length()).append("] ").append(url).append("\n• „").append(v).append("”");found=true;break;}
   if(!found)out.append("\nNie znalazłem odczytanego fragmentu zawierającego marker.");}
  if(ids.size()>2)out.append("\nPozostałe rodzaje markerów: ").append(ids.size()-2).append("; tej rundy ich nie sprawdzałem.");
  out.append("\nTo publiczne wskazówki do dalszej diagnozy, nie potwierdzona przyczyna ani gotowa naprawa.");
  JSONObject evidence=links.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true);return new ResearchPair062.Result(out.toString(),evidence);
 }
}
