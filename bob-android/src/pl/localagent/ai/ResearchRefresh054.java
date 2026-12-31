package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Fresh capture only of selected verified source, compare bounded literal excerpts. */
final class ResearchRefresh054{
 static Integer request(String text){Matcher m=Pattern.compile("(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodlo\\s+s?(\\d{1,2})[.!?]*").matcher(ResearchPolicy.fold(text));return m.matches()?Integer.parseInt(m.group(1)):null;}
 static JSONObject target(JSONObject a,int index){
  if(a==null||!"research".equals(a.optString("kind")))return null;
  for(SourceLinks053.Link l:SourceLinks053.verified(a))if(l.number==index)return a.optJSONArray("read_sources").optJSONObject(index-1);
  return null;
 }
 static List<String> strings(JSONArray rows){List<String> data=new ArrayList<>();if(rows!=null)for(int i=0;i<Math.min(128,rows.length());i++)if(rows.opt(i) instanceof String)data.add(rows.optString(i));return PageEvidence.snapshot(data);}
 static String compare(JSONObject old,JSONObject fresh)throws Exception{
  if(!old.getString("url").equals(fresh.getString("url")))throw new IllegalArgumentException();
  List<String> before=strings(old.optJSONArray("excerpts")),after=strings(fresh.optJSONArray("excerpts"));if(before.isEmpty()||after.isEmpty())throw new IllegalArgumentException();
  int common=0;for(String x:before)if(after.contains(x))common++;
  String url=fresh.getString("url");
  return "Ponowny odczyt tego samego publicznego źródła: "+url+".\nPoprzedni: "+CaptureTime053.label(old)+"\nNowy: "+CaptureTime053.label(fresh)+"\nW nowym ograniczonym odczycie zachowało się "+common+"/"+before.size()+" poprzednich fragmentów; "+(before.size()-common)+" nie odnaleziono. To nie dowód zmiany całej strony.\n"+PageEvidence.result(url,after,"");
 }
 static final class Result{final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 // Update a single exact verified source within ordinary modern research,
 // while preserving unchanged source numbers and invalidating stale verdicts.
 static boolean setEnabled(JSONObject a){
  JSONArray urls=a==null?null:a.optJSONArray("sources");
  return a!=null&&(a.optJSONObject("goal_public068")!=null||a.optBoolean("refresh_set069"))&&urls!=null&&urls.length()>=2&&urls.length()<=3&&!a.has("research_direct")&&!a.has("research_site")&&!a.has("research_bundle")&&!a.has("verification_claim066");
 }
 static Result replaceSet(JSONObject a,int index,PublicWeb.Page page,JSONObject fresh)throws Exception{
  String q=ResearchRefine061.safe(a.optString("research_query"));
  if(q==null||ResearchAudit059.sources(a).isEmpty())return failed(a,"niezweryfikowane zestawienie");
  Set<String> keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return failed(a,"niepoprawny zakres pytania");
  List<String> body=new ArrayList<>(new LinkedHashSet<>(page.body)),matches=new ArrayList<>();ResearchNumbers066 nums=new ResearchNumbers066(q);
  for(PageEvidence.Scored hit:PageEvidence.matches(body,keys,true))if(hit.found.equals(keys)&&nums.permits(hit.text)&&matches.size()<2)matches.add(hit.text);
  if(matches.isEmpty())return new Result("Nie potwierdziłem pełnego pasującego tekstu w nowym odczycie. Zachowuję wcześniejsze cytaty i numery źródeł.",a);
  List<String> retained=new ArrayList<>(new LinkedHashSet<>(matches));for(String v:body)if(!retained.contains(v)&&retained.size()<32)retained.add(v);
  JSONArray cites=new JSONArray(),positions=new JSONArray();for(int i=0;i<retained.size();i++){positions.put(i);if(i<matches.size())cites.put(i);}
  fresh.put("excerpts",new JSONArray(retained)).put("citation_indexes",cites).put("body_indexes",positions);
  if(page.sourceDates065.length()>0)fresh.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)fresh.put("source_identity065",page.sourceIdentity065);if(page.externalRefs068.length()>0)fresh.put(PublicReferences068.KEY,page.externalRefs068);if(page.internalRefs069.length()>0)fresh.put(InternalReferences069.KEY,page.internalRefs069);
  JSONArray urls=a.getJSONArray("sources"),rows=new JSONArray(a.getJSONArray("read_sources").toString());JSONObject old=rows.getJSONObject(index-1);rows.put(index-1,fresh);
  ResearchMore054.Prior saved=ResearchMore054.saved(a);if(saved==null)return failed(a,"niezweryfikowany zakres");
  JSONArray other=new JSONArray(),all=a.optJSONArray("research_all");Set<String> current=new HashSet<>();for(int i=0;i<urls.length();i++)current.add(urls.optString(i));
  if(all!=null)for(int i=0;i<all.length();i++){JSONObject row=all.optJSONObject(i);if(row!=null&&!current.contains(row.optString("url")))other.put(row);}
  JSONObject kept=ResearchMore054.anchor(q,new PublicResearch.Result("",urls,rows),saved.seen,saved.round,other).put("refresh_set069",true);
  ResearchSynthesis068.Result synthesis=ResearchSynthesis068.assess(kept,q,false,false);kept.put(ResearchSynthesis068.KEY,synthesis.data);
  StringBuilder out=new StringBuilder("Ponowny odczyt tego samego publicznego źródła [S"+index+"]: "+fresh.getString("url")+".\nPoprzedni: "+CaptureTime053.label(old)+"\nNowy: "+CaptureTime053.label(fresh)+"\nZachowuję numery źródeł i ponownie porównuję zachowane cytaty. Pozostałe źródła nie zostały ponownie pobrane.");
  for(String v:matches)out.append("\n• „").append(v).append("”");
  return new Result(out+"\n"+synthesis.report,kept);
 }
 static Result run(JSONObject a,int index){
  return run(a,index,PublicWeb::readPage);
 }
 static Result run(JSONObject a,int index,PublicResearch.Reader reader){
  JSONObject old=target(a,index);
  if(old==null)return new Result("Nie ma takiego potwierdzonego źródła do odświeżenia.",a);
  try{
   ResearchStop059.check();
   PublicWeb.Page page=reader.read(old.getString("url"));
   ResearchStop059.check();
   PublicWeb.validate(new URI(page.url));
   if(page.body.isEmpty())
    return failed(a,"brak dostępnego tekstu");
   if(!old.getString("url").equals(page.url))
    return failed(a,"zmiana adresu strony");
   JSONArray links=new JSONArray();
   for(String[] l:page.links)links.put(new JSONObject().put("url",l[0]).put("label",l[1]));
   JSONObject fresh=new JSONObject().put("kind","web").put("host",new URI(page.url).getHost())
    .put("url",page.url).put("links",links).put("excerpts",new JSONArray(page.excerpts))
    .put("read_at_epoch_ms",CaptureTime053.now());
   if(setEnabled(a))return replaceSet(a,index,page,fresh);
   return new Result(compare(old,fresh),fresh);
  }catch(ResearchStop059.Cancelled stop){throw stop;}
  catch(PublicWeb.RateLimit e){return new Result("Limit ponownego odczytu. Zachowuję poprzednie źródło, nie ponawiam automatycznie.",a);}
  catch(Exception e){
   ResearchStop059.check();
   return failed(a,PublicWeb.issue(e));
  }
 }
 static Result failed(JSONObject a,String reason){
  return new Result("Nie potwierdziłem ponownego odczytu tego źródła ("+reason+"). "
   +"Zachowuję poprzednie fragmenty.",a);
 }
}
