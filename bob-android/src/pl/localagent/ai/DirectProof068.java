package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Two explicit URL slots, actual source map, bounded retry of one missing URL. */
final class DirectProof068{
 static final String KEY="direct_slots068";
 static final String HOLD="Nie ma jednego brakującego odczytu z dwóch wskazanych adresów. Podaj dwa publiczne adresy ponownie albo wskaż inne źródło do porównania.";
 static boolean requested(String text){return text!=null&&ResearchPolicy.fold(text).matches("(?:(?:prosze|to) )?(?:(?:sprobuj|sprawdz|odczytaj) ponownie (?:brakujacego|brakujace) zrodlo|sprobuj ponownie brakujacego zrodla|sprawdz jeszcze brakujace zrodlo)[.!?]*");}
 static boolean full(JSONObject row,String q){Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);if(keys.isEmpty())return false;for(PageEvidence.Scored hit:PageEvidence.matches(ResearchAudit059.passages(row),keys,true))if(hit.found.equals(keys)&&nums.permits(hit.text))return true;return false;}
 static final class Slot{final JSONObject meta,row;Slot(JSONObject m,JSONObject r){meta=m;row=r;}}
 static JSONObject meta(String requested,String actual,String state,int source)throws JSONException{return new JSONObject().put("requested",requested).put("actual",actual==null?JSONObject.NULL:actual).put("state",state).put("source",source);}
 static Slot readSlot(String url,String q,JSONArray existing,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  String target=PublicResearch.resourceKey(url);if(target==null)throw new IllegalArgumentException("Invalid address");
  for(int i=0;i<existing.length();i++){JSONObject row=existing.getJSONObject(i);if(target.equals(PublicResearch.resourceKey(row.optString("url"))))return new Slot(meta(url,row.getString("url"),"duplicate",i+1),null);}
  List<String> attempted=new ArrayList<>(),issues=new ArrayList<>();
  JSONObject found=new JSONObject().put("query",q).put("provider","Dwa wskazane adresy (bez wyszukiwania)").put("links",new JSONArray().put(new JSONObject().put("url",url).put("label","Wskazany adres").put("snippet","")));
  PublicResearch.Result r=PublicResearch.readResults(q,q,found,progress,(u,t,b)->preview.show(u,t,b.replace("źródło [S","odczyt [R")),Collections.emptySet(),u->{try{PublicWeb.Page p=PublicWeb.readPage(u);attempted.add(p.url);return p;}catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){issues.add(PublicWeb.issue(e));throw e;}},true);
  ResearchStop059.check();
  String actual=attempted.isEmpty()?null:attempted.get(attempted.size()-1);
  if(actual!=null&&(PublicResearch.resourceKey(actual)==null||!PublicResearch.host(actual).equals(PublicResearch.host(url))))actual=null;
  if(actual!=null)for(int i=0;i<existing.length();i++){JSONObject row=existing.getJSONObject(i);if(PublicResearch.resourceKey(actual).equals(PublicResearch.resourceKey(row.optString("url"))))return new Slot(meta(url,actual,"duplicate",i+1),null);}
  if(r.links.length()==0||r.readSources.length()==0){JSONObject slot=meta(url,actual,actual==null?"failed":"no_match",0);if(!issues.isEmpty())slot.put("issue",issues.get(issues.size()-1));return new Slot(slot,null);}
  JSONObject row=r.readSources.getJSONObject(0);return new Slot(meta(url,row.getString("url"),full(row,q)?"full":"partial",existing.length()+1),row);
 }
 static ResearchPair062.Result report(JSONObject a,boolean retry)throws Exception{
  String q=a.getString("research_query");JSONArray slots=a.getJSONArray(KEY),rows=a.getJSONArray("read_sources"),urls=a.getJSONArray("sources");
  StringBuilder out=new StringBuilder("Porównuję wyłącznie dwa wskazane adresy; nie rozstrzygam zgodności bez pasujących odczytów.\nDwa wskazane adresy (bez wyszukiwania).");
  if(retry)out.append("\nPonowiłem tylko brakujący wskazany adres. Nie pobierałem wcześniej zachowanej strony.");
  boolean allFull=true,missing=false;for(int n=0;n<slots.length();n++){String state=slots.getJSONObject(n).getString("state");allFull&="full".equals(state);missing|=Arrays.asList("failed","no_match").contains(state);}
  if(!allFull)out.append("\nNie uzyskałem dwóch pełnych, różnych odczytów, więc porównanie jest niepełne.");
  for(int n=0;n<slots.length();n++){
   JSONObject s=slots.getJSONObject(n);String state=s.getString("state");int i=s.getInt("source");out.append("\nAdres ").append(n+1).append(": ").append(s.getString("requested"));
   if("failed".equals(state)){out.append("\nNie potwierdziłem odczytu tego adresu.");if(s.has("issue"))out.append("\nNie odczytałem ").append(PublicResearch.host(s.getString("requested"))).append(" (").append(s.getString("issue")).append(").");continue;}
   if("no_match".equals(state)){out.append("\nOdczytano stronę, ale brak pasującego tekstu.");continue;}
   if("duplicate".equals(state)){out.append("\nTen adres prowadzi do już odczytanej strony [S").append(i).append("]. Nie liczę go jako drugiego źródła.");continue;}
   JSONObject row=rows.getJSONObject(i-1);out.append("\n[S").append(i).append("] ").append(row.getString("url")).append(" — ").append("full".equals(state)?"pełne dopasowanie haseł":"częściowy odczyt, nie rozstrzyga pytania");
   for(String v:ResearchAudit059.quoted(row))out.append("\n• „").append(v).append("”");
  }
  ResearchSynthesis068.Result synthesis=ResearchSynthesis068.assess(a,q,false,false);a.put(ResearchSynthesis068.KEY,synthesis.data);
  if(allFull&&synthesis.quotes.size()==2){String summary=ResearchChecks059.summary(Arrays.asList(synthesis.quotes.get(1),synthesis.quotes.get(2))).trim();if(!summary.isEmpty())out.append("\n").append(summary);}
  out.append("\n").append(synthesis.report);if(urls.length()==0)out.append(ResearchResume054.HINT);
  if(missing&&rows.length()==1)out.append("\nMożesz poprosić: „Spróbuj ponownie brakującego źródła.”");
  if(urls.length()>0){out.append("\nŹródła odczytane przez Boba:");for(int i=0;i<urls.length();i++)out.append("\n[S").append(i+1).append("] ").append(urls.getString(i));}
  return new ResearchPair062.Result(out.toString(),a);
 }
 static JSONObject keep(String q,JSONArray requested,JSONArray slots,JSONArray rows)throws Exception{
  JSONArray urls=new JSONArray();for(int i=0;i<rows.length();i++)urls.put(rows.getJSONObject(i).getString("url"));
  return ResearchMore054.anchor(q,new PublicResearch.Result("",urls,rows),Collections.emptySet(),1).put("research_direct",requested).put(KEY,slots);
 }
 static ResearchPair062.Result run(String u,String v,String q,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  DirectCompare055.validatePair(u,v);JSONArray slots=new JSONArray(),rows=new JSONArray(),requested=new JSONArray().put(u).put(v);
  for(String url:new String[]{u,v}){Slot s=readSlot(url,q,rows,progress,preview);slots.put(s.meta);if(s.row!=null)rows.put(s.row);}
  return report(keep(q,requested,slots,rows),false);
 }
 static int missing(JSONObject a){
  try{
   if(a==null||!"research".equals(a.optString("kind"))||ResearchAudit059.sources(a).size()!=1)return -1;
   JSONArray slots=a.getJSONArray(KEY),targets=a.getJSONArray("research_direct"),rows=a.getJSONArray("read_sources");
   if(slots.length()!=2||targets.length()!=2||rows.length()!=1)return -1;DirectCompare055.validatePair(targets.getString(0),targets.getString(1));int selected=-1;
   for(int i=0;i<2;i++){JSONObject s=slots.getJSONObject(i);if(!targets.getString(i).equals(s.getString("requested")))return -1;if(Arrays.asList("failed","no_match").contains(s.getString("state"))&&s.getInt("source")==0){if(selected>=0)return -1;selected=i;}}
   if(selected<0)return -1;
   JSONObject other=slots.getJSONObject(1-selected),row=rows.getJSONObject(0);
   if(!Arrays.asList("full","partial").contains(other.getString("state"))||other.getInt("source")!=1||!row.getString("url").equals(other.getString("actual"))||!PublicResearch.host(other.getString("requested")).equals(PublicResearch.host(row.getString("url"))))return -1;
   return selected;
  }catch(Exception e){return -1;}
 }
 static ResearchPair062.Result retry(JSONObject a,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  int i=missing(a);if(i<0)return new ResearchPair062.Result(HOLD,a);
  JSONArray rows=new JSONArray(a.getJSONArray("read_sources").toString()),slots=new JSONArray(a.getJSONArray(KEY).toString());String q=a.getString("research_query");
  Slot s=readSlot(slots.getJSONObject(i).getString("requested"),q,rows,progress,preview);slots.put(i,s.meta);if(s.row!=null)rows.put(s.row);
  return report(keep(q,a.getJSONArray("research_direct"),slots,rows),true);
 }
}
