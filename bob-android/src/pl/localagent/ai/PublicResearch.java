package pl.localagent.ai;
import java.util.*;
import java.net.URI;
import org.json.*;
/** One bounded public search and actual read, never executes source content. */
final class PublicResearch {
 static final class Result {final String text;final JSONArray links,readSources;Result(String t,JSONArray l,JSONArray r){text=t;links=l;readSources=r;}}
 interface Progress{void report(String message);}
 interface Preview{void show(String url,String title,String text);}
 interface Reader{PublicWeb.Page read(String address)throws Exception;}
 // Keep path case and the original source URLs. HTTPS defaults and host case
 // do not make a second independent page.
 static String resourceKey(String url){
  try{
   URI uri=new URI(url);
   String path=PublicWeb.validate(uri);
   return uri.getHost().toLowerCase(Locale.ROOT)+path;
  }catch(Exception invalid){return null;}
 }
 static String host(String url){try{return new URI(url).getHost().toLowerCase(Locale.ROOT).replaceFirst("^www\\.","");}catch(Exception e){return "";}}
 static List<JSONObject> ordered(JSONArray rows){List<JSONObject> first=new ArrayList<>(),repeat=new ArrayList<>();Set<String> hosts=new HashSet<>();if(rows!=null)for(int i=0;i<Math.min(5,rows.length());i++){JSONObject row=rows.optJSONObject(i);if(row==null)continue;String u=row.optString("url");try{PublicWeb.validate(new URI(u));}catch(Exception e){continue;}if(hosts.add(host(u)))first.add(row);else repeat.add(row);}first.addAll(repeat);return first;}
 static Result run(String q)throws Exception{return run(q,msg->{});}
 static Result run(String q,Progress progress)throws Exception{return run(q,progress,(u,t,b)->{});}
 static Result run(String q,Progress progress,Preview preview)throws Exception{return runQuestion(q,q,progress,preview);}
 static Result runQuestion(String question,String q,Progress progress,Preview preview)throws Exception{
  return runMore(question,q,progress,preview,Collections.emptySet());
 }
 static Result runMore(String question,String q,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  String query=PublicSearchPolicy.check(q);
  JSONObject result;
  progress.report("Szukam publicznych informacji…");
  try{if(!OfficialDocs.roots(query).isEmpty()){try{result=OfficialDocs.search(query);}catch(Exception unavailable){result=PublicSearch.search(query);}}else result=PublicSearch.search(query);}catch(Exception e){return new Result("Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać.",new JSONArray(),new JSONArray());}
  return readResults(question,query,result,progress,preview,exclude);
 }
 static Result runSite(String site,String q,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  String domain=SiteResearch055.host(site);String query=SiteResearch055.query(q);JSONObject result;
  progress.report("Szukam tylko domeny "+domain+"…");
  try{result=SiteResearch055.search(domain,query);}catch(Exception e){return new Result("Badam tylko domenę "+domain+". Nie uzyskałem publicznych wyników w tym zakresie. Nie będę zgadywać.",new JSONArray(),new JSONArray());}
  Result read=readResults(query,query,result,progress,preview,exclude);
  return new Result("Badam tylko domenę "+domain+".\n"+read.text,read.links,read.readSources);
 }
 static Result readSaved(JSONObject saved,Progress progress,Preview preview)throws Exception{
  String query=PublicSearchPolicy.check(saved.getString("query"));
  progress.report("Czytam zapisane wyniki…");
  return readResults(query,query,saved,progress,preview,Collections.emptySet());
 }
 private static Result readResults(String question,String query,JSONObject result,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  return readResults(question,query,result,progress,preview,exclude,PublicWeb::readPage);
 }
 static Result readResults(String question,String query,JSONObject result,Progress progress,
                           Preview preview,Set<String> exclude,Reader reader)throws Exception{
  String provider=result.optString("provider","Publiczne wyniki");
  provider=provider.substring(0,Math.min(180,provider.length()));
  List<String> quotes=new ArrayList<>(),lines=new ArrayList<>();
  JSONArray rows=result.optJSONArray("links"),links=new JSONArray(),sources=new JSONArray();
  Set<String> actual=new HashSet<>(),blockedHosts=new HashSet<>();
  int attempts=0,definitionIndex=0;
  String definition="";
  long deadline=System.nanoTime()+55_000_000_000L;
  Map<String,List<String>> formatRows=new HashMap<>();
  boolean official="official_docs".equals(result.optString("scope"));
  Set<String> wanted=new HashSet<>(),satisfied=new HashSet<>();
  String site=result.optString("site_host","");
  for(String previous:exclude){
   String key=resourceKey(previous);
   if(key!=null)actual.add(key);
  }
  Map<String,String> candidatesByKey=new LinkedHashMap<>();
  for(JSONObject row:ordered(rows)){
   String url=row.optString("url"),key=resourceKey(url);
   if(key==null || actual.contains(key) || candidatesByKey.containsKey(key))continue;
   if(!site.isEmpty()&&!SiteResearch055.matches(url,site))continue;
   candidatesByKey.put(key,url);
   if(official)wanted.add(host(url));
  }
  if(!actual.isEmpty()&&candidatesByKey.isEmpty())
   return new Result("Nie znalazłem nowych adresów w dostępnych wynikach. Nie pobierałem ponownie znanych stron.",links,sources);
  int candidates=candidatesByKey.size(),limited=0,failed=0,irrelevant=0,duplicate=0;
  for(Map.Entry<String,String> item:candidatesByKey.entrySet()){
   if(official&&!wanted.isEmpty()&&satisfied.containsAll(wanted))break;
   if(attempts>=5||sources.length()>=3||System.nanoTime()>=deadline)break;
   String url=item.getValue(),domain=host(url);
   if(blockedHosts.contains(domain))continue;
   if(actual.contains(item.getKey())){
    progress.report("Pomijam odczytany adres w "+domain);
    continue;
   }
   attempts++;
   progress.report("Otwieram: "+domain);
   PublicWeb.Page page;
   try{
    page=reader.read(url);
    PublicWeb.validate(new URI(page.url));
   }catch(PublicWeb.RateLimit blocked){
    limited++;blockedHosts.add(domain);
    progress.report("Limit odczytów: "+domain);
    continue;
   }catch(Exception ignored){
    failed++;
    progress.report("Nie udało się odczytać: "+domain);
    continue;
   }
   if(!host(page.url).equals(domain)||(!site.isEmpty()&&!SiteResearch055.matches(page.url,site))){
    failed++;
    progress.report("Pomijam stronę spoza zakresu badania.");
    continue;
   }
   if(!actual.add(resourceKey(page.url))){
    duplicate++;
    progress.report("Przekierowanie do odczytanej strony w "+host(page.url));
    continue;
   }
   List<String> evidence=ResearchPolicy.rank(page.body,query);
   String precise=DefinitionEvidence.select(question,page.title,page.body);
   if(!precise.isEmpty())evidence=new ArrayList<>(Collections.singletonList(precise));
   String title=page.title.isEmpty()?"Odczytana strona":page.title;
   String prefix="Próba "+attempts+"/"+candidates+" · ";
   if(evidence.isEmpty()){
    String reason=page.body.isEmpty()?"Brak tekstu do porównania":"Brak pasującego tekstu";
    preview.show(page.url,title,prefix+"pominięto. "+reason+".");
    irrelevant++;
    progress.report(reason+": "+host(page.url));
    continue;
   }
   String reason=ResearchPolicy.reason(query,evidence.get(0),!precise.isEmpty());
   preview.show(page.url,title,prefix+"źródło [S"+(links.length()+1)+"]\n"+reason+"\n"+evidence.get(0));
   List<String> saved=new ArrayList<>(page.excerpts.subList(0,Math.min(32,page.excerpts.size())));
   if(official&&formatQuery(query)){List<String> relevant=new ArrayList<>();LinkedHashSet<String> passages=new LinkedHashSet<>(page.formatEvidence);passages.addAll(page.body);for(String r:passages){String f=r.toLowerCase(Locale.ROOT);if(f.contains("texture")&&(f.contains(".glb")||f.contains(".gltf")||f.contains("separately"))&&relevant.size()<24)relevant.add(r);}formatRows.put(page.url,relevant);if(!relevant.isEmpty()){LinkedHashSet<String> combined=new LinkedHashSet<>(relevant);combined.addAll(saved);saved=new ArrayList<>(combined);saved=new ArrayList<>(saved.subList(0,Math.min(32,saved.size())));}}
   if(!saved.containsAll(evidence)){LinkedHashSet<String> set=new LinkedHashSet<>(evidence);set.addAll(page.excerpts.subList(0,Math.min(30,page.excerpts.size())));saved=new ArrayList<>(set);}
   sources.put(new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray(saved)).put("read_at_epoch_ms",CaptureTime053.now()));
   quotes.add(evidence.get(0));
   progress.report("Odczytano: "+host(page.url));satisfied.add(host(page.url));links.put(page.url);if(!precise.isEmpty()&&definitionIndex==0){definitionIndex=links.length();definition=precise;}StringBuilder line=new StringBuilder("[S"+links.length()+"] ");for(int j=0;j<evidence.size();j++){if(j>0)line.append(" • ");line.append("„").append(evidence.get(j)).append("”");}lines.add(line.toString());
  }
  String coverage=ResearchCoverage054.summary(candidates,attempts,links.length(),limited,failed,irrelevant,duplicate);
  if(links.length()==0)return new Result("Wyniki wyszukiwania: "+provider+". Nie znalazłem pasującego tekstu w rzeczywiście otwartych stronach. Nie potwierdzam odpowiedzi."+(coverage.isEmpty()?"":"\n"+coverage.trim()),links,sources);
  Set<String> hosts=new HashSet<>();for(int i=0;i<links.length();i++)hosts.add(host(links.getString(i)));String scope=hosts.size()==1?"Jedna witryna — bez niezależnego porównania.":"Odczytane różne domeny: "+hosts.size()+". Niezależność wydawców niepotwierdzona.";String comparison=official?formatComparison(query,links,formatRows):"";StringBuilder text=new StringBuilder("Sprawdziłem publiczne strony ("+links.length()+" ze znalezionych wyników).\nZakres: "+provider+".\n"+scope+"\n"+coverage+ResearchChecks059.summary(quotes)+comparison);if(comparison.isEmpty()&&definitionIndex>0){text.append("Krótka definicja z odczytanej strony [S").append(definitionIndex).append("]: „").append(definition).append("”\n");}else if(comparison.isEmpty()){text.append("Znalezione fragmenty, nie pełne potwierdzenie:\n");for(String line:lines)text.append(line).append("\n");}else text.append("\nŹródła i odczytane fragmenty są dostępne poniżej.\n");text.append("Źródła odczytane przez Boba:");for(int i=0;i<links.length();i++)text.append("\n[S").append(i+1).append("] ").append(links.getString(i));
  return new Result(text.toString(),links,sources);
 }
 static boolean formatQuery(String q){Set<String> words=new HashSet<>(Arrays.asList(ResearchPolicy.fold(q).split("[^a-z0-9]+")));return words.containsAll(Arrays.asList("glb","gltf","texture"));}
 static String formatComparison(String q,JSONArray links,Map<String,List<String>> rows)throws Exception{
  if(!formatQuery(q))return "";int b=0,g=0;boolean packed=false,separate=false,supported=false;
  for(int i=0;i<links.length();i++){String u=links.getString(i),h=host(u);List<String> captured=rows.getOrDefault(u,Collections.emptyList());if(h.equals("docs.blender.org")){boolean bp=false,bs=false;for(String r:captured){String x=r.toLowerCase(Locale.ROOT);if(x.contains(".glb")&&x.contains("single")&&x.contains("texture")&&x.contains("file"))bp=true;if(x.contains(".gltf")&&x.contains(".bin")&&x.contains("texture"))bs=true;}if(bp&&bs){b=i+1;packed=true;separate=true;}}else if(h.equals("docs.godotengine.org")){for(String r:captured){String x=r.toLowerCase(Locale.ROOT);if(x.contains("gltf")&&x.contains("texture")&&x.contains("separately")){g=i+1;supported=true;}}}}
  if(!(b>0&&g>0&&packed&&separate&&supported))return "";
  return "Jeśli chcesz łatwo przenieść model razem z teksturami, wybrałbym GLB. Pakuje obsługiwane tekstury i siatkę w jeden plik [S"+b+"]. Oddzielny glTF jest wygodny, gdy chcesz osobno edytować tekstury; wymaga zachowania plików obok siebie [S"+b+"]. Godot obsługuje eksport tekstur wraz z modelem i osobno [S"+g+"]. Nie oznacza to gwarancji przeniesienia wszystkich materiałów.\n";
 }

}
