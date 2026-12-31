package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Narrow one public query using only an original adjacent pair of words. */
final class ResearchFocus066{
 static String plan(String q,JSONArray rows){
  if(rows.length()==0||ResearchRefine061.safe(q)==null||!q.matches("[\\p{L}\\p{N}_ -]+")||q.matches(".*[0-9].*"))return null;
  Set<String> keys=ResearchPolicy.terms(q),covered=new HashSet<>();
  if(keys.size()<3||keys.size()>8)return null;
  Set<String> wordsSet=new HashSet<>(Arrays.asList(ResearchPolicy.fold(q).split("\\s+")));
  if(!Collections.disjoint(wordsSet,Arrays.asList("nie","bez","lub","albo","tylko","oprocz","versus","vs")))return null;
  for(int j=0;j<rows.length();j++){
   JSONObject row=rows.optJSONObject(j);if(row==null||row.has("section_context066"))return null;
   JSONArray ids=row.optJSONArray("citation_indexes"),ex=row.optJSONArray("excerpts");if(ids==null||ex==null)continue;
   for(int k=0;k<ids.length();k++){
    int i=ids.optInt(k,-1);if(i<0||i>=ex.length())continue;
    Set<String> found=new HashSet<>();ResearchPolicy.coverage(keys,new HashSet<>(Arrays.asList(ResearchPolicy.fold(ex.optString(i)).split("[^a-z0-9]+"))),found,true);
    if(found.equals(keys))return null;covered.addAll(found);
   }
  }
  Set<String> missing=new HashSet<>(keys);missing.removeAll(covered);String[] words=q.split("\\s+");
  for(int i=0;i<words.length-1;i++){
   String a=ResearchPolicy.fold(words[i]),b=ResearchPolicy.fold(words[i+1]);
   if(keys.contains(a)&&keys.contains(b)&&((missing.contains(a)&&covered.contains(b))||(missing.contains(b)&&covered.contains(a)))){
    String candidate=String.join(" ",Arrays.copyOfRange(words,0,i))+" \""+words[i]+" "+words[i+1]+"\" "+String.join(" ",Arrays.copyOfRange(words,i+2,words.length));
    try{return PublicSearchPolicy.check(candidate.trim());}catch(Exception e){return null;}
   }
  }
  return null;
 }
}
