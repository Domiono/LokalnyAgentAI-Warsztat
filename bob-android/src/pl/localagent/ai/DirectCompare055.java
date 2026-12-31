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
  ResearchPair062.Result r=DirectProof068.run(u,v,q,progress,preview);
  return new PublicResearch.Result(r.text,r.evidence.getJSONArray("sources"),r.evidence.getJSONArray("read_sources"));
 }
 static JSONObject anchor(String u,String v,String q,PublicResearch.Result r)throws Exception{
  return ResearchMore054.anchor(q,r,Collections.emptySet(),1).put("research_direct",new JSONArray(Arrays.asList(u,v)));
 }
}
