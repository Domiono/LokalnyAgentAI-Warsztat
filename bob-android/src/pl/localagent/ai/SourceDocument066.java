package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Read named same-origin inert plain-text document from actual saved source; no PDF parser. */
final class SourceDocument066 {
 static final String HOLD="Najpierw wykonaj research z odczytanym źródłem S1 i podaj nazwę widocznego dokumentu tekstowego.";
 static final class Request{final int index;final String label;Request(int i,String l){index=i;label=l;}}
 static Request request(String text){
  if(text==null||text.length()>160)return null;Matcher m=Pattern.compile("(?:przeczytaj|odczytaj|otworz) dokument\\s+(.{1,100}?)\\s+ze zrodla\\s+s?(\\d{1,2})").matcher(ResearchPolicy.fold(text).replaceFirst("[ .!?]+$",""));
  return m.matches()?new Request(Integer.parseInt(m.group(2)),m.group(1).replaceFirst("^[ \"„”]+","").replaceFirst("[ \"„”]+$","")):null;
 }
 static String follow(String text){
  if(text==null||text.length()>150)return null;
  Matcher pointer=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|sprawdź|sprawdz) w dokumencie\\s+(/[^\\s]{1,120})").matcher(text.trim());if(pointer.matches())return pointer.group(1);
  Matcher m=Pattern.compile("(?:znajdz|wyszukaj|sprawdz) w dokumencie\\s+(.{1,120})").matcher(ResearchPolicy.fold(text).replaceFirst("[ .!?]+$",""));return m.matches()?m.group(1):null;
 }
 static JSONObject capture(String text)throws java.io.IOException{
  JSONArray rows=new JSONArray();boolean limited=false;int number=0;
  try{
   for(String line:text.replace("\r\n","\n").replace('\r','\n').split("\n",-1)){
    if(++number>10000){limited=true;break;}
    String v=line.replaceAll("[\\p{Z}\\t\\n\\x0B\\f\\r\\x85]+"," ").trim();if(v.isEmpty())continue;
    if(v.length()>350||Pattern.compile("[\\x00-\\x1f\\x7f]").matcher(v).find()){limited=true;continue;}
    if(rows.length()>=64){limited=true;break;}rows.put(new JSONArray().put(number).put(v));
   }
   return new JSONObject().put("lines",rows).put("limited",limited);
  }catch(JSONException e){throw new java.io.IOException("Nie potwierdziłem wierszy",e);}
 }
 static NamedLink055.Result choose(JSONObject anchor,Request spec){
  if(anchor==null||spec==null||!"research".equals(anchor.optString("kind")))return new NamedLink055.Result(null,HOLD);
  JSONArray links=anchor.optJSONArray("sources"),rows=anchor.optJSONArray("read_sources");int i=spec.index;
  if(links==null||rows==null||i<1||i>Math.min(anchor.optBoolean("research_bundle")?9:3,Math.min(links.length(),rows.length())))return new NamedLink055.Result(null,HOLD);
  JSONObject row=rows.optJSONObject(i-1);if(row==null||!"web".equals(row.optString("kind"))||!links.optString(i-1).equals(row.optString("url"))||row.optJSONArray("excerpts")==null)return new NamedLink055.Result(null,HOLD);
  try{PublicWeb.validate(new URI(row.getString("url")));NamedLink055.Result result=NamedLink055.choose(row,spec.label);
   if(result.address!=null&&new URI(result.address).getPath().toLowerCase(Locale.ROOT).endsWith(".pdf"))return new NamedLink055.Result(null,"Widoczny dokument PDF: "+result.address+". Nie mam bezpiecznego odczytu tekstu PDF na obu platformach; nie pobieram ani nie zgaduję jego treści.");
   return result;
  }catch(Exception e){return new NamedLink055.Result(null,HOLD);}
 }
 static String lines(JSONObject a,String q){
  if(a!=null&&a.has(JsonDocument069.KEY))return JsonDocument069.answer(a,q);
  if(a!=null&&a.has(HtmlDocument068.KEY))return HtmlDocument068.answer(a,q);
  JSONObject cap=a==null?null:a.optJSONObject("plain_document066");
  if(cap==null||!"web".equals(a.optString("kind")))return "Najpierw przeczytaj wskazany dokument tekstowy.";
  String url=a.optString("url");if(PublicResearch.resourceKey(url)==null)return "Nie potwierdziłem źródła dokumentu.";
  JSONArray rows=cap.optJSONArray("lines");List<JSONArray> valid=new ArrayList<>();Set<String> keys=q==null?Collections.emptySet():PageEvidence.localKeys(q);
  if(q!=null&&(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS))return "Podaj do ośmiu konkretnych haseł.";
  if(rows!=null)for(int i=0;i<Math.min(64,rows.length());i++){
   JSONArray row=rows.optJSONArray(i);if(row==null||row.length()!=2||!(row.opt(0) instanceof Number)||row.optInt(0)<1||row.optInt(0)>10000||!(row.opt(1) instanceof String))continue;
   String v=row.optString(1);if(v.isEmpty()||v.length()>350)continue;
   if(q!=null){List<PageEvidence.Scored> hits=PageEvidence.matches(Collections.singletonList(v),keys,true);if(hits.isEmpty()||!hits.get(0).found.equals(keys))continue;}valid.add(row);
  }
  if(valid.isEmpty())return "Nie potwierdziłem pasującego wiersza w zachowanym dokumencie. Nie oznacza to braku informacji w pełnym pliku.";
  StringBuilder out=new StringBuilder("Dokument tekstowy, rzeczywiste numery wierszy: "+url);
  for(int i=0;i<Math.min(8,valid.size());i++)out.append("\n[wiersz ").append(valid.get(i).optInt(0)).append("] „").append(valid.get(i).optString(1)).append("”");
  if(cap.optBoolean("limited"))out.append("\nOgraniczony zapis: maksymalnie 64 krótkie wiersze.");if(valid.size()>8)out.append("\nPokazuję maksymalnie osiem wierszy.");if(q!=null)out.append("\nNie pobierałem dokumentu ponownie.");return out.toString();
 }
 static ResearchPair062.Result run(JSONObject anchor,Request spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  NamedLink055.Result target=choose(anchor,spec);if(target.address==null)return new ResearchPair062.Result(target.text,anchor);
  ResearchStop059.check();progress.report("Odczytuję wskazany dokument tekstowy…");
  try{
   PublicWeb.Page page=PublicWeb.readPage(target.address);ResearchStop059.check();
   if(PublicResearch.resourceKey(page.url)==null||!PublicResearch.host(target.address).equals(PublicResearch.host(page.url)))throw new java.io.IOException("Niepotwierdzony tekst");
   if(JsonDocument069.eligible(target.address)){
    if(!target.address.equals(page.url)||page.jsonDocument069==null)throw new java.io.IOException("Niepotwierdzony dokument JSON");
    JSONObject kept=new JSONObject().put("kind","web").put("url",page.url).put("host",new URI(page.url).getHost()).put("links",new JSONArray()).put("excerpts",new JSONArray()).put("read_at_epoch_ms",CaptureTime053.now()).put(JsonDocument069.KEY,page.jsonDocument069);
    preview.show(page.url,"Dokument JSON","Odczytano rzeczywiste bezpieczne pola JSON.");
    return new ResearchPair062.Result("Dokument wskazany w źródle S"+spec.index+".\n"+lines(kept,null),kept);
   }
   if(page.plainDocument066==null){
    JSONObject html=HtmlDocument068.eligible(target.address)?HtmlDocument068.capture(page):null;
    if(html==null)throw new java.io.IOException("Niepotwierdzony tekst");
    preview.show(page.url,"Dokument HTML","Odczytano rzeczywiste widoczne sekcje HTML.");
    return new ResearchPair062.Result("Dokument wskazany w źródle S"+spec.index+".\n"+lines(html,null),html);
   }
   JSONObject kept=new JSONObject().put("kind","web").put("url",page.url).put("host",new URI(page.url).getHost()).put("links",new JSONArray()).put("excerpts",new JSONArray(page.excerpts)).put("read_at_epoch_ms",CaptureTime053.now()).put("plain_document066",page.plainDocument066);
   preview.show(page.url,"Dokument tekstowy","Odczytano rzeczywisty dokument tekstowy.");
   return new ResearchPair062.Result("Dokument wskazany w źródle S"+spec.index+".\n"+lines(kept,null),kept);
  }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){return new ResearchPair062.Result("Nie potwierdziłem odczytu dokumentu jako zwykłego tekstu. Zachowuję poprzednie źródła.",anchor);}
 }
}
