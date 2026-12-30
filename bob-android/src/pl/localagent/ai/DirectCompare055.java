package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Two explicit public addresses, one topic; no discovery or unrelated reads. */
final class DirectCompare055{
 static void validatePair(String u,String v){
  String first=PublicResearch.resourceKey(u),second=PublicResearch.resourceKey(v);
  if(first==null||second==null||first.equals(second))throw new IllegalArgumentException();
 }
 static String[] requested(String text){
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:strony|źródła|zrodla)\\s+(https://[^\\s<>\\x22\\x27]+)\\s+(?:i|oraz|z)\\s+(https://[^\\s<>\\x22\\x27]+)\\s+(?:pod\\s+kątem|pod\\s+katem|w\\s+sprawie|na\\s+temat)\\s+(.+)").matcher(text.trim());
  if(!m.matches())return null;
  try{String u=m.group(1),v=m.group(2);validatePair(u,v);return new String[]{u,v,PublicSearchPolicy.check(m.group(3).replaceFirst("(?<![ .!?])[ .!?]+$",""))};}
  catch(Exception e){return new String[]{"","",""};}
 }
 static PublicResearch.Result run(String u,String v,String q,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  validatePair(u,v);
  JSONArray links=new JSONArray();for(String url:new String[]{u,v})links.put(new JSONObject().put("url",url).put("label","Wskazany adres").put("snippet",""));
  JSONObject saved=new JSONObject().put("query",q).put("links",links).put("provider","Dwa wskazane adresy (bez wyszukiwania)");
  PublicResearch.Result result=PublicResearch.readSaved(saved,progress,preview);
  String intro="Porównuję wyłącznie dwa wskazane adresy; nie rozstrzygam zgodności bez pasujących odczytów.";
  if(result.links.length()<2)intro+=" Nie uzyskałem dwóch pasujących odczytów, więc porównanie jest niepełne.";
  return new PublicResearch.Result(intro+"\n"+result.text,result.links,result.readSources);
 }
 static JSONObject anchor(String u,String v,String q,PublicResearch.Result r)throws Exception{
  return ResearchMore054.anchor(q,r,Collections.emptySet(),1).put("research_direct",new JSONArray(Arrays.asList(u,v)));
 }
}
