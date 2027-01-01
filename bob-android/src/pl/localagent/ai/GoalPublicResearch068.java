package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** One-shot public read goal adapter, never replay a public network step. */
final class GoalPublicResearch068 {
 static final String KEY="goal_public068",HOLD="Nie potwierdziłem bezpiecznego planu publicznego odczytu. Nie wysłałem zapytania do internetu.";
 static final long TTL_MS=10*60*1000;
 static final Pattern VETO=Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|prywatn\\w*|konto\\w*|adres zamieszkania|gdzie mieszka|numer(?:ze|u)? telefonu|dane osobowe|nr konta|pesel|hasl\\w*|token\\w*|nie (?:korzystaj|szukaj|sprawdzaj|wyszukuj|przeszukuj) (?:z )?(?:internetu|internecie|sieci)|bez internetu)\\b");
 static final Pattern FRESH=Pattern.compile("\\b(?:dzis\\w*|dzisiaj|jutro|wczoraj|teraz|obecn\\w*|aktualn\\w*|najnowsz\\w*|ostatni\\w*|biezac\\w*|ponown\\w*|sprawdz\\w*|odswiez\\w*)\\b");
 static String scope()throws Exception{return GoalContract068.digest(new JSONObject().put("scope","public-web-read-only").put("version",1));}
 static boolean addressLookup(String question,String q){
  String t=ResearchPolicy.fold(question),v=ResearchPolicy.fold(q);
  return Pattern.compile("\\b(?:adres(?:u|y|em|ie)?|miejsce zamieszkania)\\b").matcher(v).find()
   &&!Pattern.compile("^(?:co to(?: jest)?|czym jest|jak dziala)\\b").matcher(t).find()
   &&!Pattern.compile("\\badres (?:strony|url|ip serwera dns$|ip publicznego serwera$|siedziby (?:firmy|fundacji|urzedu|instytucji)|biura (?:firmy|fundacji|urzedu|instytucji))\\b").matcher(v).find();
 }
 static boolean authorized(String question,String q,String route){try{
  if(question==null||q==null||question.length()<1||question.length()>350||!Arrays.asList("natural","explicit","current").contains(route)||PersonalMemory.sensitive(question)||!ProjectReadPolicy.scrub(question).equals(question)||VETO.matcher(ResearchPolicy.fold(question)).find()||VETO.matcher(ResearchPolicy.fold(q)).find()||addressLookup(question,q))return false;
  for(char c:(question+q).toCharArray())if(c<32)return false;
  if("natural".equals(route)&&CurrentResearch066.request(question)!=null)return false;
  String expected="natural".equals(route)?ResearchPolicy.query(question):"current".equals(route)?CurrentResearch066.request(question):ResearchPolicy.explicitReadQuery(question);
  return expected!=null&&!expected.isEmpty()&&expected.equals(q)&&PublicSearchPolicy.check(q).equals(q);
 }catch(Exception e){return false;}}
 static JSONObject envelope(String question,String q,String route,boolean offline)throws Exception{
  if(!authorized(question,q,route))return null;
  JSONObject step=new JSONObject().put("id","public1").put("tool","public_research068").put("args",new JSONObject().put("query",q).put("route",route)).put("effect",offline?"local_read":"public_read");
  return GoalContract068.build(GoalContract068.digest(question),scope(),new JSONArray().put(step),offline?"none":"public_read",1);
 }
 static final class Verified{final JSONObject result;final Map<Integer,String> quotes;Verified(JSONObject r,Map<Integer,String> q){result=r;quotes=q;}}
 static Verified verify(JSONObject plan,JSONObject anchor)throws Exception{
  if(!GoalContract068.validPlan(plan))throw new IllegalArgumentException("Invalid goal envelope");
  JSONObject step=plan.getJSONArray("steps").getJSONObject(0);String q=step.getJSONObject("args").getString("query");Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);
  ResearchSynthesis068.Result comparison=ResearchSynthesis068.assess(anchor,q,"current".equals(step.getJSONObject("args").optString("route")),"local_read".equals(step.optString("effect")));
  Map<Integer,String> quotes=comparison.quotes;JSONArray checked=new JSONArray(),full=new JSONArray(quotes.keySet()),rows=anchor==null?null:anchor.optJSONArray("read_sources");
  List<SourceLinks053.Link> verified=SourceLinks053.verified(anchor);Set<String> keysSeen=new HashSet<>();boolean valid=rows!=null&&rows.length()==verified.size()&&rows.length()<=3&&rows.length()>0;
  if(valid)for(SourceLinks053.Link l:verified){String key=PublicResearch.resourceKey(l.url);if(key==null||!keysSeen.add(key)||!l.url.matches("https://[A-Za-z0-9._~%:/-]+"))valid=false;}
  if(valid&&!keys.isEmpty()&&keys.size()<=PageEvidence.MAX_QUERY_TERMS){
   for(SourceLinks053.Link l:verified){
    JSONObject row=rows.getJSONObject(l.number-1);List<String> body=ResearchAudit059.quoted(row);if(body.isEmpty())continue;
    checked.put(new JSONObject().put("source",l.number).put("url",l.url).put("capture_ms",row.has("read_at_epoch_ms")?row.opt("read_at_epoch_ms"):JSONObject.NULL).put("body_digest",GoalContract068.digest(new JSONArray(body))));

   }
  }
  String state=comparison.data.optString("state");boolean current="current".equals(step.getJSONObject("args").optString("route"));
  String status=full.length()>0&&!"conflicting".equals(state)&&!current?"verified":"inconclusive";
  String note="conflicting".equals(state)?"Odczytane deklaracje są sprzeczne; zachowuję oba cytaty, nie rozstrzygam odpowiedzi.":current&&full.length()>0?"Odczytano pasujące fragmenty, lecz nie potwierdzono aktualnego stanu.":full.length()>0?"Potwierdziłem dopasowany cytat z odczytanej strony, nie jego prawdziwość ani aktualność.":"contextual".equals(state)?"Potwierdziłem kontekst sekcji i cytat, lecz nie samodzielny pełny dowód.":"Nie potwierdziłem pełnego dopasowania cytatu; nie zgaduję.";
  JSONObject evidence=new JSONObject().put("actual_reads",checked).put("full_sources",full).put("comparison",comparison.data);
  if(!GoalContract068.bounded(evidence,4096)&&comparison.data.has("coverage")){JSONObject compact=new JSONObject(comparison.data.toString()).put("coverage",new JSONObject().put("digest",GoalContract068.digest(comparison.data.get("coverage"))));evidence.put("comparison",compact);}
  JSONObject result=GoalContract068.stepResult(step,status,evidence,note);
  return new Verified(result,quotes);
 }
 static final class Result {final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result cache(String question,String q,String route,JSONObject prior,long now)throws Exception{
  if(!"natural".equals(route)||FRESH.matcher(ResearchPolicy.fold(question)).find()||prior==null||!q.equals(prior.optString("research_query")))return null;
  JSONObject meta=prior.optJSONObject(KEY),online=envelope(question,q,route,false);if(online==null||meta==null||!online.optString("goal_sha").equals(meta.optString("goal_sha")))return null;
  Verified previous=verify(online,prior);if((!"verified".equals(previous.result.optString("status"))&&!"conflicting".equals(previous.result.getJSONObject("evidence").getJSONObject("comparison").optString("state")))||previous.quotes.isEmpty()||!GoalContract068.canonical(previous.result).equals(GoalContract068.canonical(meta.opt("verified_read"))))return null;
  JSONArray actual=previous.result.getJSONObject("evidence").getJSONArray("actual_reads");int times=0;
  for(int i=0;i<actual.length();i++){JSONObject r=actual.getJSONObject(i);if(!previous.quotes.containsKey(r.optInt("source")))continue;Object raw=r.opt("capture_ms");if(!(raw instanceof Long)&&!(raw instanceof Integer))return null;long t=((Number)raw).longValue();if(t>now||now-t>TTL_MS)return null;times++;}
  if(times==0)return null;
  JSONObject local=envelope(question,q,route,true);Verified step=verify(local,prior);JSONObject copy=new JSONObject(prior.toString()).put(KEY,new JSONObject().put("goal_sha",online.optString("goal_sha")).put("plan_sha",local.optString("plan_sha")).put("network","none").put("verified_read",previous.result).put("last_step",step.result));
  StringBuilder out=new StringBuilder("Korzystam lokalnie z poprzedniego potwierdzonego odczytu tego samego pytania. Nie wysłałem nowego zapytania ani nie pobierałem stron ponownie.");
  JSONArray rows=prior.getJSONArray("read_sources");for(Map.Entry<Integer,String> e:previous.quotes.entrySet()){JSONObject row=rows.getJSONObject(e.getKey()-1);out.append("\n[S"+e.getKey()+"] "+row.getString("url")+"\n"+CaptureTime053.label(row)+"\n• „"+e.getValue()+"”");}
  out.append("\nTo zachowane cytaty, nie nowe potwierdzenie prawdziwości lub aktualności. Jeśli chcesz aktualizację, poproś o ponowne odczytanie źródła.");
  ResearchSynthesis068.Result comparison=ResearchSynthesis068.assess(prior,q,false,true);
  copy.put(ResearchSynthesis068.KEY,comparison.data);
  return new Result(ResearchSynthesis068.attach(out.toString(),comparison,false,true),copy);
 }
 static Result run(String question,String q,String route,JSONObject prior,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ))return new Result(TurnCeiling071.MESSAGE,null);
  JSONObject plan=envelope(question,q,route,false);if(plan==null)return new Result(HOLD,null);
  Result saved=cache(question,q,route,prior,CaptureTime053.now());if(saved!=null)return saved;
  ResearchStop059.check();ResearchStop059.publicCheckpoint068(q);progress.report("Cel: potwierdzenie publicznego odczytu źródeł.");
  String answer;JSONObject anchor;
  if("current".equals(route)){ResearchPair062.Result fresh=CurrentResearch066.run(question,q,progress,preview);answer=fresh.text;anchor=fresh.evidence;}
  else{PublicResearch.Result fresh=ResearchRecovery065.run(question,q,progress,preview);answer=fresh.text;anchor=ResearchMore054.anchor(q,fresh,Collections.emptySet(),1);}
  ResearchStop059.check();Verified state=verify(plan,anchor);
  anchor.put(KEY,new JSONObject().put("goal_sha",plan.optString("goal_sha")).put("plan_sha",plan.optString("plan_sha")).put("network","public_read").put("verified_read",state.result).put("last_step",state.result));
  ResearchSynthesis068.Result comparison=ResearchSynthesis068.assess(anchor,q,"current".equals(route),false);
  anchor.put(ResearchSynthesis068.KEY,comparison.data);
  return new Result(ResearchSynthesis068.attach(answer,comparison,"current".equals(route),false),anchor);
 }
}
