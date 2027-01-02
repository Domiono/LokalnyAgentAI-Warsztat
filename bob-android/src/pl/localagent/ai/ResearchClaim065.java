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
 static final class Evidence069{
  final String host;final JSONObject row;final Set<String> status;
  Evidence069(String h,JSONObject r,Set<String> s){host=h;row=r;status=new LinkedHashSet<>(s);}
 }
 static String[] identity069(JSONObject row){
  JSONObject d=row.optJSONObject("source_identity065");String site=SourceIdentity065.single(d,"site_name"),canonical=SourceIdentity065.single(d,"canonical");
  return new String[]{site==null?null:ResearchPolicy.fold(site),canonical==null?null:PublicResearch.resourceKey(canonical)};
 }
 static boolean related069(JSONObject a,JSONObject b){
  String[] x=identity069(a),y=identity069(b);for(int i=0;i<2;i++)if(x[i]!=null&&x[i].equals(y[i]))return true;return false;
 }
 static Set<String> claimTexts078(JSONObject row){
  // Exact normalized body declarations, not snippets or site metadata.
  Set<String> result=new HashSet<>();JSONArray a=row.optJSONArray("excerpts");
  if(a!=null)for(int i=0;i<a.length();i++){Object v=a.opt(i);if(v instanceof String){String f=ResearchPolicy.fold((String)v);if(f.endsWith("."))f=f.substring(0,f.length()-1);result.add(f.trim());}}
  return result;
 }
 static boolean oldEnough078(List<Evidence069> direct){
  Set<String> polarity=new HashSet<>();for(Evidence069 e:direct)polarity.addAll(e.status);if(polarity.size()>1)return true;
  for(int i=0;i<direct.size();i++)for(int j=i+1;j<direct.size();j++)if(!direct.get(i).host.equals(direct.get(j).host)&&!related069(direct.get(i).row,direct.get(j).row))return true;
  return false;
 }
 static boolean enough069(List<Evidence069> direct){
  Set<String> polarity=new HashSet<>();for(Evidence069 e:direct)polarity.addAll(e.status);if(polarity.size()>1)return true;
  for(int i=0;i<direct.size();i++)for(int j=i+1;j<direct.size();j++)if(!direct.get(i).host.equals(direct.get(j).host)&&!related069(direct.get(i).row,direct.get(j).row)&&Collections.disjoint(claimTexts078(direct.get(i).row),claimTexts078(direct.get(j).row)))return true;
  return false;
 }
 static List<Evidence069> pick069(List<Evidence069> direct){
  if(direct.size()<=3)return new ArrayList<>(direct);
  List<Integer> chosen=new ArrayList<>();chosen.add(0);Set<String> polarity=new HashSet<>(direct.get(0).status);
  for(int i=1;i<direct.size();i++)if(!polarity.containsAll(direct.get(i).status)){chosen.add(i);polarity.addAll(direct.get(i).status);break;}
  for(int i=1;i<direct.size();i++){
   if(chosen.contains(i))continue;boolean distinct=true;Evidence069 e=direct.get(i);
   for(int j:chosen)if(e.host.equals(direct.get(j).host)||related069(e.row,direct.get(j).row))distinct=false;
   if(distinct){chosen.add(i);break;}
  }
  for(int i=0;i<direct.size()&&chosen.size()<3;i++)if(!chosen.contains(i))chosen.add(i);
  Collections.sort(chosen);List<Evidence069> out=new ArrayList<>();for(int j:chosen)out.add(direct.get(j));return out;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2)return new ResearchPair062.Result(HOLD,null);
  String claim=spec[0];int idx=Integer.parseInt(spec[1]);List<String> words=new ArrayList<>(Arrays.asList(claim.split(" ")));words.remove(idx);String[] queries={claim,String.join(" ",words)};
  Set<String> seen=new LinkedHashSet<>(),keys=PageEvidence.localKeys(claim);
  List<Evidence069> directRows=new ArrayList<>(),weak067=new ArrayList<>();StringBuilder out=new StringBuilder("Sprawdzam publiczne stwierdzenie: "+claim+". Nie rozstrzygam na podstawie samych wyników wyszukiwarki.");
  boolean firstGeneral=false;
  for(int n=0;n<queries.length&&!enough069(directRows);n++){
   String q=queries[n];ResearchStop059.check();if(ResearchRefine061.safe(q)==null)continue;progress.report(n==0?"Szukam pełnych deklaracji.":"Szukam po temacie i przedmiocie stwierdzenia.");
   boolean copyExtra=n==1&&oldEnough078(directRows);
   if(copyExtra&&!firstGeneral){out.append("\nPowtórzony tekst nie wystarcza do dodatkowego odczytu w potwierdzonym zakresie. Nie zmieniam źródła wyszukiwania.");break;}
   PublicResearch.Preview observed=(u,t,b)->preview.show(u,t,b.replace("źródło [S","odczyt [R"));
   PublicResearch.Result r=copyExtra?PublicResearch.runGeneralMore078(claim,q,progress,observed,seen):PublicResearch.runMore(claim,q,progress,observed,seen);
   if(n==0)firstGeneral=r.generalScope078;
   // Examine every bounded actual read before selecting the displayed set.
   for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
    ResearchStop059.check();String url=r.links.optString(j);if(PublicResearch.resourceKey(url)==null||seen.contains(url))continue;
    JSONObject row=r.readSources.optJSONObject(j);if(row==null||!url.equals(row.optString("url")))continue;seen.add(url);
    String host=PublicResearch.host(url);
    List<String> passages=ResearchAudit059.passages(row),chosen=new ArrayList<>();Map<String,String> direct=new LinkedHashMap<>();
    for(String v:passages){String polarity=ResearchConflicts066.polarity(v,claim,idx);if(polarity!=null)direct.put(polarity,v);}
    if(!direct.isEmpty())chosen.addAll(direct.values());
    else for(PageEvidence.Scored hit:PageEvidence.matches(passages,keys,true))if(hit.found.equals(keys)){chosen.add(hit.text);break;}
    if(chosen.isEmpty())continue;
    JSONArray indexes=new JSONArray();for(int k=0;k<chosen.size();k++)indexes.put(k);
    JSONObject saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",new JSONArray(chosen)).put("citation_indexes",indexes);
    if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));if(row.optJSONObject("source_dates065")!=null)saved.put("source_dates065",row.getJSONObject("source_dates065"));if(row.optJSONObject("source_identity065")!=null)saved.put("source_identity065",row.getJSONObject("source_identity065"));
    (direct.isEmpty()?weak067:directRows).add(new Evidence069(host,saved,direct.keySet()));
   }
   if(r.text.contains("Nie udało mi się uzyskać wyników")||(r.text.contains("Nieudane: limit")&&!r.text.contains("Nieudane: limit 0, błąd odczytu 0,"))){
    out.append("\nNie potwierdziłem dalszych odczytów w dostępnym zakresie. Nie ponawiam automatycznie.");break;
   }
  }
  List<Evidence069> selected=pick069(directRows);Set<String> hosts=new HashSet<>(),polarities=new HashSet<>();
  for(Evidence069 e:selected){hosts.add(e.host);polarities.addAll(e.status);}
  for(Evidence069 e:weak067){if(selected.size()>=3||hosts.size()>=2)break;if(hosts.add(e.host))selected.add(e);}
  JSONArray rows=new JSONArray(),links=new JSONArray();
  for(Evidence069 e:selected){
   JSONObject saved=e.row;String url=saved.getString("url");
   links.put(url);rows.put(saved);
   String label=e.status.size()>1?"sprzeczne deklaracje w jednym odczycie":e.status.contains("yes")?"dosłownie zgodne stwierdzenie":e.status.contains("no")?"dosłownie przeciwne stwierdzenie":"pasujące słowa, bez rozstrzygnięcia";
   out.append("\n[S"+rows.length()+"] "+url+" — "+label);JSONArray chosen=saved.getJSONArray("excerpts");for(int k=0;k<chosen.length();k++)out.append("\n• „"+chosen.getString(k)+"”");
  }
  for(int i=0;i<selected.size();i++)for(int j=i+1;j<selected.size();j++){
   Evidence069 a=selected.get(i),b=selected.get(j);
   if(related069(a.row,b.row))out.append("\nDeklarowane wspólne pochodzenie [S"+(i+1)+"] i [S"+(j+1)+"]. Nie liczę go jako niezależne potwierdzenie.");
   if(!a.status.isEmpty()&&!b.status.isEmpty()&&ResearchSynthesis068.overlap(ResearchAudit059.quoted(a.row),ResearchAudit059.quoted(b.row)))out.append("\nPowtórzony dosłowny tekst [S"+(i+1)+"] i [S"+(j+1)+"].");
  }
  if(!weak067.isEmpty())out.append("\nPełne deklaracje mają pierwszeństwo przed fragmentami zawierającymi tylko pasujące słowa.");
  if(polarities.size()>1)out.append("\nOdczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.");
  else if(!polarities.isEmpty())out.append("\nZnalazłem dosłowną deklarację "+(polarities.contains("yes")?"zgodną":"przeciwną")+", ale nie jest to dowód prawdziwości ani kompletnej aktualności.");
  else out.append("\nNie znalazłem jednoznacznej dosłownej deklaracji. Nie zgaduję odpowiedzi tak/nie.");
  out.append(hosts.size()<2?"\nBrakuje drugiego pasującego odczytu z innej domeny.":hosts.size()==2?"\nDwie odczytane domeny; niezależność wydawców niepotwierdzona.":"\n"+hosts.size()+" odczytane domeny; niezależność wydawców niepotwierdzona.");
  JSONObject anchor=rows.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("research_claim065",true);
  return new ResearchPair062.Result(out.toString(),anchor);
 }
}
