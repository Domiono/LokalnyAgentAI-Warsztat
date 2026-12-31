package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Save only complete indexed source rows from a stopped authorized public goal. */
final class ResearchCheckpoint068{
 static final String KEY="interrupted_public068";
 final String q;final JSONArray rows=new JSONArray(),urls=new JSONArray();final Set<String> seen=new HashSet<>();
 ResearchCheckpoint068(String query){q=query;}
 void remember(JSONObject row){
  if(rows.length()>=3||row==null||ResearchAudit059.quoted(row).isEmpty())return;
  try{
   String u=row.getString("url"),key=PublicResearch.resourceKey(u);if(key==null||seen.contains(key))return;
   JSONObject a=new JSONObject().put("kind","research").put("sources",new JSONArray().put(u)).put("read_sources",new JSONArray().put(row));
   if(ResearchAudit059.sources(a).isEmpty())return;
   rows.put(new JSONObject(row.toString()));urls.put(u);seen.add(key);
  }catch(Exception ignored){}
 }
 JSONObject anchor(){
  if(rows.length()==0)return null;
  try{return ResearchMore054.anchor(q,new PublicResearch.Result("",urls,rows),Collections.emptySet(),1).put(KEY,true);}catch(Exception e){return null;}
 }
 static ResearchBundle054.Result result(JSONObject a){
  if(a==null||!a.optBoolean(KEY))return new ResearchBundle054.Result("",null);
  List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);
  if(rows.isEmpty()||rows.size()>3)return new ResearchBundle054.Result("",null);
  StringBuilder out=new StringBuilder("Odczyt przerwany. Zachowałem wyłącznie ukończone odczyty: "+rows.size()+". To niepełny research; nie rozstrzygam odpowiedzi.");
  for(int n=0;n<rows.size();n++){
   JSONObject r=rows.get(n).row;List<String> body=ResearchAudit059.quoted(r);if(body.isEmpty())return new ResearchBundle054.Result("",null);
   out.append("\n[S").append(n+1).append("] ").append(r.optString("url")).append("\n").append(CaptureTime053.label(r));
   String h=SectionEvidence066.label(r);if(!h.isEmpty())out.append("\n").append(h);
   out.append("\n• „").append(body.get(0)).append("”");
  }
  out.append("\nNie wznawiam internetu sam. Możesz wrócić do zachowanych źródeł albo jawnie poprosić o kolejne źródła.");
  return new ResearchBundle054.Result(out.toString(),a);
 }
}
