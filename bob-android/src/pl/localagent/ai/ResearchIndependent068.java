package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** User-requested observed public external references, not broad search or proof of independence. */
final class ResearchIndependent068{
 static final String HOLD="Najpierw wykonaj publiczny research z zachowanymi źródłami. Nie zgaduję niezależnych adresów.";
 static final String NO_LINKS="Nie znalazłem pasujących, bezpiecznych odnośników do innych domen w zachowanym tekście źródeł. Nie pobierałem nowych stron.";
 static boolean requested(String text){return text!=null&&ResearchPolicy.fold(text).matches("(?:(?:prosze|to|teraz) )?(?:poszukaj|szukaj|znajdz|sprawdz|wyszukaj) (?:innych )?niezaleznych zrodel[.!?]*");}
 static String[] identity(JSONObject row){JSONObject d=row.optJSONObject("source_identity065");String site=SourceIdentity065.single(d,"site_name"),canon=SourceIdentity065.single(d,"canonical");return new String[]{site==null?null:ResearchPolicy.fold(site),canon==null?null:PublicResearch.resourceKey(canon)};}
 static boolean related(String[] a,String[] b){for(int i=0;i<2;i++)if(a[i]!=null&&a[i].equals(b[i]))return true;return false;}
 static final class Candidate{final String url;final int source;Candidate(String u,int s){url=u;source=s;}}
 static List<Candidate> candidates(JSONObject a,String q){
  List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);Set<String> keys=PageEvidence.localKeys(q);List<Candidate> out=new ArrayList<>();
  if(rows.isEmpty()||rows.size()>7||keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return out;
  Set<String> hosts=new HashSet<>(),seen=new HashSet<>();for(ResearchAudit059.Source row:rows)hosts.add(row.host);
  for(int n=0;n<rows.size();n++){
   ResearchAudit059.Source row=rows.get(n);JSONArray links=row.row.optJSONArray(PublicReferences068.KEY);if(links==null)continue;
   for(int i=0;i<Math.min(8,links.length());i++){
    JSONObject c=links.optJSONObject(i);if(c==null||!(c.opt("label") instanceof String)||!(c.opt("context") instanceof String))continue;
    String u=c.optString("url"),label=c.optString("label"),context=c.optString("context");
    if(label.length()<3||label.length()>100||!row.parts.contains(context)||!context.contains(label)||!PublicReferences068.eligible(u,row.host))continue;
    String host=PublicResearch.host(u);if(hosts.contains(host)||seen.contains(host))continue;
    List<PageEvidence.Scored> hits=PageEvidence.matches(Collections.singletonList(context),keys,true);
    if(hits.isEmpty()||!hits.get(0).found.equals(keys))continue;
    seen.add(host);out.add(new Candidate(u,n+1));if(out.size()>=2)return out;
   }
  }return out;
 }
 static ResearchPair062.Result run(JSONObject a,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(a==null||!"research".equals(a.optString("kind"))||a.has("research_direct")||a.has("research_site")||a.has("compare_sites067"))return new ResearchPair062.Result(HOLD,a);
  String q=ResearchRefine061.safe(a.optString("research_query",null));if(q==null)return new ResearchPair062.Result(HOLD,a);
  List<Candidate> found=candidates(a,q);if(found.isEmpty())return new ResearchPair062.Result(NO_LINKS,a);
  JSONArray rows=new JSONArray(a.getJSONArray("read_sources").toString()),urls=new JSONArray(a.getJSONArray("sources").toString());int total=0;
  Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);
  StringBuilder out=new StringBuilder("Sprawdzam tylko widoczne odnośniki do innych domen z zachowanych publicznych źródeł. Nie wysyłam nowego hasła wyszukiwarce ani nie pobieram poprzednich stron.");
  for(Candidate c:found){
   ResearchStop059.check();progress.report("Sprawdzam publiczny odnośnik z odczytu S"+c.source+"…");
   try{
    PublicWeb.Page page=PublicWeb.readPage(c.url);ResearchStop059.check();
    if(!PublicResearch.resourceKey(c.url).equals(PublicResearch.resourceKey(page.url)))throw new java.io.IOException("Zmiana adresu");
    List<String> matches=new ArrayList<>();for(PageEvidence.Scored hit:PageEvidence.matches(page.body,keys,true))if(hit.found.equals(keys)&&nums.permits(hit.text)&&matches.size()<2)matches.add(hit.text);
    if(matches.isEmpty()){out.append("\nOdnośnik z [S").append(c.source).append("] nie dał pełnego pasującego tekstu.");continue;}
    LinkedHashSet<String> all=new LinkedHashSet<>(matches);all.addAll(page.body);List<String> body=new ArrayList<>(all);body=body.subList(0,Math.min(32,body.size()));
    JSONArray cited=new JSONArray(),indices=new JSONArray();for(int i=0;i<matches.size();i++)cited.put(i);for(int i=0;i<body.size();i++)indices.put(i);
    JSONObject fresh=new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray(body)).put("citation_indexes",cited).put("body_indexes",indices).put("read_at_epoch_ms",CaptureTime053.now());
    if(page.sourceDates065.length()>0)fresh.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)fresh.put("source_identity065",page.sourceIdentity065);if(page.externalRefs068.length()>0)fresh.put(PublicReferences068.KEY,page.externalRefs068);
    int i=rows.length()+1;String[] ident=identity(fresh);List<String> same=new ArrayList<>(),copies=new ArrayList<>();
    for(int j=0;j<rows.length();j++){JSONObject old=rows.getJSONObject(j);if(!Collections.disjoint(matches,ResearchAudit059.passages(old)))copies.add("[S"+(j+1)+"]");if(related(ident,identity(old)))same.add("[S"+(j+1)+"]");}
    preview.show(page.url,"Odczyt odnośnika z S"+c.source,"[S"+i+"] rzeczywisty pasujący tekst.\n"+matches.get(0));
    out.append("\n[S").append(i).append("] ").append(page.url).append(" — odnośnik z [S").append(c.source).append("]\n").append(CaptureTime053.label(fresh));
    for(String v:matches)out.append("\n• „").append(v).append("”");
    if(!copies.isEmpty())out.append("\nPowtórzony tekst ze źródeł ").append(String.join(", ",copies)).append(". Nie liczę go jako niezależne potwierdzenie.");
    if(!same.isEmpty())out.append("\nDeklarowane wspólne pochodzenie z ").append(String.join(", ",same)).append(".");
    if(copies.isEmpty()&&same.isEmpty())out.append("\nInna domena z pasującym tekstem; niezależność wydawcy niepotwierdzona.");
    rows.put(fresh);urls.put(page.url);total++;
   }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){out.append("\nNie potwierdziłem odczytu odnośnika z [S").append(c.source).append("].");}
  }
  if(total==0)return new ResearchPair062.Result(out.append("\nNie potwierdziłem dodatkowego źródła. Zachowuję wcześniejsze cytaty.").toString(),a);
  out.append("\nTo dodatkowe rzeczywiste odczyty, nie dowód prawdziwości ani niezależności źródeł.\nŹródła odczytane przez Boba:");
  for(int i=0;i<urls.length();i++)out.append("\n[S").append(i+1).append("] ").append(urls.getString(i));
  JSONObject kept=ResearchMore054.anchor(q,new PublicResearch.Result("",urls,rows),Collections.emptySet(),1).put("research_bundle",true);
  return new ResearchPair062.Result(out.toString(),kept);
 }
}
