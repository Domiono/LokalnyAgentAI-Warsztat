package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Two independently authorized ordinary public questions; bounded actual evidence. */
final class ResearchTwoQuestions069 {
 static final String KEY="research_questions069",HOLD="Rozdziel te pytania na dwa samodzielne publiczne tematy. Nie wysłałem żadnego zapytania do internetu.";
 static final String HEAD="(?:co to(?: jest)?|czym jest|kim jest|jak dzia[łl]a|dlaczego|kiedy|gdzie|kto|ile|jakie s[ąa]|jaka jest|jaki jest)\\b";
 static final Pattern SEP=Pattern.compile("(?iu)(?:\\?\\s*(?:(?:a|i|oraz)\\s+)?|[,;]\\s*(?:(?:a|i|oraz)\\s+)?|\\s+(?:a|i|oraz)\\s+)(?="+HEAD+")");
 static final Pattern ANAPHORA=Pattern.compile("\\b(?:jego|jej|ich|tego|tamtego|tamt[aeo]|ten|tutaj|tenze|on|ona|ono|one|to samo)\\b");
 static String[][] request(String text){
  if(text==null||text.length()>300||ResearchLiteralPhrase069.requested(text))return null;
  String[] clauses=SEP.split(text.trim(),-1);if(clauses.length==1||ResearchPolicy.query(clauses[0])==null)return null;
  if(clauses.length!=2||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||GoalPublicResearch068.VETO.matcher(ResearchPolicy.fold(text)).find())return new String[0][];
  String[][] result=new String[2][2];for(int i=0;i<2;i++){
   String q=ResearchPolicy.query(clauses[i]);
   if(q==null||ANAPHORA.matcher(ResearchPolicy.fold(q)).find()||!GoalPublicResearch068.authorized(clauses[i],q,"natural")||PageEvidence.localKeys(q).isEmpty()||PageEvidence.localKeys(q).size()>PageEvidence.MAX_QUERY_TERMS)return new String[0][];
   result[i]=new String[]{clauses[i],q};
  }
  return result[0][1].equals(result[1][1])?new String[0][]:result;
 }
 static String match(JSONObject row,String q){
  Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 required=new ResearchNumbers066(q);
  for(PageEvidence.Scored hit:PageEvidence.matches(ResearchAudit059.passages(row),keys,true))if(hit.found.equals(keys)&&required.permits(hit.text))return hit.text;
  return null;
 }
 static final class Saved {
  final JSONObject row;final List<String> body,quotes=new ArrayList<>();
  Saved(JSONObject original)throws JSONException{
   row=new JSONObject();for(String k:new String[]{"kind","url","read_at_epoch_ms","source_dates065","source_identity065","external_refs068","internal_refs069","links"})if(original.has(k))row.put(k,original.get(k));
   body=ResearchAudit059.passages(original);
  }
  void add(String quote)throws JSONException {
   if(!quotes.contains(quote))quotes.add(quote);
   Set<String> unique=new LinkedHashSet<>(quotes);unique.addAll(body);
   JSONArray parts=new JSONArray(),cite=new JSONArray(),indexes=new JSONArray();for(String v:unique){if(parts.length()>=32)break;indexes.put(parts.length());parts.put(v);}
   for(int i=0;i<quotes.size();i++)cite.put(i);row.put("excerpts",parts).put("citation_indexes",cite).put("body_indexes",indexes);
  }
 }
 static ResearchPair062.Result run(String[][] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2)return new ResearchPair062.Result(HOLD,null);
  Map<String,JSONObject> cache=new LinkedHashMap<>();Map<String,Saved> selected=new LinkedHashMap<>();Set<String> seen=new LinkedHashSet<>();
  JSONArray proof=new JSONArray();StringBuilder out=new StringBuilder("Dzielę polecenie na dwa samodzielne pytania publiczne; sprawdzam każde osobno.");
  int completed=0,searches=0;boolean providerFailed=false;
  for(int n=0;n<2;n++){
   final int i=n+1;String question=spec[n][0],q=spec[n][1];ResearchStop059.check();
   progress.report("Sprawdzam pytanie "+i+"/2: "+q);out.append("\n\nPytanie "+i+": "+question.trim().replaceAll("[ ?. !]+$","")+"?");
   boolean available=false;for(JSONObject row:cache.values())if(match(row,q)!=null)available=true;
   if(available)out.append("\nDrugie pytanie: wystarczył zachowany rzeczywiście odczytany fragment; bez nowego wyszukiwania.");
   else if(providerFailed)out.append("\nPoprzednie wyszukiwanie było niedostępne. Nie ponawiam automatycznie połączenia.");
   else{
    searches++;PublicResearch.Result r=PublicResearch.runMore(question,q,progress,(u,t,b)->preview.show(u,"Pytanie "+i+"/2 — "+t,b.replace("źródło [S","odczyt [R")),new LinkedHashSet<>(seen),true,u->{
     if(seen.size()<10)seen.add(u);PublicWeb.Page page=PublicWeb.readPage(u);if(seen.size()<10)seen.add(page.url);return page;
    });ResearchStop059.check();providerFailed=r.text.startsWith("Nie udało mi się uzyskać wyników");
    for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
     String u=r.links.optString(j),key=PublicResearch.resourceKey(u);JSONObject row=r.readSources.optJSONObject(j);
     if(key!=null&&row!=null&&u.equals(row.optString("url"))&&!ResearchAudit059.quoted(row).isEmpty())cache.putIfAbsent(key,row);
    }
   }
   JSONArray hits=new JSONArray();
   for(Map.Entry<String,JSONObject> entry:cache.entrySet()){
    String key=entry.getKey();JSONObject row=entry.getValue();String v=match(row,q);if(v==null)continue;
    Saved saved=selected.get(key);if(saved==null){saved=new Saved(row);selected.put(key,saved);}saved.add(v);
    int ordinal=new ArrayList<>(selected.keySet()).indexOf(key)+1;hits.put(new JSONObject().put("source",ordinal).put("quote_digest",GoalContract068.digest(v)));
    out.append("\n[S"+ordinal+"] "+row.getString("url")+"\n• „"+v+"”");
   }
   proof.put(new JSONObject().put("query",q).put("sources",hits));if(hits.length()>0)completed++;else out.append("\nNie znalazłem pełnego pasującego tekstu dla tego pytania. Nie zgaduję.");
  }
  out.append("\nPytania z pełnym pasującym odczytem: "+completed+"/2. Liczba wyszukiwań: "+searches+". Cytaty nie są niezależnym potwierdzeniem prawdziwości ani kompletności.");
  JSONArray rows=new JSONArray(),links=new JSONArray();for(Saved saved:selected.values()){rows.put(saved.row);links.put(saved.row.getString("url"));}
  JSONObject a=rows.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put(KEY,proof);
  return new ResearchPair062.Result(out.toString(),a);
 }
}
