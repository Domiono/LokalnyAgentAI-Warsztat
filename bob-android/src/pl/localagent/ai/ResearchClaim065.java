package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** General explicit public claim verification, retaining complete short source sentences. */
final class ResearchClaim065{
 static final String HOLD="Podaj jedno krótkie publiczne stwierdzenie, np. „Sprawdź w internecie, czy Silnik Alfa obsługuje format XYZ”. Nie wysyłam prywatnego kontekstu.";
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:mi\\s+)?(?:w internecie|w sieci)[, :]+czy\\s+");
 static final Set<String> VERBS=new HashSet<>(Arrays.asList("dziala","obsluguje","wspiera","zawiera","ma","jest","dopuszcza","oferuje"));
 static final Set<String> QUALIFIERS=new HashSet<>(Arrays.asList("nie","lub","albo","oraz","jesli","jezeli","gdy","tylko","moze","czasami","prawdopodobnie","raczej","podobno","wedlug","nigdy","zawsze"));
 static final Pattern PRIVATE=Pattern.compile("\\b(?:bob|lokalnyagentai|projekt\\w*|plik\\w*|konto\\w*|adres\\w*|telefon\\w*|moj\\w*|twoj\\w*|nasz\\w*|prywatn\\w*|mnie|mam|hasl\\w*|dane|pesel|token)\\b");
 static String[] request(String text){
  if(text==null)return null;Matcher m=PREFIX.matcher(text.trim());if(!m.find())return null;if(text.length()>180)return new String[0];
  String claim=text.trim().substring(m.end()).replaceAll("[ .!?]+$","").replaceAll("\\s+"," "),plain=ResearchPolicy.fold(claim);
  if(!plain.matches("[a-z0-9][a-z0-9 -]{8,130}")||PRIVATE.matcher(plain).find()||ResearchRefine061.safe(claim)==null)return new String[0];
  String[] words=plain.split(" ");int found=-1;if(words.length<4||words.length>12)return new String[0];
  for(int i=0;i<words.length;i++){if(QUALIFIERS.contains(words[i]))return new String[0];if(VERBS.contains(words[i])){if(found>=0)return new String[0];found=i;}}
  if(found<1||found>=words.length-1)return new String[0];return new String[]{claim,Integer.toString(found)};
 }
 static String classify(String body,String claim,int idx){
  if(body==null||body.length()<12||body.length()>350)return null;
  String line=ResearchPolicy.fold(body);if(line.endsWith("..."))return null;line=line.replaceFirst("[.]$","").trim();
  if(!line.matches("[a-z0-9 -]+"))return null;
  List<String> words=new ArrayList<>(Arrays.asList(ResearchPolicy.fold(claim).split(" ")));
  if(line.equals(String.join(" ",words)))return "yes";words.add(idx,"nie");return line.equals(String.join(" ",words))?"no":null;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2)return new ResearchPair062.Result(HOLD,null);
  String claim=spec[0];int idx=Integer.parseInt(spec[1]);List<String> words=new ArrayList<>(Arrays.asList(claim.split(" ")));words.remove(idx);String[] queries={claim,String.join(" ",words)};
  Set<String> seen=new LinkedHashSet<>(),hosts=new HashSet<>(),polarities=new HashSet<>(),keys=PageEvidence.localKeys(claim);
  JSONArray links=new JSONArray(),rows=new JSONArray();List<JSONObject> weak067=new ArrayList<>();StringBuilder out=new StringBuilder("Sprawdzam publiczne stwierdzenie: "+claim+". Nie rozstrzygam na podstawie samych wyników wyszukiwarki.");
  for(int n=0;n<queries.length&&hosts.size()<2;n++){
   String q=queries[n];ResearchStop059.check();if(ResearchRefine061.safe(q)==null)continue;progress.report(n==0?"Szukam pełnych deklaracji.":"Szukam po temacie i przedmiocie stwierdzenia.");
   PublicResearch.Result r=PublicResearch.runMore(claim,q,progress,(u,t,b)->preview.show(u,t,b.replace("źródło [S","odczyt [R")),seen);
   for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
    ResearchStop059.check();String url=r.links.optString(j);if(PublicResearch.resourceKey(url)==null||seen.contains(url))continue;
    JSONObject row=r.readSources.optJSONObject(j);if(row==null||!url.equals(row.optString("url")))continue;seen.add(url);
    String host=PublicResearch.host(url);if(hosts.contains(host))continue;
    List<String> passages=ResearchAudit059.passages(row),chosen=new ArrayList<>();Map<String,String> direct=new LinkedHashMap<>();
    for(String v:passages){String polarity=ResearchConflicts066.polarity(v,claim,idx);if(polarity!=null)direct.put(polarity,v);}
    if(!direct.isEmpty())chosen.addAll(direct.values());
    else for(PageEvidence.Scored hit:PageEvidence.matches(passages,keys,true))if(hit.found.equals(keys)){chosen.add(hit.text);break;}
    if(chosen.isEmpty())continue;
    JSONArray indexes=new JSONArray();for(int k=0;k<chosen.size();k++)indexes.put(k);
    JSONObject saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",new JSONArray(chosen)).put("citation_indexes",indexes);
    if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));if(row.optJSONObject("source_dates065")!=null)saved.put("source_dates065",row.getJSONObject("source_dates065"));if(row.optJSONObject("source_identity065")!=null)saved.put("source_identity065",row.getJSONObject("source_identity065"));
    if(direct.isEmpty()){weak067.add(saved);continue;}
    links.put(url);rows.put(saved);hosts.add(host);polarities.addAll(direct.keySet());
    String label=direct.size()>1?"sprzeczne deklaracje w jednym odczycie":direct.containsKey("yes")?"dosłownie zgodne stwierdzenie":direct.containsKey("no")?"dosłownie przeciwne stwierdzenie":"pasujące słowa, bez rozstrzygnięcia";
    out.append("\n[S"+rows.length()+"] "+url+" — "+label);for(String v:chosen)out.append("\n• „"+v+"”");if(hosts.size()>=2)break;
   }
  }
  for(JSONObject saved:weak067){if(hosts.size()>=2)break;String url=saved.getString("url");if(!hosts.add(PublicResearch.host(url)))continue;links.put(url);rows.put(saved);out.append("\n[S"+rows.length()+"] "+url+" — pasujące słowa, bez rozstrzygnięcia");JSONArray chosen=saved.getJSONArray("excerpts");for(int i=0;i<chosen.length();i++)out.append("\n• „"+chosen.getString(i)+"”");}
  if(!weak067.isEmpty())out.append("\nPełne deklaracje mają pierwszeństwo przed fragmentami zawierającymi tylko pasujące słowa.");
  if(polarities.size()>1)out.append("\nOdczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.");
  else if(!polarities.isEmpty())out.append("\nZnalazłem dosłowną deklarację "+(polarities.contains("yes")?"zgodną":"przeciwną")+", ale nie jest to dowód prawdziwości ani kompletnej aktualności.");
  else out.append("\nNie znalazłem jednoznacznej dosłownej deklaracji. Nie zgaduję odpowiedzi tak/nie.");
  out.append(hosts.size()<2?"\nBrakuje drugiego pasującego odczytu z innej domeny.":"\nDwie odczytane domeny; niezależność wydawców niepotwierdzona.");
  JSONObject anchor=rows.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("research_claim065",true);
  return new ResearchPair062.Result(out.toString(),anchor);
 }
}
