package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Actual topical article reads from one previously captured public channel. */
final class FeedResearch067{
 static final String HOLD="Najpierw odczytaj publiczny kanał RSS/Atom i podaj konkretny temat wiadomości. Nie zgaduję na podstawie samych nagłówków.";
 static String request(String text){
  if(text==null||text.length()>180)return null;Matcher m=Pattern.compile("(?:sprawdz|przeczytaj|przejrzyj)\\s+(?:wiadomosci|artykuly|wpisy)\\s+o\\s+(.+?)\\s+z\\s+tego\\s+kanalu").matcher(ResearchPolicy.fold(text).replaceFirst("[ .!?]+$",""));return m.matches()?m.group(1).trim():null;
 }
 static final class Choice{final int score,number;final String url,label;Choice(int s,int n,String u,String l){score=s;number=n;url=u;label=l;}}
 static ResearchPair062.Result run(JSONObject a,String raw,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  String q=ResearchRefine061.safe(raw);Set<String> keys=q==null?Collections.emptySet():PageEvidence.localKeys(q);List<SourceLinks053.Link> links=FeedLinks058.links(a);
  if(q==null||keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS||links.isEmpty())return new ResearchPair062.Result(HOLD,a);
  List<Choice> chosen=new ArrayList<>();JSONArray original=a.getJSONArray("links");
  for(SourceLinks053.Link l:links){JSONObject row=original.optJSONObject(l.number-1);if(row==null||!(row.opt("label") instanceof String))continue;String label=row.optString("label");List<PageEvidence.Scored> rank=PageEvidence.matches(Collections.singletonList(label),keys,true);chosen.add(new Choice(rank.isEmpty()?0:rank.get(0).found.size(),l.number,l.url,label));}
  chosen.sort(Comparator.comparingInt((Choice c)->-c.score).thenComparingInt(c->c.number));if(chosen.isEmpty())return new ResearchPair062.Result(HOLD,a);chosen=new ArrayList<>(chosen.subList(0,Math.min(3,chosen.size())));
  JSONArray selected=new JSONArray();for(Choice c:chosen)selected.put(new JSONObject().put("url",c.url).put("label",c.label));
  JSONObject supplied=new JSONObject().put("provider","Artykuły z zapisanego kanału, bez ogólnej wyszukiwarki").put("links",selected);
  progress.report("Sprawdzam rzeczywiste artykuły z odczytanego kanału…");
  PublicResearch.Result r=PublicResearch.readRecovery065(q,q,supplied,progress,(u,t,b)->preview.show(u,t,b.replace("źródło [S","odczyt [R")),Collections.emptySet());ResearchStop059.check();
  JSONArray rows=new JSONArray(),urls=new JSONArray();StringBuilder out=new StringBuilder("Sprawdziłem artykuły z odczytanego kanału (do trzech wskazanych pozycji), bez ogólnej wyszukiwarki. Nagłówki służyły tylko do wyboru stron.");
  ResearchNumbers066 numbers=new ResearchNumbers066(q);
  for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
   String u=r.links.optString(j);JSONObject row=r.readSources.optJSONObject(j);int n=0;for(Choice c:chosen)if(PublicResearch.resourceKey(c.url).equals(PublicResearch.resourceKey(u))){n=c.number;break;}if(n==0||row==null||!u.equals(row.optString("url")))continue;
   List<String> full=new ArrayList<>();for(PageEvidence.Scored hit:PageEvidence.matches(ResearchAudit059.passages(row),keys,true))if(hit.found.equals(keys)&&numbers.permits(hit.text)&&full.size()<2)full.add(hit.text);
   if(full.isEmpty())continue;JSONObject saved=new JSONObject().put("kind","web").put("url",u).put("excerpts",new JSONArray(full));JSONArray indexes=new JSONArray();for(int i=0;i<full.size();i++)indexes.put(i);saved.put("citation_indexes",indexes);
   for(String k:new String[]{"read_at_epoch_ms","source_dates065","source_identity065","links"})if(row.has(k))saved.put(k,row.get(k));
   rows.put(saved);urls.put(u);out.append("\n[S"+rows.length()+"] "+u+" — pozycja "+n+" kanału");for(String v:full)out.append("\n• „"+v+"”");
  }
  if(rows.length()==0)return new ResearchPair062.Result(out.append("\nNie potwierdziłem pasującego tekstu. To nie znaczy, że w całym kanale nie ma informacji.").toString(),a);
  out.append("\nTo rzeczywisty tekst wybranych artykułów, nie potwierdzenie pełnej aktualności kanału.");
  return new ResearchPair062.Result(out.toString(),new JSONObject().put("kind","research").put("sources",urls).put("read_sources",rows).put("research_bundle",true).put("feed_origin067",a.getString("query")).put("compare_topic067",q));
 }
}
