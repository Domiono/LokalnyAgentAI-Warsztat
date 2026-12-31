package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Bounded navigation of public same-origin links, no external search engine. */
final class SiteExplore065{
 static final String HOLD="Najpierw odczytaj publiczną stronę i podaj jawne hasło, np. „Przeszukaj tę witrynę: instrukcja montażu”. Nie wysyłam prywatnego kontekstu.";
 static String request(String text){
  if(text==null||text.length()>160)return null;
  Matcher m=Pattern.compile("(?:przeszukaj|przejrzyj|zbadaj) (?:te|ta) (?:witryne|strone)(?: w sprawie| w poszukiwaniu| pod katem)?[: ]+(.+)").matcher(ResearchPolicy.fold(text).replaceAll("[ .!?]+$",""));
  return m.matches()?m.group(1).trim():null;
 }
 static final class Candidate{
  String url,key;int score,depth;
  Candidate(String u,String k,int s,int d){url=u;key=k;score=s;depth=d;}
 }
 static void enqueue(JSONArray links,int depth,List<Candidate> frontier,Set<String> known,String domain,Set<String> keys){
  if(links==null)return;
  for(int i=0;i<Math.min(8,links.length());i++){
   JSONObject row=links.optJSONObject(i);if(row==null||!(row.opt("label") instanceof String))continue;
   String url=row.optString("url"),key=PublicResearch.resourceKey(url);if(key==null)continue;
   try{URI u=new URI(url);if(!domain.equals(u.getHost())||!known.add(key))continue;
    String label=row.optString("label");String text=label.substring(0,Math.min(100,label.length()))+" "+u.getPath().replace('/',' ').replace('-',' ');
    List<PageEvidence.Scored> score=PageEvidence.matches(Collections.singletonList(text),keys,true);
    frontier.add(new Candidate(url,key,score.isEmpty()?0:score.get(0).found.size(),depth));
   }catch(Exception e){continue;}
  }
 }
 static ResearchPair062.Result run(JSONObject a,String q,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{return run(a,q,progress,preview,5);}
 static ResearchPair062.Result run(JSONObject a,String q,PublicResearch.Progress progress,PublicResearch.Preview preview,int limit)throws Exception{
  String domain;Set<String> keys;String first;
  try{
   if(a==null||!"web".equals(a.optString("kind"))||a.optJSONArray("links")==null)return new ResearchPair062.Result(HOLD,null);
   first=PublicResearch.resourceKey(a.getString("url"));domain=new URI(a.getString("url")).getHost();q=PublicSearchPolicy.check(q);
   if(first==null||q.length()>120||!PublicWeb.domains(q).isEmpty()||!q.matches("[a-z0-9 .()+_-]+")||Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|dane|konto\\w*|prywatn\\w*|adres\\w*|projekt\\w*|hasl\\w*)\\b").matcher(q).find())return new ResearchPair062.Result(HOLD,null);
   keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return new ResearchPair062.Result(HOLD,null);
  }catch(Exception e){return new ResearchPair062.Result(HOLD,null);}
  List<Candidate> frontier=new ArrayList<>();Set<String> known=new HashSet<>(),actual=new HashSet<>();known.add(first);actual.add(first);
  JSONArray links=new JSONArray(),rows=new JSONArray();int tries=0;long deadline=System.nanoTime()+55_000_000_000L;
  enqueue(a.optJSONArray("links"),1,frontier,known,domain,keys);
  while(!frontier.isEmpty()&&tries<limit&&rows.length()<3&&System.nanoTime()<deadline){
   ResearchStop059.check();frontier.sort(Comparator.comparingInt((Candidate c)->-c.score).thenComparingInt(c->c.depth));Candidate c=frontier.remove(0);
   if(!actual.add(c.key))continue;tries++;progress.report("Otwieram podstronę "+tries+"/"+limit+": "+domain);
   PublicWeb.Page page;String key;
   try{
    page=PublicWeb.readPage(c.url);ResearchStop059.check();key=PublicResearch.resourceKey(page.url);
    if(key==null||!domain.equals(new URI(page.url).getHost()))continue;
   }catch(ResearchStop059.Cancelled e){throw e;}catch(PublicWeb.RateLimit e){break;}catch(Exception e){continue;}
   if(!key.equals(c.key)&&actual.contains(key))continue;actual.add(key);known.add(key);
   List<String> body=new ArrayList<>();for(String p:page.body)if(p.length()>=30&&p.length()<=350&&!p.equals(page.title))body.add(p);
   List<String> hits=new ArrayList<>();for(PageEvidence.Scored hit:PageEvidence.matches(body,keys,true))if(hit.found.equals(keys)&&hits.size()<2)hits.add(hit.text);
   if(!hits.isEmpty()){
    JSONArray indexes=new JSONArray();for(int i=0;i<hits.size();i++)indexes.put(i);
    JSONObject row=new JSONObject().put("kind","web").put("url",page.url).put("read_at_epoch_ms",CaptureTime053.now()).put("excerpts",new JSONArray(hits)).put("citation_indexes",indexes);
    if(page.sourceDates065.length()>0)row.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)row.put("source_identity065",page.sourceIdentity065);
    links.put(page.url);rows.put(row);
   }
   preview.show(page.url,page.title.isEmpty()?"Odczytana podstrona":page.title,hits.isEmpty()?"Brak tekstu zawierającego wszystkie hasła.":"Potwierdzony tekst: "+hits.get(0));
   if(c.depth<2){JSONArray more=new JSONArray();for(String[] l:page.links)more.put(new JSONObject().put("url",l[0]).put("label",l[1]));enqueue(more,c.depth+1,frontier,known,domain,keys);}
  }
  ResearchStop059.check();
  StringBuilder out=new StringBuilder("Sprawdziłem podstrony wyłącznie "+domain+". Próby odczytu: "+tries+"/"+limit+"; zewnętrzna wyszukiwarka nie była użyta.");
  if(rows.length()==0)return new ResearchPair062.Result(out.append("\nNie potwierdziłem pasującego tekstu. To nie oznacza braku informacji w całej witrynie.").toString(),null);
  for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);out.append("\n[S"+(i+1)+"] "+row.getString("url"));JSONArray parts=row.getJSONArray("excerpts");for(int j=0;j<parts.length();j++)out.append("\n• „"+parts.getString(j)+"”");}
  out.append("\nTo zapisane fragmenty z jednej witryny; brak niezależnego porównania.");
  return new ResearchPair062.Result(out.toString(),new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_site",domain).put("site_explore065",true));
 }
}
