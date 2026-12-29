package pl.localagent.ai;
import java.util.*;
import java.net.URI;
import org.json.*;
/** One bounded public search and actual read, never executes source content. */
final class PublicResearch {
 static final class Result {final String text;final JSONArray links,readSources;Result(String t,JSONArray l,JSONArray r){text=t;links=l;readSources=r;}}
 interface Progress{void report(String message);}
 static String host(String url){try{return new URI(url).getHost().replaceFirst("^www\\.","");}catch(Exception e){return "";}}
 static List<JSONObject> ordered(JSONArray rows){List<JSONObject> first=new ArrayList<>(),repeat=new ArrayList<>();Set<String> hosts=new HashSet<>();if(rows!=null)for(int i=0;i<Math.min(5,rows.length());i++){JSONObject row=rows.optJSONObject(i);if(row==null)continue;String u=row.optString("url");try{PublicWeb.validate(new URI(u));}catch(Exception e){continue;}if(hosts.add(host(u)))first.add(row);else repeat.add(row);}first.addAll(repeat);return first;}
 static Result run(String q)throws Exception{return run(q,msg->{});}
 static Result run(String q,Progress progress)throws Exception{
  String query=PublicSearchPolicy.check(q);
  JSONObject result;
  progress.report("Szukam publicznych informacji…");
  try{result=PublicSearch.search(query);}catch(Exception e){return new Result("Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać.",new JSONArray(),new JSONArray());}
  String provider=result.optString("provider","Publiczne wyniki");provider=provider.substring(0,Math.min(180,provider.length()));
  JSONArray rows=result.optJSONArray("links"),links=new JSONArray(),sources=new JSONArray();List<String> lines=new ArrayList<>();Set<String> seen=new HashSet<>(),actual=new HashSet<>();int attempts=0;long deadline=System.nanoTime()+55_000_000_000L;
  for(JSONObject row:ordered(rows)){
   if(attempts>=3||System.nanoTime()>=deadline)break;String url=row.optString("url");try{PublicWeb.validate(new URI(url));}catch(Exception ignored){continue;}if(!seen.add(url))continue;attempts++;progress.report("Otwieram: "+host(url));
   PublicWeb.Page page;try{page=PublicWeb.readPage(url);PublicWeb.validate(new URI(page.url));}catch(Exception ignored){progress.report("Nie udało się odczytać: "+host(url));continue;}
   if(!actual.add(page.url))continue;List<String> evidence=ResearchPolicy.rank(page.excerpts,query);if(evidence.isEmpty()){progress.report("Brak pasującego tekstu: "+host(page.url));continue;}
   List<String> saved=new ArrayList<>(page.excerpts.subList(0,Math.min(32,page.excerpts.size())));
   if(!saved.containsAll(evidence)){LinkedHashSet<String> set=new LinkedHashSet<>(evidence);set.addAll(page.excerpts.subList(0,Math.min(30,page.excerpts.size())));saved=new ArrayList<>(set);}
   sources.put(new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray(saved)));
   progress.report("Odczytano: "+host(page.url));links.put(page.url);StringBuilder line=new StringBuilder("[S"+links.length()+"] ");for(int j=0;j<evidence.size();j++){if(j>0)line.append(" • ");line.append("„").append(evidence.get(j)).append("”");}lines.add(line.toString());
  }
  if(links.length()==0)return new Result("Wyniki wyszukiwania: "+provider+". Nie znalazłem pasującego tekstu w rzeczywiście otwartych stronach. Nie potwierdzam odpowiedzi.",links,sources);
  Set<String> hosts=new HashSet<>();for(int i=0;i<links.length();i++)hosts.add(host(links.getString(i)));String scope=hosts.size()==1?"Jedna witryna — bez niezależnego porównania.":"Odczytane różne domeny: "+hosts.size()+". Niezależność wydawców niepotwierdzona.";StringBuilder text=new StringBuilder("Sprawdziłem publiczne strony ("+links.length()+" ze znalezionych wyników).\nZakres: "+provider+".\n"+scope+"\nZnalezione fragmenty, nie pełne potwierdzenie:\n");for(String line:lines)text.append(line).append("\n");text.append("Źródła odczytane przez Boba:");for(int i=0;i<links.length();i++)text.append("\n[S").append(i+1).append("] ").append(links.getString(i));
  return new Result(text.toString(),links,sources);
 }
}
