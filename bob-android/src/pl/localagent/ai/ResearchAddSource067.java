package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** One new user-provided public URL compared to saved actual body with existing ordinals. */
final class ResearchAddSource067{
 static final String HOLD="Najpierw wykonaj publiczny research i podaj jeden nowy adres HTTPS oraz wspólny temat porównania.";
 static final String URL="https://[^\\s<>\\x22\\x27]+";
 static final String[] PATTERNS={"(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:te|poprzednie|odczytane|zapisane)\\s+(?:źródła|zrodla)\\s+z\\s+("+URL+")(?:\\s+(?:pod kątem|pod katem|w sprawie|na temat)\\s+(.+))?","(?iu)czy\\s+(?:ten artykuł|ten artykul|ta strona|to źródło|to zrodlo)\\s+("+URL+")\\s+(?:zgadza się|zgadza sie|jest zgodn[eya])\\s+z\\s+(?:tymi|poprzednimi|odczytanymi)\\s+(?:źródłami|zrodlami)(?:\\s+(?:pod kątem|pod katem|w sprawie|na temat)\\s+(.+))?[.!?]*"};
 static String[] request(String text){
  if(text==null||text.length()>350)return null;
  for(String p:PATTERNS){Matcher m=Pattern.compile(p).matcher(text.trim());if(!m.matches())continue;String u=m.group(1).replaceFirst("[!?.,]+$",""),q=m.group(2)==null?null:m.group(2).trim().replaceFirst("[ .!?]+$","");
   if(PublicResearch.resourceKey(u)==null||q!=null&&ResearchRefine061.safe(q)==null)return new String[0];return new String[]{u,q};}
  return null;
 }
 static List<String> relevant(List<String> rows,String q){
  Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);List<String> out=new ArrayList<>();
  for(PageEvidence.Scored hit:PageEvidence.matches(rows,keys,true))if(hit.found.equals(keys)&&nums.permits(hit.text)&&out.size()<2)out.add(hit.text);return out;
 }
 static ResearchPair062.Result run(JSONObject a,String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2||a==null||!"research".equals(a.optString("kind")))return new ResearchPair062.Result(HOLD,a);
  String url=spec[0],q=ResearchRefine061.safe(spec[1]!=null?spec[1]:a.optString("compare_topic067",a.optString("research_query",null)));
  List<SourceLinks053.Link> prior=SourceLinks053.verified(a);JSONArray rows=a.optJSONArray("read_sources");
  if(q==null||PageEvidence.localKeys(q).isEmpty()||PageEvidence.localKeys(q).size()>PageEvidence.MAX_QUERY_TERMS||rows==null||prior.isEmpty()||prior.size()!=rows.length()||prior.size()>8)return new ResearchPair062.Result(HOLD,a);
  String target=PublicResearch.resourceKey(url);
  for(SourceLinks053.Link l:prior)if(target.equals(PublicResearch.resourceKey(l.url)))return new ResearchPair062.Result("Ten adres już jest w zachowanych źródłach. Użyj odświeżenia, jeśli chcesz go odczytać ponownie.",a);
  List<List<String>> old=new ArrayList<>();boolean any=false;
  for(SourceLinks053.Link l:prior){List<String> part=relevant(ResearchAudit059.passages(rows.getJSONObject(l.number-1)),q);old.add(part);any|=!part.isEmpty();}
  if(!any)return new ResearchPair062.Result("W poprzednich odczytach nie ma fragmentu zawierającego cały podany temat. Podaj wspólne kryterium; nie zgaduję zgodności.",a);
  ResearchStop059.check();progress.report("Odczytuję tylko wskazane nowe źródło…");
  PublicWeb.Page page;JSONObject fresh;List<String> matches;
  try{
   page=PublicWeb.readPage(url);ResearchStop059.check();if(!target.equals(PublicResearch.resourceKey(page.url)))throw new java.io.IOException("Zmiana adresu");url=page.url;
   matches=relevant(page.body,q);if(matches.isEmpty())return new ResearchPair062.Result("Odczytałem nową stronę, ale nie znalazłem porównywalnego tekstu zawierającego cały temat. Zachowuję poprzednie źródła.",a);
   LinkedHashSet<String> all=new LinkedHashSet<>(matches);all.addAll(page.body);List<String> parts=new ArrayList<>(all);parts=parts.subList(0,Math.min(32,parts.size()));JSONArray cited=new JSONArray(),indexes=new JSONArray(),links=new JSONArray();
   for(int i=0;i<parts.size();i++){indexes.put(i);if(i<matches.size())cited.put(i);}
   for(String[] l:page.links)links.put(new JSONObject().put("url",l[0]).put("label",l[1]));
   fresh=new JSONObject().put("kind","web").put("url",url).put("host",new URI(url).getHost()).put("links",links).put("excerpts",new JSONArray(parts)).put("citation_indexes",cited).put("body_indexes",indexes).put("read_at_epoch_ms",CaptureTime053.now());
   if(page.sourceDates065.length()>0)fresh.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)fresh.put("source_identity065",page.sourceIdentity065);
  }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){return new ResearchPair062.Result("Nie potwierdziłem odczytu wskazanego adresu. Zachowuję poprzednie źródła; nie zgaduję zgodności.",a);}
  int n=rows.length()+1;preview.show(url,page.title.isEmpty()?"Nowe źródło":page.title,"Nowe źródło [S"+n+"] — rzeczywisty pasujący tekst.\n"+matches.get(0));
  StringBuilder out=new StringBuilder("Porównuję poprzednio odczytane źródła z jednym wskazanym nowym adresem. Nie pobierałem wcześniejszych stron ponownie.\nTemat: "+q);
  JSONArray resultRows=new JSONArray(rows.toString()),links=new JSONArray();
  for(int j=0;j<prior.size();j++){
   SourceLinks053.Link l=prior.get(j);links.put(l.url);out.append("\n[S"+l.number+"] "+l.url+"\n"+CaptureTime053.label(rows.getJSONObject(l.number-1)));
   List<String> parts=old.get(j);if(parts.isEmpty())out.append("\nBrak pasującego tekstu w zapisanym odczycie.");else{for(String v:parts)out.append("\n• „"+v+"”");out.append("\n").append(ResearchChecks059.pairSummary(l.number,parts,n,matches));}
  }
  out.append("\n[S"+n+"] "+url+" — nowy odczyt\n"+CaptureTime053.label(fresh));for(String v:matches)out.append("\n• „"+v+"”");out.append("\nTo literalne porównanie dostępnych fragmentów, nie dowód prawdziwości ani niezależności źródeł.");
  resultRows.put(fresh);links.put(url);return new ResearchPair062.Result(out.toString(),new JSONObject().put("kind","research").put("sources",links).put("read_sources",resultRows).put("research_bundle",true).put("compare_topic067",q));
 }
}
