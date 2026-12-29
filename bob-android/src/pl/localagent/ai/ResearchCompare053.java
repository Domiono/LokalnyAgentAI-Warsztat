package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Side-by-side saved exact evidence; no I/O beyond the already loaded anchor. */
final class ResearchCompare053 {
 static final Set<String> STOP=new HashSet<>(Arrays.asList("co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj"));
 static String request(String text){
  Matcher m=Pattern.compile("(?:porownaj|zestaw) (?:odczytane |zapisane )?zrodla(?: pod katem| w sprawie| na temat)?[: ]+(.{1,120})").matcher(NaturalChat.fold(text.trim()).replaceFirst("[ .!?]+$",""));
  return m.matches()?m.group(1).trim():null;
 }
 static String result(JSONObject a,String q){
  String header="Porównanie zachowanych źródeł (bez nowego wyszukiwania):";
  if(a==null||!"research".equals(a.optString("kind")))return header+" Najpierw zadaj pytanie wymagające researchu.";
  Set<String> keys=new LinkedHashSet<>();for(String k:NaturalChat.fold(q).split("[^a-z0-9]+")){if(k.length()>=2&&!STOP.contains(k))keys.add(k);if(keys.size()>=8)break;}
  if(keys.isEmpty())return header+" Podaj konkretne hasło do porównania.";
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");if(links==null||rows==null)return header+" Nie ma potwierdzonych odczytów.";
  int valid=0;StringBuilder out=new StringBuilder(header);
  for(int i=0;i<Math.min(a.optBoolean("research_bundle",false)?9:3,Math.min(links.length(),rows.length()));i++){
   JSONObject row=rows.optJSONObject(i);Object raw=links.opt(i);if(!(raw instanceof String)||row==null||!"web".equals(row.optString("kind"))||!raw.equals(row.optString("url")))continue;
   String url=(String)raw;JSONArray excerpts=row.optJSONArray("excerpts");if(excerpts==null)continue;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
   List<String> data=new ArrayList<>();for(int j=0;j<Math.min(128,excerpts.length());j++)if(excerpts.opt(j) instanceof String)data.add(excerpts.optString(j));List<String> clean=PageEvidence.snapshot(data);if(clean.isEmpty())continue;
   valid++;out.append("\n[S").append(i+1).append("] ").append(url).append("\n").append(CaptureTime053.label(row));int n=0;
   for(String excerpt:clean){Set<String> words=new HashSet<>(Arrays.asList(NaturalChat.fold(excerpt).split("[^a-z0-9]+")));boolean all=true;for(String k:keys){boolean matched=words.contains(k);if(!matched&&k.length()>=5)for(String w:words)if(w.startsWith(k.substring(0,5))){matched=true;break;}if(!matched){all=false;break;}}if(all){out.append("\n• „").append(excerpt).append("”");if(++n==2)break;}}
   if(n==0)out.append("\n• Brak fragmentu zawierającego wszystkie hasła w zachowanym odczycie.");
  }
  if(valid==0)return header+" Nie ma potwierdzonych odczytów.";
  return out.append("\nTo zestawienie zapisanych cytatów, nie ocena prawdziwości ani dowód niezależności źródeł. Brak cytatu nie oznacza braku informacji na stronie.").toString();
 }
}
