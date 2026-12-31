package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Inspect the exact numbered source from the current research, not a new network read. */
final class ResearchSource052 {
 static final class Request {final int index;final String query;Request(int i,String q){index=i;query=q;}}
 static Request request(String text){
  String t=NaturalChat.fold(text.trim()).replaceFirst("(?<![ .!?])[ .!?]+$","");
  Matcher m=Pattern.compile("pokaz (?:odczyt|fragmenty) zrodla\\s+s?(\\d{1,2})").matcher(t);
  if(m.matches())return new Request(Integer.parseInt(m.group(1)),"");
  m=Pattern.compile("(?:znajdz|wyszukaj|sprawdz) w zrodle\\s+s?(\\d{1,2})[: ]+(.{1,120})").matcher(t);
  return m.matches()?new Request(Integer.parseInt(m.group(1)),m.group(2).trim()):null;
 }
 static String result(JSONObject anchor,Request request){
  if(anchor==null||!"research".equals(anchor.optString("kind")))return "Najpierw zadaj pytanie wymagające wyszukiwania. Potem wybierz np. „Pokaż odczyt źródła S2”.";
  JSONArray links=anchor.optJSONArray("sources"),sources=anchor.optJSONArray("read_sources");int i=request.index;
  if(links==null||sources==null||i<1||i>Math.min(anchor.optBoolean("research_bundle",false)?9:3,Math.min(links.length(),sources.length())))return "Nie ma takiego odczytanego źródła w ostatniej odpowiedzi.";
  JSONObject source=sources.optJSONObject(i-1);String url=links.optString(i-1);
  if(source==null||!"web".equals(source.optString("kind"))||!url.equals(source.optString("url"))||source.optJSONArray("excerpts")==null)return "Nie potwierdzono zapisanego odczytu tego źródła.";
  try{
   PublicWeb.validate(new URI(url));
   List<String> rows=new ArrayList<>();
   if(!request.query.isEmpty()&&(source.has("citation_indexes")||source.has("body_indexes"))){
    rows=ResearchAudit059.passages(source);
   }else{
    JSONArray data=source.optJSONArray("excerpts");
    for(int j=0;j<Math.min(128,data.length());j++)if(data.opt(j) instanceof String)rows.add(data.optString(j));
   }
   String context=request.query.isEmpty()?SectionEvidence066.label(source):"";
   return "Źródło S"+i+" z ostatniego wyszukiwania.\n"+CaptureTime053.label(source)+"\n"+(context.isEmpty()?"":context+"\n")+PageEvidence.result(url,rows,request.query)+"\nNie pobierałem strony ponownie; to zachowany fragment.";
  }catch(Exception e){return "Nie potwierdzono zapisanego odczytu tego źródła.";}
 }
}
