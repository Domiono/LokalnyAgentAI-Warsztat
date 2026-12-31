package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Evidence-only natural follow-up against one immediate multi-domain research result. */
final class ResearchFollowAnswer065{
 static final String HOLD="Najpierw wykonaj publiczny research z odczytanymi źródłami. Nie zgaduję na podstawie tytułów ani wyników wyszukiwarki.";
 static final Set<String> STOP=new HashSet<>(Arrays.asList("powiedz","podaj","opisz","wyjasnij","wedlug","tych","zrodel","zrodla","odczytanych","przeczytanych","wynika","jaki","jaka","jakie","sa","ma","mam","ile","kiedy","gdzie","dlaczego","najwazniejsze","potwierdzone","informacje"));
 static String request(String text,JSONObject a){
  if(text==null||text.length()>200)return null;String t=ResearchPolicy.fold(text).replaceAll("[ .!?]+$","");
  Matcher m=Pattern.compile("wedlug (?:tych|odczytanych|przeczytanych) zrodel[ ,:]+(.+)").matcher(t);if(m.matches()){String q=ResearchLiteralPhrase069.restore(m.group(1),text);return q==null?"":q;}
  m=Pattern.compile("(.+) wedlug (?:tych|odczytanych|przeczytanych) zrodel").matcher(t);if(m.matches()){String q=ResearchLiteralPhrase069.restore(m.group(1),text);return q==null?"":q;}
  String q=a!=null&&"research".equals(a.optString("kind"))?GroundedEvidence.explicitQuestion(text):null;
  if(q==null)return null;String restored=ResearchLiteralPhrase069.restore(q,text);return restored==null?"":restored;
 }
 static final class Candidate{
  int index,score;Set<String> coverage;String quote;
  Candidate(int i,int s,Set<String> c,String q){index=i;score=s;coverage=c;quote=q;}
 }
 static final class Choice{
  final int score;final List<Candidate> rows;
  Choice(int score,List<Candidate> rows){this.score=score;this.rows=rows;}
 }
 static List<Candidate> choosePartial(List<Candidate> candidates,Set<String> keys){
  List<String> terms=new ArrayList<>(keys);Collections.sort(terms);int size=1<<terms.size();
  Choice[][] dp=new Choice[5][size];dp[0][0]=new Choice(0,new ArrayList<>());
  // Descending quote count prevents reusing the same actual passage.
  for(Candidate c:candidates){int mask=0;for(int i=0;i<terms.size();i++)if(c.coverage.contains(terms.get(i)))mask|=1<<i;
   for(int count=3;count>=0;count--)for(int old=0;old<size;old++){
    Choice prior=dp[count][old];int next=old|mask;if(prior==null||next==old)continue;
    int score=prior.score+c.score;Choice existing=dp[count+1][next];
    if(existing==null||score>existing.score){List<Candidate> rows=new ArrayList<>(prior.rows);rows.add(c);dp[count+1][next]=new Choice(score,rows);}
   }
  }
  Choice best=dp[0][0];int covered=0;
  for(int count=1;count<=4;count++)for(int mask=1;mask<size;mask++){Choice c=dp[count][mask];int n=Integer.bitCount(mask);
   if(c!=null&&(n>covered||n==covered&&(count<best.rows.size()||count==best.rows.size()&&c.score>best.score))){best=c;covered=n;}}
  return best.rows;
 }
 static String answer(JSONObject a,String q){
  if(a==null||!"research".equals(a.optString("kind")))return HOLD;
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");
  if(links==null||rows==null||links.length()!=rows.length()||links.length()<1||links.length()>9||SourceLinks053.verified(a).size()!=links.length())return HOLD;
  Set<String> keys=PageEvidence.localKeys(q);keys.removeAll(STOP);
  boolean summary=ResearchPolicy.fold(q).replaceAll("[ .!?]+$","").equals("podsumuj najwazniejsze potwierdzone informacje");
  if(keys.size()>PageEvidence.MAX_QUERY_TERMS)return PageEvidence.SHORTEN;
  if(!summary&&keys.isEmpty())return "Podaj konkretne pytanie dotyczące zachowanych źródeł.";
  String tableAnswer=summary?"":ResearchTableRows069.report(a,q).text;
  List<Candidate> candidates=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<rows.length();i++){
   String key=PublicResearch.resourceKey(links.optString(i));if(key==null||!seen.add(key))continue;
   JSONObject row=rows.optJSONObject(i);
   if(summary){List<String> quotes=ResearchAudit059.quoted(row);if(!quotes.isEmpty())candidates.add(new Candidate(i+1,0,Collections.emptySet(),quotes.get(0)));}
   else{List<String> passages=new ArrayList<>(ResearchAudit059.passages(row));List<String> phrases=ResearchLiteralPhrase069.constraints(q);passages.removeIf(v->!ResearchLiteralPhrase069.permits(v,phrases));List<PageEvidence.Scored> rank=PageEvidence.matches(passages,keys,true);Set<Set<String>> distinct=new HashSet<>();
    for(PageEvidence.Scored hit:rank){if(distinct.add(new HashSet<>(hit.found)))candidates.add(new Candidate(i+1,hit.score,hit.found,hit.text));if(hit.found.equals(keys))break;}
   }
  }
  if(candidates.isEmpty())return tableAnswer.isEmpty()?"Nie znalazłem pasującego tekstu w zapisanych fragmentach tych źródeł. Nie pobierałem stron ponownie.":tableAnswer+"\nNie pobierałem stron ponownie.";
  List<Candidate> full=new ArrayList<>(),chosen=new ArrayList<>();Set<String> coverage=new HashSet<>();
  for(Candidate c:candidates)if(summary||c.coverage.equals(keys))full.add(c);
  if(!full.isEmpty()){full.sort(Comparator.comparingInt((Candidate c)->-c.score).thenComparingInt(c->c.index));chosen.addAll(full.subList(0,Math.min(4,full.size())));}
  else{chosen.addAll(choosePartial(candidates,keys));for(Candidate c:chosen)coverage.addAll(c.coverage);}
  StringBuilder out=new StringBuilder("Zachowane fragmenty z bieżącego researchu, bez ponownego pobierania stron.");
  if(summary)out.append("\nNajważniejsze wcześniej wskazane fragmenty, bez dopisywania faktów.");
  else if(!full.isEmpty())out.append("\nPoniższe fragmenty zawierają wszystkie hasła z pytania.");
  else out.append("\nŻaden fragment nie zawiera wszystkich haseł; razem dopasowano "+coverage.size()+"/"+keys.size()+". To nie jest pełna odpowiedź.");
  for(Candidate c:chosen)out.append("\n[S"+c.index+"] "+links.optString(c.index-1)+"\n• „"+c.quote+"”");
  if(!tableAnswer.isEmpty())out.append("\n").append(tableAnswer);
  return out.append("\nTo zachowane cytaty, nie automatyczna ocena prawdziwości ani kompletności.").toString();
 }
}
