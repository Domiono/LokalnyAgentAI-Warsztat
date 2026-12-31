package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Evidence-only synthesis from bounded indexed visible body, no additional I/O or model. */
final class ResearchSynthesis068 {
 static final String KEY="source_synthesis068";
 static final class Value{final int source;final String quote;final ResearchChecks059.Numeric068 num;Value(int s,String q,ResearchChecks059.Numeric068 n){source=s;quote=q;num=n;}}
 static final class Result{final JSONObject data;final Map<Integer,String> quotes;final String report;Result(JSONObject d,Map<Integer,String> q,String r){data=d;quotes=q;report=r;}}
 static String[] identity(JSONObject row){JSONObject m=row.optJSONObject("source_identity065");String c=SourceIdentity065.single(m,"canonical"),n=SourceIdentity065.single(m,"site_name");return new String[]{c==null?null:PublicResearch.resourceKey(c),n==null?null:ResearchPolicy.fold(n)};}
 static boolean related(String[] a,String[] b){for(int i=0;i<2;i++)if(a[i]!=null&&a[i].equals(b[i]))return true;return false;}
 static boolean overlap(List<String> a,List<String> b){for(String v:a)if(b.contains(v))return true;return false;}
 static List<Integer> ids(int a,int b){return Arrays.asList(a,b);}
 static JSONArray pairs(List<List<Integer>> p){JSONArray out=new JSONArray();for(List<Integer> pair:p)out.put(new JSONArray(pair));return out;}
 static String labelPair(List<List<Integer>> p){List<String> out=new ArrayList<>();for(List<Integer> pair:p)out.add("[S"+pair.get(0)+"] i [S"+pair.get(1)+"]");return String.join(", ",out);}
 static Result assess(JSONObject anchor,String q,boolean current,boolean cached)throws Exception{
  List<ResearchAudit059.Source> rows=ResearchAudit059.sources(anchor);
  Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);
  Map<Integer,List<String>> matches=new LinkedHashMap<>();Map<Integer,String> hosts=new LinkedHashMap<>();Map<Integer,String[]> identities=new LinkedHashMap<>();
  Map<List<String>,List<Value>> groups=new LinkedHashMap<>();
  if(rows.size()<=(anchor!=null&&Boolean.TRUE.equals(anchor.opt("research_bundle"))?9:3)&&!keys.isEmpty()&&keys.size()<=PageEvidence.MAX_QUERY_TERMS){
   for(int n=0;n<rows.size();n++){ResearchAudit059.Source row=rows.get(n);int i=n+1;List<String> full=new ArrayList<>();
    for(PageEvidence.Scored hit:PageEvidence.matches(row.parts,keys,true))if(hit.found.equals(keys)&&nums.permits(hit.text)&&!full.contains(hit.text)&&full.size()<3)full.add(hit.text);
    if(full.isEmpty())continue;matches.put(i,full);hosts.put(i,row.host);identities.put(i,identity(row.row));
    for(String v:full){ResearchChecks059.Numeric068 m=ResearchChecks059.numeric068(v);if(m!=null)groups.computeIfAbsent(m.key,k->new ArrayList<>()).add(new Value(i,v,m));}
   }
  }
  Value[] conflict=null,agree=null;
  for(List<Value> group:groups.values())for(int i=0;i<group.size();i++)for(int j=i+1;j<group.size();j++){
   Value a=group.get(i),b=group.get(j);int cmp=a.num.number.compareTo(b.num.number);
   if(cmp!=0&&conflict==null)conflict=new Value[]{a,b};
   else if(cmp==0&&a.source!=b.source&&!hosts.get(a.source).equals(hosts.get(b.source))&&!a.quote.equals(b.quote)&&agree==null)agree=new Value[]{a,b};
  }
  List<List<Integer>> repeated=new ArrayList<>(),declared=new ArrayList<>(),distinct=new ArrayList<>();
  for(int i:matches.keySet())for(int j:matches.keySet())if(j>i){
   boolean same=overlap(matches.get(i),matches.get(j)),shared=related(identities.get(i),identities.get(j));
   if(same)repeated.add(ids(i,j));if(shared)declared.add(ids(i,j));
   if(!hosts.get(i).equals(hosts.get(j))&&!same&&!shared)distinct.add(ids(i,j));
  }
  JSONArray proof=new JSONArray(),fullSources=new JSONArray();Map<Integer,String> quotes=new LinkedHashMap<>();
  for(Map.Entry<Integer,List<String>> entry:matches.entrySet()){int i=entry.getKey();List<String> v=entry.getValue();fullSources.put(i);quotes.put(i,v.get(0));proof.put(new JSONObject().put("source",i).put("body_digest",GoalContract068.digest(new JSONArray(v))).put("matched",v.size()));}
  ResearchCoverage068.Result coverage=ResearchCoverage068.assess(rows,q);
  String state=matches.isEmpty()?(coverage.contextual?"contextual":"unknown"):conflict!=null?"conflicting":new HashSet<>(hosts.values()).size()==1?"single":distinct.isEmpty()?"shared":agree!=null&&distinct.contains(ids(agree[0].source,agree[1].source))?"agreement":"diverse";
  String timing=cached?"cached_not_current":current?"current_unconfirmed":"fresh_capture_not_current_proof";
  JSONObject data=new JSONObject().put("state",state).put("time",timing).put("full_sources",fullSources).put("distinct_pairs",pairs(distinct)).put("repeated_pairs",pairs(repeated)).put("declared_related_pairs",pairs(declared)).put("proof",proof);
  if(coverage.data!=null)data.put("coverage",coverage.data);
  Value[] pair=conflict!=null?conflict:state.equals("agreement")?agree:null;
  if(pair!=null){JSONArray sources=new JSONArray(),values=new JSONArray(),digests=new JSONArray();for(Value x:pair){sources.put(x.source);values.put(x.num.label);digests.put(GoalContract068.digest(x.quote));}data.put("comparison",new JSONObject().put("sources",sources).put("values",values).put("quote_digests",digests));}
  String label;
  switch(state){
   case "contextual":label="Znalazłem pasujące fragmenty po uwzględnieniu powiązanego nagłówka sekcji. Sam akapit nie rozstrzyga całego pytania.";break;
   case "unknown":label="Nie odnalazłem pełnego dopasowania w odczytanych cytatach.";break;
   case "single":label="Pełne dopasowanie pochodzi z jednej domeny. Nie mam drugiego odczytu do porównania.";break;
   case "shared":label="Kilka domen, ale powtórzony tekst lub deklarowane wspólne pochodzenie. Nie liczę tego jako niezależne potwierdzenie.";break;
   case "diverse":label="Różne pasujące fragmenty z różnych domen; nie rozpoznałem porównywalnego stwierdzenia, więc nie rozstrzygam zgodności.";break;
   case "agreement":label="Dwie różne witryny podają tę samą wartość w tym samym dosłownym opisie. To zgodna deklaracja, niezależność wydawców niepotwierdzona.";break;
   default:label="Odczytane deklaracje zawierają różne wartości w tym samym dosłownym opisie. Nie rozstrzygam, która jest prawdziwa.";
  }
  ResearchTableRows069.Result tabular=ResearchTableRows069.report(anchor,q);
  if(tabular.proof.length()>0)data.put(ResearchTableRows069.KEY,tabular.proof);
  StringBuilder out=new StringBuilder("Ocena dostępnych dowodów: "+(tabular.proof.length()>0&&matches.isEmpty()?"Zachowałem dopasowane wiersze tabeli, a nie pełny cytat z akapitu.":label));
  if(!tabular.text.isEmpty())out.append("\n").append(tabular.text);
  if(!matches.isEmpty()){List<String> s=new ArrayList<>();for(int i:matches.keySet())s.add("[S"+i+"]");out.append("\nPełne dopasowania: "+String.join(", ",s)+".");}
  if(!coverage.report.isEmpty())out.append("\n").append(coverage.report);
  if(!repeated.isEmpty())out.append("\nPowtórzony tekst: "+labelPair(repeated)+".");
  if(!declared.isEmpty())out.append("\nSygnał wspólnego pochodzenia z deklaracji metadanych: "+labelPair(declared)+".");
  if(pair!=null)for(Value x:pair)out.append("\n[S"+x.source+"] "+x.num.label+": „"+x.quote+"”");
  out.append(cached?"\nTo zapisany odczyt, nie sprawdzenie bieżącego stanu.":current?"\nOdczyt przeprowadzono teraz, ale nie potwierdza to stanu aktualnego.":"\nCzas odczytu nie potwierdza aktualności ani prawdziwości treści.");
  return new Result(data,quotes,out.toString());
 }
 static String attach(String answer,Result r,boolean current,boolean cached){
  if("single".equals(r.data.optString("state"))&&!current&&!cached&&!r.report.contains("Dopasowanie z kontekstem sekcji"))return answer;
  String marker="\nŹródła odczytane przez Boba:";int at=answer.indexOf(marker);
  return at<0?answer+"\n\n"+r.report:answer.substring(0,at)+"\n\n"+r.report+answer.substring(at);
 }
}
