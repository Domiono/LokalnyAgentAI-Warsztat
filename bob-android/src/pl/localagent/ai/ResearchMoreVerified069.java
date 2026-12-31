package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Continue a validated ordinary public goal with a separate attempted-address ledger. */
final class ResearchMoreVerified069 {
 static final String KEY="research_more_verified069",HELD="Nie uzyskałem nowego pasującego odczytu. Zachowuję poprzednie źródła i ich numery.",LIMIT="Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe, dokładniejsze pytanie.";
 static boolean requested(JSONObject a){
  if(a==null||ResearchAudit059.sources(a).isEmpty())return false;
  for(String k:new String[]{"research_site","research_direct","research_bundle","verification_claim066","natural_matrix066"})if(a.has(k))return false;
  if(!"web".equals(a.optString("research_provider061","web")))return false;
  JSONObject data=a.optJSONObject(ResearchSynthesis068.KEY);
  if(data==null||!Arrays.asList("fresh_capture_not_current_proof","cached_not_current").contains(data.optString("time")))return false;
  JSONArray full=data.optJSONArray("full_sources");
  return (Boolean.TRUE.equals(a.opt(KEY))||a.optJSONObject("goal_public068")!=null)&&full!=null&&full.length()>0;
 }
 static void remember(Set<String> seen,String url){
  String key=PublicResearch.resourceKey(url);if(key==null||seen.size()>=12)return;
  for(String v:seen)if(key.equals(PublicResearch.resourceKey(v)))return;
  seen.add(url);
 }
 static ResearchPair062.Result run(JSONObject a,ResearchMore054.Prior prior,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(prior.round>=ResearchMore054.MAX_ROUNDS)return new ResearchPair062.Result(LIMIT,a);
  String q=prior.query;if(!q.equals(ResearchRefine061.safe(q)))return new ResearchPair062.Result("Nie potwierdziłem publicznego zakresu poprzedniego pytania. Nie wysyłam nowego zapytania.",a);
  Set<String> seen=new LinkedHashSet<>(prior.seen);
  PublicResearch.Result r=PublicResearch.runMore(q,q,progress,(u,t,b)->preview.show(u,t,"Kandydat do nowej rundy; numeracja końcowa po sprawdzeniu.\n"+b.replace("źródło [S","odczyt [R")),prior.seen,true,u->{
   remember(seen,u);PublicWeb.Page p=PublicWeb.readPage(u);if(PublicResearch.host(p.url).equals(PublicResearch.host(u)))remember(seen,p.url);return p;
  });
  ResearchStop059.check();String answer=r.text;
  if(r.links.length()>0){
   JSONObject kept=ResearchRefine061.carry(a,ResearchMore054.anchor(q,r,seen,prior.round+1,a.optJSONArray("research_all")));
   ResearchSynthesis068.Result data=ResearchSynthesis068.assess(kept,q,false,false);
   JSONArray full=data.data.optJSONArray("full_sources");
   if(full!=null&&full.length()>0){
    kept.put(KEY,true).put(ResearchSynthesis068.KEY,data.data);
    return new ResearchPair062.Result(ResearchSynthesis068.attach(answer,data,false,false),kept);
   }
   answer="Nowe odczyty zawierały tylko częściowe dopasowania, nie potwierdziły całego pytania.";
  }
  JSONObject kept=new JSONObject(a.toString()).put(KEY,true).put("research_round",prior.round+1).put("research_seen",new JSONArray(seen));
  return new ResearchPair062.Result(answer+"\n"+HELD,kept);
 }
}
