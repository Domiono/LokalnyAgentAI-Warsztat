package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Continue only within the explicitly selected public provider. */
final class ResearchMoreScope069 {
 static final String HOLD="Nie potwierdziłem zakresu ostatniego researchu. Nie rozszerzam wyszukiwania.",HELD="Nie uzyskałem nowych potwierdzonych odczytów w tym zakresie. Zachowuję poprzednie źródła.",LIMIT="Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe, dokładniejsze pytanie.";
 static String label(String s){switch(s){case "wiki":return "polska Wikipedia";case "github":return "publiczne repozytoria GitHub";case "stack":return "Stack Overflow";case "crossref":return "Crossref";default:return null;}}
 static boolean requested(JSONObject a){return a!=null&&!a.optString("research_provider061","web").equals("web")&&!a.has("research_site")&&!a.has("research_direct");}
 static boolean allowed(String scope,String url){
  try{URI u=new URI(url);PublicWeb.validate(u);String h=u.getHost().toLowerCase(Locale.ROOT),p=u.getPath();
   return scope.equals("wiki")&&h.equals("pl.wikipedia.org")&&p.startsWith("/wiki/")||scope.equals("github")&&h.equals("github.com")&&p.replaceAll("^/|/$","").split("/").length==2||scope.equals("stack")&&h.equals("stackoverflow.com")&&p.startsWith("/questions/")||scope.equals("crossref")&&h.equals("doi.org")&&p.startsWith("/10.");
  }catch(Exception e){return false;}
 }
 static ResearchPair062.Result run(JSONObject a,ResearchMore054.Prior prior,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  String scope=a.optString("research_provider061"),label=label(scope);List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);
  if(label==null||rows.isEmpty())return new ResearchPair062.Result(HOLD,a);
  for(ResearchAudit059.Source r:rows)if(!allowed(scope,r.row.optString("url")))return new ResearchPair062.Result(HOLD,a);
  if(prior.round>=ResearchMore054.MAX_ROUNDS)return new ResearchPair062.Result(LIMIT,a);
  Set<String> seen=new LinkedHashSet<>(prior.seen);String head="Kontynuuję w wybranym źródle: "+label+". Nie rozszerzam zakresu na inne wyszukiwarki.";
  ResearchStop059.check();progress.report(head);
  PublicResearch.Result result;
  try{
   JSONObject found=SourceSwitch058.run(scope,prior.query);ResearchStop059.check();
   if(!prior.query.equals(found.optString("query")))throw new IllegalArgumentException("Inne pytanie");
   JSONArray selected=new JSONArray(),links=found.optJSONArray("links");
   if(links!=null)for(int i=0;i<Math.min(5,links.length());i++){JSONObject r=links.optJSONObject(i);if(r!=null&&allowed(scope,r.optString("url")))selected.put(r);}
   found.put("links",selected);
   result=PublicResearch.readResults(prior.query,prior.query,found,progress,preview,prior.seen,url->{
    if(!allowed(scope,url))throw new IllegalArgumentException("Poza zakresem");
    if(seen.size()<12)seen.add(url);
    PublicWeb.Page page=PublicWeb.readPage(url);
    if(!allowed(scope,page.url))throw new IllegalArgumentException("Poza zakresem");
    return page;
   },true);
  }catch(ResearchStop059.Cancelled stop){throw stop;}catch(Exception error){ResearchStop059.check();result=new PublicResearch.Result("Nie udało mi się uzyskać wyników w wybranym publicznym źródle. Nie będę zgadywać.",new JSONArray(),new JSONArray());}
  ResearchStop059.check();
  if(result.links.length()>0){
   JSONObject kept=ResearchRefine061.carry(a,ResearchMore054.anchor(prior.query,result,seen,prior.round+1,a.optJSONArray("research_all")));
   return new ResearchPair062.Result(head+"\n"+result.text,kept);
  }
  JSONObject kept=new JSONObject(a.toString()).put("research_round",prior.round+1).put("research_seen",new JSONArray(seen));
  return new ResearchPair062.Result(head+"\n"+result.text+"\n"+HELD,kept);
 }
}
