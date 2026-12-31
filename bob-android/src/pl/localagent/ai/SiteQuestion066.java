package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Natural question about a bare public domain, root plus up to four same-origin reads. */
final class SiteQuestion066{
 static final String HOLD="Podaj jeden publiczny temat dotyczący witryny. Nie odczytuję kont ani prywatnych danych.";
 static final Pattern REQUEST=Pattern.compile("^(?:jaki jest|jaka jest|jakie sa|gdzie (?:jest|sa|znajde)|czy (?:jest|sa|znajde|mozna znalezc)|co (?:wiadomo|napisano) o)\\s+(.+?)\\s+(?:na|w)\\s+(?:(?:stronie|witrynie|portalu|serwisie)\\s+)?([a-z0-9.-]+)[?!. ]*$");
 static String[] request(String text){
  if(text==null||text.length()>200)return null;Matcher m=REQUEST.matcher(ResearchPolicy.fold(text));if(!m.matches())return null;
  String q=m.group(1),domain=m.group(2).replaceFirst("[.]+$","");
  if(!PublicWeb.validHost(domain))return null;
  if(PublicWeb.domains(text).size()!=1||Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|mam|konto\\w*|logow\\w*|hasl\\w*|prywatn\\w*|adres\\w*|pesel\\w*|token\\w*|dane|projekt\\w*|plik\\w*)\\b").matcher(q).find())return new String[0];
  try{
   PublicWeb.validate(new URI("https://"+domain));if(!q.matches("[a-z0-9 .()+_-]+"))return new String[0];q=PublicSearchPolicy.check(q);
   Set<String> keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return new String[0];return new String[]{domain,q};
  }catch(Exception e){return new String[0];}
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{return run(spec,progress,preview,4);}
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview,int maxSub)throws Exception{
  if(spec.length==0)return new ResearchPair062.Result(HOLD,null);
  String domain=spec[0],q=spec[1];ResearchStop059.check();progress.report("Otwieram stronę główną: "+domain);
  PublicWeb.Page page;JSONObject a;
  try{
   page=PublicWeb.readPage("https://"+domain);ResearchStop059.check();
   if(PublicResearch.resourceKey(page.url)==null||!PublicResearch.host(page.url).equals(domain.replaceFirst("^www\\.","")))throw new IllegalArgumentException("Inna domena");
   JSONArray internal=new JSONArray();for(String[] l:page.links)internal.put(new JSONObject().put("url",l[0]).put("label",l[1]));a=new JSONObject().put("kind","web").put("url",page.url).put("links",internal);
  }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){return new ResearchPair062.Result("Nie udało mi się odczytać publicznej strony "+domain+". Nie zgaduję odpowiedzi.",null);}
  Set<String> keys=PageEvidence.localKeys(q);List<String> body=new ArrayList<>(),hits=new ArrayList<>();
  for(String p:page.body)if(p.length()>=30&&p.length()<=350&&!p.equals(page.title))body.add(p);
  for(PageEvidence.Scored hit:PageEvidence.matches(body,keys,true))if(hit.found.equals(keys)&&hits.size()<2)hits.add(hit.text);
  JSONArray rows=new JSONArray(),links=new JSONArray();
  if(!hits.isEmpty()){
   JSONArray indexes=new JSONArray();for(int i=0;i<hits.size();i++)indexes.put(i);
   JSONObject row=new JSONObject().put("kind","web").put("url",page.url).put("read_at_epoch_ms",CaptureTime053.now()).put("excerpts",new JSONArray(hits)).put("citation_indexes",indexes);
   if(page.sourceDates065.length()>0)row.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)row.put("source_identity065",page.sourceIdentity065);
   rows.put(row);links.put(page.url);
  }
  preview.show(page.url,page.title.isEmpty()?"Strona główna":page.title,"Odczyt strony głównej. "+(hits.isEmpty()?"Brak tekstu zawierającego wszystkie hasła.":hits.get(0)));
  ResearchPair062.Result extra=SiteExplore065.run(a,q,progress,preview,maxSub);ResearchStop059.check();
  if(extra.evidence!=null){JSONArray values=extra.evidence.optJSONArray("read_sources");if(values!=null)for(int i=0;i<values.length()&&rows.length()<3;i++){JSONObject row=values.getJSONObject(i);rows.put(row);links.put(row.getString("url"));}}
  StringBuilder out=new StringBuilder("Odczytałem stronę główną i sprawdziłem dostępne podstrony wyłącznie "+domain+".\n"+extra.text.split("\n",2)[0]);
  if(rows.length()==0)return new ResearchPair062.Result(out.append("\nNie potwierdziłem pasującego tekstu. To nie oznacza braku informacji w całej witrynie.").toString(),null);
  for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);out.append("\n[S"+(i+1)+"] ").append(row.getString("url"));JSONArray parts=row.getJSONArray("excerpts");for(int j=0;j<parts.length();j++)out.append("\n• „").append(parts.getString(j)).append("”");}
  out.append("\nTo zapisane fragmenty z jednej witryny; brak niezależnego porównania.");
  return new ResearchPair062.Result(out.toString(),new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_site",new URI(page.url).getHost()).put("site_question066",true));
 }
}
