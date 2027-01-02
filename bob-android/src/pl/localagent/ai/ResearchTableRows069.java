package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Actual rectangular table rows, no synthetic prose or header inference. */
final class ResearchTableRows069 {
 static final String KEY="table_rows069";
 private static List<JSONObject> legacyMatches(JSONObject capture,String q)throws JSONException {
  List<JSONObject> out=new ArrayList<>();Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);
  if(keys.size()<2||keys.size()>PageEvidence.MAX_QUERY_TERMS||capture==null||!Boolean.FALSE.equals(capture.opt("limited"))||!(capture.opt("skipped") instanceof Number)||capture.optInt("skipped",-1)!=0)return out;
  JSONArray tables=capture.optJSONArray("tables");if(tables==null||tables.length()<1||tables.length()>2)return out;
  for(int t=0;t<tables.length();t++){
   JSONArray rows=tables.optJSONArray(t);if(rows==null||rows.length()<2||rows.length()>8)return Collections.emptyList();int width=-1;
   for(int i=0;i<rows.length();i++){
    JSONArray cells=rows.optJSONArray(i);if(cells==null||cells.length()<2||cells.length()>6||(width!=-1&&width!=cells.length()))return Collections.emptyList();width=cells.length();
    List<Set<String>> groups=new ArrayList<>();Set<String> union=new HashSet<>();List<String> original=new ArrayList<>();boolean empty=false,nonmatch=false;
    for(int j=0;j<cells.length();j++){
     Object raw=cells.opt(j);if(!(raw instanceof String))return Collections.emptyList();String c=(String)raw;
     if(c.length()>80||!c.equals(PublicResearch.normalizeQuote067(c)))return Collections.emptyList();if(c.isEmpty()||!ResearchReport068.safe(c))empty=true;original.add(c);
     List<PageEvidence.Scored> rank=PageEvidence.matches(Collections.singletonList(c),keys,true);Set<String> hit=rank.isEmpty()?Collections.emptySet():rank.get(0).found;groups.add(hit);union.addAll(hit);if(hit.isEmpty())nonmatch=true;
    }
    boolean separate=false;for(int a=0;a<groups.size();a++)for(int b=a+1;b<groups.size();b++)if(!groups.get(a).containsAll(groups.get(b))&&!groups.get(b).containsAll(groups.get(a)))separate=true;
    if(i>0&&!empty&&union.equals(keys)&&separate&&nonmatch&&nums.permits(String.join(" | ",original)))out.add(new JSONObject().put("table",t+1).put("row",i+1).put("cells",cells));
   }
  }
  return new ArrayList<>(out.subList(0,Math.min(3,out.size())));
 }
 static List<JSONObject> matches(JSONObject capture,String q)throws JSONException {
  List<JSONObject> old=legacyMatches(capture,q);return old.isEmpty()?TableSchema075.matches(capture,q):old;
 }
 static String line(JSONObject match)throws JSONException {
  JSONArray cells=match.getJSONArray("cells");List<String> values=new ArrayList<>();for(int i=0;i<cells.length();i++)values.add("„"+cells.getString(i).replace('|','∣')+"”");
  StringBuilder out=new StringBuilder("Tabela "+match.getInt("table")+", wiersz "+match.getInt("row")+": "+String.join(" | ",values));
  if(match.has("header_labels075")){JSONArray h=match.getJSONArray("header_labels075");List<String> labels=new ArrayList<>();for(int i=0;i<h.length();i++)labels.add("„"+h.getString(i)+"”");out.append("\nJawne nagłówki kolumn: ").append(String.join(" | ",labels));JSONArray u=match.getJSONArray("unit_columns075");for(int i=0;i<u.length();i++){JSONObject c=u.getJSONObject(i);if("header_scope075".equals(c.getString("origin")))out.append("\nKolumna ").append(c.getInt("column")).append(": jednostka z jawnego nagłówka — „").append(c.getString("unit")).append("”.");}}
  return out.toString();
 }
 static final class Result {final String text;final JSONArray proof;Result(String t,JSONArray p){text=t;proof=p;}}
 static Result report(JSONObject a,String q){
  JSONArray proof=new JSONArray();List<String> lines=new ArrayList<>();
  try{
   if(a==null||!"research".equals(a.optString("kind")))return new Result("",proof);
   JSONArray rows=a.optJSONArray("read_sources");if(rows==null||SourceLinks053.verified(a).size()!=rows.length())return new Result("",proof);
   for(int i=0;i<rows.length();i++){
    JSONObject row=rows.getJSONObject(i);if(!Boolean.TRUE.equals(row.opt(KEY)))continue;
    List<JSONObject> matched=matches(row.optJSONObject("table_capture"),q);
    for(JSONObject m:matched.subList(0,Math.min(2,matched.size()))){
     JSONObject evidence=new JSONObject().put("source",i+1).put("table",m.getInt("table")).put("row",m.getInt("row")).put("cell_digest",GoalContract068.digest(m.getJSONArray("cells")));
     if(m.has("header_labels075"))evidence.put("header_digest075",GoalContract068.digest(m.getJSONArray("header_labels075"))).put("unit_columns075",m.getJSONArray("unit_columns075"));
     proof.put(evidence);
     lines.add("[S"+(i+1)+"] "+row.getString("url")+"\n"+line(m));
    }
   }
  }catch(Exception invalid){return new Result("",new JSONArray());}
  return new Result(lines.isEmpty()?"":"Dopasowane komórki z tego samego rzeczywiście odczytanego wiersza tabeli (nie cytat z akapitu):\n"+String.join("\n",lines)+"\nNie łączę różnych wierszy ani nie potwierdzam prawdziwości, aktualności lub równoważności wartości.",proof);
 }
}
