package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Side-by-side saved exact evidence; no I/O beyond the already loaded anchor. */
final class ResearchCompare053 {
 static String request(String text){
  Matcher m=Pattern.compile("(?:porownaj|zestaw) (?:odczytane |zapisane )?zrodla(?: pod katem| w sprawie| na temat)?[: ]+(.{1,120})").matcher(NaturalChat.fold(text.trim()).replaceFirst("(?<![ .!?])[ .!?]+$",""));
  return m.matches()?m.group(1).trim():null;
 }
 static String result(JSONObject a,String q){
  String header="Porównanie zachowanych źródeł (bez nowego wyszukiwania):";
  if(a==null||!"research".equals(a.optString("kind")))return header+" Najpierw zadaj pytanie wymagające researchu.";
  Set<String> keys=PageEvidence.localKeys(q);
  if(keys.size()>PageEvidence.MAX_QUERY_TERMS)return header+" "+PageEvidence.SHORTEN;
  if(keys.isEmpty())return header+" Podaj konkretne hasło do porównania.";
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");if(links==null||rows==null)return header+" Nie ma potwierdzonych odczytów.";
  int valid=0;StringBuilder out=new StringBuilder(header);boolean legacy=false;
  for(int i=0;i<Math.min(a.optBoolean("research_bundle",false)?9:3,Math.min(links.length(),rows.length()));i++){
   JSONObject row=rows.optJSONObject(i);Object raw=links.opt(i);if(!(raw instanceof String)||row==null||!"web".equals(row.optString("kind"))||!raw.equals(row.optString("url")))continue;
   String url=(String)raw;JSONArray excerpts=row.optJSONArray("excerpts");if(excerpts==null)continue;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
   List<String> clean;
   if(row.has("citation_indexes")||row.has("body_indexes")){
    clean=ResearchAudit059.passages(row);
   }else{
    List<String> data=new ArrayList<>();
    for(int j=0;j<Math.min(128,excerpts.length());j++)if(excerpts.opt(j) instanceof String)data.add(excerpts.optString(j));
    clean=PageEvidence.snapshot(data);
    legacy|=!clean.isEmpty();
   }
   if(clean.isEmpty())continue;
   valid++;out.append("\n[S").append(i+1).append("] ").append(url).append("\n").append(CaptureTime053.label(row));int n=0;
   for(PageEvidence.Scored hit:PageEvidence.matches(clean,keys,true)){
    if(hit.found.size()!=keys.size())break;
    out.append("\n• „").append(hit.text).append("”");
    if(++n==2)break;
   }
   if(n==0)out.append("\n• Brak fragmentu zawierającego wszystkie hasła w zachowanym odczycie.");
  }
  if(valid==0)return header+" Nie ma potwierdzonych odczytów.";
  if(legacy)out.append("\nStarsze odczyty bez oznaczeń mogą zawierać także tytuły i opisy stron.");
  return out.append("\nTo zestawienie zapisanych cytatów, nie ocena prawdziwości ani dowód niezależności źródeł. Brak cytatu nie oznacza braku informacji na stronie.").toString();
 }
}
