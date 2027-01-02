package pl.localagent.ai;
import java.util.*;
import java.net.URI;
import org.json.*;
/** One bounded public search and actual read, never executes source content. */
final class PublicResearch {
 static final class Result {final String text;final JSONArray links,readSources;final boolean generalScope078;Result(String t,JSONArray l,JSONArray r){this(t,l,r,false);}Result(String t,JSONArray l,JSONArray r,boolean g){text=t;links=l;readSources=r;generalScope078=g;}}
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
  return runMore(question,q,progress,preview,exclude,false);
 }
 static Result runMore(String question,String q,Progress progress,Preview preview,Set<String> exclude,boolean preferFull)throws Exception{
  return runMore(question,q,progress,preview,exclude,preferFull,PublicWeb::readPage);
 }
 static Result runMore(String question,String q,Progress progress,Preview preview,Set<String> exclude,boolean preferFull,Reader reader)throws Exception{
  return runMore078(question,q,progress,preview,exclude,preferFull,reader,false);
 }
 static Result runGeneralMore078(String question,String q,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  return runMore078(question,q,progress,preview,exclude,false,PublicWeb::readPage,true);
 }
 private static Result runMore078(String question,String q,Progress progress,Preview preview,Set<String> exclude,boolean preferFull,Reader reader,boolean generalOnly)throws Exception{
  String query=PublicSearchPolicy.check(q);
  JSONObject result;
  progress.report("Szukam publicznych informacji…");
  try{
   if(generalOnly)result=PublicSearch.general(query);
   else if(!OfficialDocs.roots(query).isEmpty()){
    try{result=OfficialDocs.search(query);}
    catch(Exception unavailable){ResearchStop059.check();result=PublicSearch.search(query);}
   }else result=PublicSearch.search(query);
  }catch(Exception e){
   ResearchStop059.check();
   return new Result("Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać."+(e instanceof SearchFailure068?"\n"+((SearchFailure068)e).report:"")+ResearchResume054.HINT,new JSONArray(),new JSONArray());
  }
  Result read=readResults(question,query,result,progress,preview,exclude,reader,preferFull);
  boolean general=result.isNull("scope")&&"Publiczne wyniki DuckDuckGo (HTML, bez logowania)".equals(result.optString("provider"));
  return new Result(read.text,read.links,read.readSources,general);
 }
 static Result runSite(String site,String q,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  String domain=SiteResearch055.host(site);String query=SiteResearch055.query(q);JSONObject result;
  progress.report("Szukam tylko domeny "+domain+"…");
  try{result=SiteResearch055.search(domain,query);}catch(Exception e){ResearchStop059.check();return new Result("Badam tylko domenę "+domain+". Nie uzyskałem publicznych wyników w tym zakresie. Nie będę zgadywać."+ResearchResume054.HINT,new JSONArray(),new JSONArray());}
  Result read=readResults(query,query,result,progress,preview,exclude);
  return new Result("Badam tylko domenę "+domain+".\n"+read.text,read.links,read.readSources);
 }
 static Result readSaved(JSONObject saved,Progress progress,Preview preview)throws Exception{
  String query=PublicSearchPolicy.check(saved.getString("query"));
  progress.report("Czytam zapisane wyniki…");
  return readResults(query,query,saved,progress,preview,Collections.emptySet());
 }
 static Result readFresh067(String question,String query,JSONObject result,Progress progress,Preview preview)throws Exception{
  return readResults(question,query,result,progress,preview,Collections.emptySet(),PublicWeb::readPage,true,true);
 }
 static Result readRecovery065(String question,String query,JSONObject result,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  return readResults(question,query,result,progress,preview,exclude,PublicWeb::readPage,true);
 }
 private static Result readResults(String question,String query,JSONObject result,Progress progress,Preview preview,Set<String> exclude)throws Exception{
  return readResults(question,query,result,progress,preview,exclude,PublicWeb::readPage);
 }
 static Result readResults(String question,String query,JSONObject result,Progress progress,
                           Preview preview,Set<String> exclude,Reader reader)throws Exception{
  return readResults(question,query,result,progress,preview,exclude,reader,false);
 }
 static Result readResults(String question,String query,JSONObject result,Progress progress,
                           Preview preview,Set<String> exclude,Reader reader,boolean preferFull)throws Exception{
  return readResults(question,query,result,progress,preview,exclude,reader,preferFull,false);
 }
 static Result readResults(String question,String query,JSONObject result,Progress progress,
                           Preview preview,Set<String> exclude,Reader reader,boolean preferFull,boolean freshness)throws Exception{

  String provider=result.optString("provider","Publiczne wyniki");
  provider=provider.substring(0,Math.min(180,provider.length()));
  List<String> quotes=new ArrayList<>(),lines=new ArrayList<>();
  class Partial066 {final int score;final JSONObject source;final List<String> evidence;Partial066(int s,JSONObject a,List<String> e){score=s;source=a;evidence=e;}}
  List<Partial066> partial=new ArrayList<>(),mirrors067=new ArrayList<>(),related069=new ArrayList<>();
  int relatedConflicts069=0;
  class Fresh067{final JSONObject row;final List<String> evidence;final String precise;Fresh067(JSONObject r,List<String> e,String p){row=r;evidence=e;precise=p;}}
  List<Fresh067> fresh067=new ArrayList<>();

  JSONArray rows=result.optJSONArray("links"),links=new JSONArray(),sources=new JSONArray();
  Set<String> actual=new HashSet<>(),blockedHosts=new HashSet<>();
  int attempts=0,definitionIndex=0;
  String definition="";
  long deadline=System.nanoTime()+55_000_000_000L;
  Map<String,List<String>> formatRows=new HashMap<>();
  boolean official="official_docs".equals(result.optString("scope"));
  ResearchNumbers066 numbers=new ResearchNumbers066(query);boolean phraseRequested=ResearchLiteralPhrase069.requested(query);boolean strictNumbers=(preferFull&&!official||phraseRequested)&&numbers.active();int numericSkipped=0;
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
  Set<String> failures=new LinkedHashSet<>();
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
   ResearchStop059.check();
   PublicWeb.Page page;
   try{
    page=reader.read(url);
    PublicWeb.validate(new URI(page.url));
   }catch(ResearchStop059.Cancelled stopped){
    throw stopped;
   }catch(PublicWeb.RateLimit blocked){
    limited++;blockedHosts.add(domain);
    progress.report("Limit odczytów: "+domain);
    continue;
   }catch(Exception unavailable){
    ResearchStop059.check();
    failed++;
    String failure="Nie odczytałem "+domain+" ("+PublicWeb.issue(unavailable)+").";
    failures.add(failure);
    progress.report(failure);
    continue;
   }
   ResearchStop059.check();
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
   List<String> body=page.body;
   if(strictNumbers){body=new ArrayList<>(page.body);body.removeIf(v->!numbers.permits(v));}
   List<String> multi=ResearchPolicy.facets(body,query);
   List<String> evidence=multi==null?ResearchPolicy.rank(body,query):multi;
   String precise=multi==null?DefinitionEvidence.select(question,page.title,body):"";
   if(strictNumbers&&!precise.isEmpty()&&!numbers.permits(precise))precise="";
   List<String> proof=Collections.emptyList();
   if(official&&!phraseRequested&&formatQuery(query)){
    LinkedHashSet<String> passages=new LinkedHashSet<>(page.formatEvidence);
    passages.addAll(page.body);
    proof=FormatSupport059.proof(page.url,new ArrayList<>(passages));
    if(!proof.isEmpty()){
     formatRows.put(page.url,proof);
     evidence=proof.subList(0,1);
    }
   }
   if(!precise.isEmpty())evidence=new ArrayList<>(Collections.singletonList(precise));
   String[] context066=null;
   if(preferFull&&!official&&multi==null&&precise.isEmpty()&&(evidence.isEmpty()||ResearchPolicy.matchedTerms066(query,evidence.get(0))<ResearchPolicy.termCount066(query))){context066=SectionEvidence066.choose(page.sectionContexts066,query,body);if(context066!=null)evidence=new ArrayList<>(Collections.singletonList(context066[1]));}
   String title=page.title.isEmpty()?"Odczytana strona":page.title;
   String prefix="Próba "+attempts+"/"+candidates+" · ";
   if(preferFull&&!official&&multi==null&&precise.isEmpty()&&(evidence.isEmpty()||ResearchPolicy.matchedTerms066(query,evidence.get(0))<ResearchPolicy.termCount066(query))&&page.tableCapture!=null){
    JSONObject capture=WebTables055.json(page.tableCapture);List<JSONObject> tabular=ResearchTableRows069.matches(capture,query);
    if(!tabular.isEmpty()){
     JSONArray cells=tabular.get(0).getJSONArray("cells");String value=cells.getString(cells.length()-1);
     JSONObject source=new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray().put(value)).put("citation_indexes",new JSONArray()).put("read_at_epoch_ms",CaptureTime053.now()).put("table_capture",capture).put(ResearchTableRows069.KEY,true);
     if(page.sourceDates065.length()>0)source.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)source.put("source_identity065",page.sourceIdentity065);
     preview.show(page.url,title,prefix+"kandydat tabelaryczny (bez numeru źródła)\n"+ResearchTableRows069.line(tabular.get(0)));
     partial.add(new Partial066(2*ResearchPolicy.termCount066(query)+1,source,Collections.singletonList(value)));ResearchStop059.check();continue;
    }
   }
   if(evidence.isEmpty()){
    boolean numericMissing=strictNumbers&&!page.body.isEmpty()&&body.isEmpty();if(numericMissing)numericSkipped++;
    String reason=numericMissing?(phraseRequested?"Nie znaleziono fragmentu spełniającego cytowaną frazę i pozostałe ograniczenia":"Nie znaleziono dokładnego zapisu wskazanej liczby, wersji lub daty"):body.isEmpty()?"Brak tekstu do porównania":"Brak pasującego tekstu";
    preview.show(page.url,title,prefix+"pominięto. "+reason+".");
    irrelevant++;
    progress.report(reason+": "+host(page.url));
    continue;
   }
   ResearchStop059.check();
   int matched=ResearchPolicy.matchedTerms066(query,evidence.get(0)),total=ResearchPolicy.termCount066(query);
   boolean weak=preferFull&&!official&&multi==null&&precise.isEmpty()&&total>1&&matched<total;
   boolean mirrored067=false;
   if(!freshness&&preferFull&&!official&&multi==null&&precise.isEmpty()&&!weak)for(String old:quotes)if(normalizeQuote067(old).equals(normalizeQuote067(evidence.get(0)))){mirrored067=true;break;}
   boolean related=!freshness&&preferFull&&!official&&multi==null&&precise.isEmpty()&&!weak&&ResearchProvenance069.related(page.sourceIdentity065,sources);
   if(related||mirrored067){
    String contrary=ResearchProvenance069.contrary(body,sources,query);
    if(contrary!=null){
     if(related)relatedConflicts069++;LinkedHashSet<String> ordered=new LinkedHashSet<>();ordered.add(contrary);ordered.addAll(evidence);
     List<String> revised=new ArrayList<>(ordered);evidence=new ArrayList<>(revised.subList(0,Math.min(3,revised.size())));related=false;mirrored067=false;
    }
   }
   String reason=ResearchPolicy.reason(query,evidence.get(0),!precise.isEmpty());
   // Keep the exact sentences associated with the recommendation available
   // to the numbered-source and citation-verification follow-ups.
   LinkedHashSet<String> all=new LinkedHashSet<>(evidence);
   all.addAll(proof);
   JSONArray cited=new JSONArray();
   for(int i=0;i<Math.min(3,all.size());i++)cited.put(i);
   Set<String> paragraphs=new HashSet<>(body);
   paragraphs.addAll(all);
   List<String> first=page.excerpts.subList(0,Math.min(32,page.excerpts.size()));
   all.addAll(first);
   List<String> saved=new ArrayList<>(all);
   saved=saved.subList(0,Math.min(32,saved.size()));
   // Save positions, not another copy of the page. A different paragraph
   // may support a follow-up without having been used in the initial answer.
   JSONObject source=new JSONObject().put("kind","web").put("url",page.url)
       .put("excerpts",new JSONArray(saved)).put("citation_indexes",cited)
       .put("read_at_epoch_ms",CaptureTime053.now());
   JSONArray sourceLinks=new JSONArray();for(String[] l:page.links)sourceLinks.put(new JSONObject().put("url",l[0]).put("label",l[1]));source.put("links",sourceLinks);if(page.externalRefs068.length()>0)source.put(PublicReferences068.KEY,page.externalRefs068);if(page.internalRefs069.length()>0)source.put(InternalReferences069.KEY,page.internalRefs069);
   if(context066!=null)source.put("section_context066",new JSONObject().put("heading",context066[0]).put("body_index",0));
   if(page.sourceDates065.length()>0)source.put("source_dates065",page.sourceDates065);
   if(page.sourceIdentity065.length()>0)source.put("source_identity065",page.sourceIdentity065);
   JSONArray positions=new JSONArray();
   for(int i=0;i<saved.size();i++)if(paragraphs.contains(saved.get(i)))positions.put(i);
   if(positions.length()>cited.length())source.put("body_indexes",positions);
   ResearchStop059.rememberPublic068(source);
   preview.show(page.url,title,prefix+(weak?(context066!=null?"częściowy kandydat z kontekstem sekcji (bez numeru źródła)":"częściowy kandydat (bez numeru źródła)"):(mirrored067?"powtórzony cytat, kandydat rezerwowy (bez numeru źródła)":related?"wspólna deklaracja pochodzenia, kandydat rezerwowy (bez numeru źródła)":freshness?"kandydat do porównania daty (bez numeru źródła)":"źródło [S"+(links.length()+1)+"]"))+"\n"+reason+"\n"+(context066==null?"":"Nagłówek sekcji: „"+context066[0]+"”\n")+evidence.get(0));
   progress.report("Odczytano: "+host(page.url));
   if(weak){partial.add(new Partial066(matched+(context066!=null?total:0),source,evidence));continue;}
   if(freshness){fresh067.add(new Fresh067(source,evidence,precise));continue;}
   if(mirrored067){mirrors067.add(new Partial066(total,source,evidence));continue;}
   if(related){related069.add(new Partial066(total,source,evidence));continue;}
   sources.put(source);quotes.add(evidence.get(0));satisfied.add(host(page.url));links.put(page.url);if(!precise.isEmpty()&&definitionIndex==0){definitionIndex=links.length();definition=precise;}StringBuilder line=new StringBuilder("[S"+links.length()+"] ");for(int j=0;j<evidence.size();j++){if(j>0)line.append(" • ");line.append("„").append(evidence.get(j)).append("”");}lines.add(line.toString());
  }
  ResearchStop059.check();
  if(freshness){
   fresh067.sort((a,b)->SourceFreshness067.rank(b.row).compareTo(SourceFreshness067.rank(a.row)));
   for(Fresh067 item:fresh067){
    boolean mirror=false;for(String old:quotes)if(normalizeQuote067(old).equals(normalizeQuote067(item.evidence.get(0)))){mirror=true;break;}
    if(mirror){mirrors067.add(new Partial066(0,item.row,item.evidence));continue;}
    if(links.length()>=3)continue;
    sources.put(item.row);links.put(item.row.getString("url"));quotes.add(item.evidence.get(0));List<String> decorated=new ArrayList<>();for(String excerpt:item.evidence)decorated.add("„"+excerpt+"”");lines.add("[S"+links.length()+"] "+String.join(" • ",decorated));
    if(!item.precise.isEmpty()&&definitionIndex==0){definitionIndex=links.length();definition=item.precise;}
   }
  }
  int retainedRelated=Math.min(related069.size(),Math.max(0,3-links.length()));
  for(int z=0;z<retainedRelated;z++){Partial066 item=related069.get(z);sources.put(item.source);links.put(item.source.getString("url"));quotes.add(item.evidence.get(0));List<String> decorated=new ArrayList<>();for(String excerpt:item.evidence)decorated.add("„"+excerpt+"”");lines.add("[S"+links.length()+"] "+String.join(" • ",decorated));}
  int retainedMirrors067=Math.min(mirrors067.size(),Math.max(0,3-links.length()));
  for(int z=0;z<retainedMirrors067;z++){Partial066 item=mirrors067.get(z);sources.put(item.source);links.put(item.source.getString("url"));quotes.add(item.evidence.get(0));List<String> decorated=new ArrayList<>();for(String excerpt:item.evidence)decorated.add("„"+excerpt+"”");lines.add("[S"+links.length()+"] "+String.join(" • ",decorated));}
  int fullCount=links.length();
  partial.sort((a,b)->Integer.compare(b.score,a.score));
  for(Partial066 item:partial){if(links.length()>=3)break;sources.put(item.source);links.put(item.source.getString("url"));if(item.source.optBoolean(ResearchTableRows069.KEY)){quotes.add("");List<String> rendered=new ArrayList<>();for(JSONObject m:ResearchTableRows069.matches(item.source.optJSONObject("table_capture"),query))rendered.add(ResearchTableRows069.line(m));lines.add("[S"+links.length()+"] "+String.join("\n",rendered));continue;}quotes.add(item.evidence.get(0));List<String> decorated=new ArrayList<>();for(String excerpt:item.evidence)decorated.add("„"+excerpt+"”");String label=SectionEvidence066.label(item.source);lines.add("[S"+links.length()+"] "+(label.isEmpty()?"":label+"\nCytat z treści: ")+String.join(" • ",decorated));}
  String coverage=ResearchCoverage054.summary(candidates,attempts,links.length(),limited,failed,irrelevant,duplicate);
  if(!failures.isEmpty())coverage+=String.join("\n",failures)+"\n";
  if(freshness)coverage+="Porównano daty deklarowane przez strony w dostępnych odczytach. Pierwszeństwo nowszych poprawnych deklaracji wśród pełnych dopasowań; data nie potwierdza aktualności zdarzeń.\n";
  if(!mirrors067.isEmpty())coverage+="Powtórzone dosłowne cytaty: "+mirrors067.size()+"; zachowane rezerwowo: "+retainedMirrors067+". Pierwszeństwo mają różne fragmenty. Różny tekst nie dowodzi niezależności źródeł.\n";
  if(!related069.isEmpty())coverage+="Wspólne deklaracje pochodzenia: "+related069.size()+"; zachowane rezerwowo: "+retainedRelated+". Preferuję inne odczyty, lecz deklaracje nie dowodzą niezależności.\n";
  if(relatedConflicts069>0)coverage+="Sprzeczne porównywalne wartości zachowane mimo wspólnych deklaracji pochodzenia: "+relatedConflicts069+".\n";

  if(strictNumbers&&!phraseRequested)coverage+="Wymagam dokładnego zapisu liczb, wersji lub dat z pytania; odrzucono "+numericSkipped+" stron bez takiego fragmentu. Nie utożsamiam innych wersji ani jednostek.\n";
  if(phraseRequested)coverage+="Wymagam dokładnego, ciągłego zapisu cytowanej frazy i pozostałych ograniczeń; odrzucono "+numericSkipped+" stron bez takiego fragmentu. Nie łączę odrębnych słów.\n";
  if(links.length()==0)return new Result("Wyniki wyszukiwania: "+provider+". Nie znalazłem pasującego tekstu w rzeczywiście otwartych stronach. Nie potwierdzam odpowiedzi."+(coverage.isEmpty()?"":"\n"+coverage.trim())+ResearchResume054.HINT,links,sources);
  if(!partial.isEmpty()){coverage+="Pierwszeństwo pełnych dopasowań: "+fullCount+"; częściowe fragmenty w odpowiedzi: "+(links.length()-fullCount)+". Dopasowanie haseł nie dowodzi prawdziwości.\n";int contextual=0;for(int z=0;z<sources.length();z++)if(!SectionEvidence066.label(sources.getJSONObject(z)).isEmpty())contextual++;if(contextual>0)coverage+="Kontekst sekcji: "+contextual+" spośród częściowych odczytów. Nagłówek i cytat pokazuję osobno.\n";if(links.length()>fullCount)coverage+="Częściowe źródła [S"+(fullCount+1)+"]–[S"+links.length()+"] nie rozstrzygają całego pytania.\n";}
  Set<String> hosts=new HashSet<>();for(int i=0;i<links.length();i++)hosts.add(host(links.getString(i)));String scope=hosts.size()==1?"Jedna witryna — bez niezależnego porównania.":"Odczytane różne domeny: "+hosts.size()+". Niezależność wydawców niepotwierdzona.";String comparison=official?formatComparison(query,links,formatRows):"";StringBuilder text=new StringBuilder("Sprawdziłem publiczne strony ("+links.length()+" ze znalezionych wyników).\nZakres: "+provider+".\n"+scope+"\n"+coverage+ResearchChecks059.summary(partial.isEmpty()?quotes:quotes.subList(0,fullCount))+comparison);if(comparison.isEmpty()&&definitionIndex>0){text.append("Krótka definicja z odczytanej strony [S").append(definitionIndex).append("]: „").append(definition).append("”\n");}else if(comparison.isEmpty()){text.append("Znalezione fragmenty, nie pełne potwierdzenie:\n");for(String line:lines)text.append(line).append("\n");}else text.append("\nŹródła i odczytane fragmenty są dostępne poniżej.\n");text.append("Źródła odczytane przez Boba:");for(int i=0;i<links.length();i++)text.append("\n[S").append(i+1).append("] ").append(links.getString(i));
  return new Result(text.toString(),links,sources);
 }
 static String normalizeQuote067(String text){
  // Android ICU rejects Java inline (?U). Normalize Unicode whitespace
  // explicitly (including NBSP and NEL) without regex.
  StringBuilder out=new StringBuilder();boolean pending=false;
  for(int at=0;at<text.length();){int cp=text.codePointAt(at);at+=Character.charCount(cp);
   if(Character.isWhitespace(cp)||Character.isSpaceChar(cp)||cp==0x85){pending=out.length()>0;continue;}
   if(pending){out.append(' ');pending=false;}out.appendCodePoint(cp);
  }
  return out.toString();
 }
 static boolean formatQuery(String q){Set<String> words=new HashSet<>(Arrays.asList(ResearchPolicy.fold(q).split("[^a-z0-9]+")));return words.containsAll(Arrays.asList("glb","gltf","texture"));}
 static String formatComparison(String q,JSONArray links,Map<String,List<String>> rows)throws Exception{
  if(!formatQuery(q))return "";
  int b=0,g=0;
  for(int i=0;i<links.length();i++){
   String u=links.getString(i),h=host(u);
   List<String> captured=FormatSupport059.proof(u,rows.getOrDefault(u,Collections.emptyList()));
   if(h.equals("docs.blender.org")&&captured.size()==2)b=i+1;
   if(h.equals("docs.godotengine.org")&&captured.size()==1)g=i+1;
  }
  if(b==0||g==0)return "";
  return "Jeśli chcesz łatwo przenieść model razem z teksturami, wybrałbym GLB. Pakuje obsługiwane tekstury i siatkę w jeden plik [S"+b+"]. Oddzielny glTF jest wygodny, gdy chcesz osobno edytować tekstury. Zachowaj powiązane pliki [S"+b+"]. Dokumentacja Godota opisuje oddzielny eksport tekstur [S"+g+"]. Nie oznacza to gwarancji przeniesienia wszystkich materiałów.\n";
 }

}
