package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Natural facet, relevant observed internal link, actual body required. */
final class ResearchLinkFacet067{
 static final class Candidate{final String url,label;final int prior;Candidate(String u,String l,int n){url=u;label=l;prior=n;}}
 static final class Result{final String text;final JSONObject evidence;final Set<String> attempted;Result(String t,JSONObject e,Set<String> a){text=t;evidence=e;attempted=a;}}
 static List<Candidate> candidates(JSONObject a,ResearchRefine061.Plan plan,String aspect){
  List<Candidate> out=new ArrayList<>();
  if(a==null||plan==null||plan.site!=null||!"research".equals(a.optString("kind"))||a.has("research_direct")||!"web".equals(a.optString("research_provider061","web")))return out;
  Set<String> needed=PageEvidence.localKeys(aspect);if(needed.isEmpty()||needed.size()>PageEvidence.MAX_QUERY_TERMS)return out;
  JSONArray rows=a.optJSONArray("read_sources");List<SourceLinks053.Link> verified=SourceLinks053.verified(a);if(rows==null||rows.length()!=verified.size())return out;
  Set<String> seen=new HashSet<>();for(SourceLinks053.Link l:verified)seen.add(PublicResearch.resourceKey(l.url));
  for(SourceLinks053.Link prior:verified){
   JSONObject row=rows.optJSONObject(prior.number-1);if(ResearchAudit059.quoted(row).isEmpty())continue;
   List<String> body=ResearchAudit059.passages(row);
   JSONArray internal=row.optJSONArray(InternalReferences069.KEY),links=row.optJSONArray("links");
   for(JSONArray list:new JSONArray[]{internal,links}){
   if(list==null)continue;
   for(int i=0;i<Math.min(8,list.length());i++){
    JSONObject item=list.optJSONObject(i);if(item==null||!(item.opt("label") instanceof String))continue;
    String context=list==internal?item.optString("context"):"";
    if(list==internal&&(!body.contains(context)||!context.contains(item.optString("label"))||!InternalReferences069.eligible(item.optString("url"),prior.url)))continue;
    String url=item.optString("url"),key=PublicResearch.resourceKey(url),label=item.optString("label");
    if(key==null||seen.contains(key)||!PublicResearch.host(url).equals(PublicResearch.host(prior.url)))continue;
    try{
     String path=new URI(url).getPath();if(path.toLowerCase(Locale.ROOT).matches(".*\\.(pdf|zip|apk|exe|msi|docx|xlsx)$"))continue;
     label=label.substring(0,Math.min(100,label.length()));
     List<PageEvidence.Scored> hits=PageEvidence.matches(Collections.singletonList(label+" "+path.replace('/',' ').replace('-',' ')+" "+context),needed,true);
     if(hits.isEmpty()||!hits.get(0).found.equals(needed))continue;
     seen.add(key);out.add(new Candidate(url,label,prior.number));if(out.size()>=2)return out;
    }catch(Exception e){continue;}
   }
   }
  }
  return out;
 }
 static Result run(JSONObject a,ResearchRefine061.Plan plan,String aspect,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  List<Candidate> found=candidates(a,plan,aspect);Set<String> attempted=new LinkedHashSet<>();if(found.isEmpty())return new Result(null,null,attempted);
  Set<String> keys=PageEvidence.localKeys(plan.query);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return new Result(null,null,attempted);
  progress.report("Sprawdzam pasujące odnośniki z wcześniej odczytanych źródeł…");
  JSONArray candidates=new JSONArray();for(Candidate c:found)candidates.put(new JSONObject().put("url",c.url).put("label",c.label));
  JSONObject supplied=new JSONObject().put("provider","Odnośniki z poprzednich odczytów").put("links",candidates);
  PublicResearch.Result r=PublicResearch.readResults(plan.query,plan.query,supplied,progress,(u,t,b)->preview.show(u,t,b.replace("źródło [S","odczyt [R")),Collections.emptySet(),url->{attempted.add(url);return PublicWeb.readPage(url);},true);
  ResearchStop059.check();
  JSONArray rows=new JSONArray(),links=new JSONArray();StringBuilder out=new StringBuilder("Nowe zagadnienie sprawdziłem w pasujących odnośnikach z poprzednich źródeł, bez ogólnej wyszukiwarki.");
  for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
   String url=r.links.optString(j);JSONObject row=r.readSources.optJSONObject(j);if(row==null||!url.equals(row.optString("url")))continue;
   int prior=0;for(Candidate c:found)if(PublicResearch.resourceKey(c.url).equals(PublicResearch.resourceKey(url))){prior=c.prior;break;}if(prior==0)continue;
   String quote=null;for(PageEvidence.Scored hit:PageEvidence.matches(ResearchAudit059.passages(row),keys,true))if(hit.found.equals(keys)){quote=hit.text;break;}
   if(quote==null)continue;JSONArray excerpts=row.optJSONArray("excerpts");if(excerpts==null)continue;int index=-1;for(int z=0;z<excerpts.length();z++)if(quote.equals(excerpts.optString(z))){index=z;break;}if(index<0)continue;
   JSONObject kept=new JSONObject(row.toString());TreeSet<Integer> positions=new TreeSet<>();JSONArray prev=row.optJSONArray("body_indexes");if(prev==null)prev=row.optJSONArray("citation_indexes");if(prev!=null)for(int z=0;z<prev.length();z++)positions.add(prev.optInt(z));
   positions.add(index);kept.put("citation_indexes",new JSONArray().put(index)).put("body_indexes",new JSONArray(positions));rows.put(kept);links.put(url);out.append("\n[S"+rows.length()+"] "+url+" — odnośnik z poprzedniego źródła S"+prior+"\n• „"+quote+"”");
  }
  if(rows.length()==0)return new Result(null,null,attempted);
  out.append("\nTo odczytane fragmenty powiązanych stron, nie gwarancja niezależnego potwierdzenia.");
  JSONObject anchor=ResearchMore054.anchor(plan.query,new PublicResearch.Result("",links,rows),Collections.emptySet(),1).put("research_topic061",plan.root);
  return new Result(out.toString(),anchor,attempted);
 }
}
