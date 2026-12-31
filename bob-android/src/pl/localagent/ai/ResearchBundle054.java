package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Current research bundle of bounded previously captured source excerpts; no I/O. */
final class ResearchBundle054{
 static final int MAX=9;
 static boolean requested(String text){return ResearchPolicy.fold(text).matches("(?:(?:podsumuj|zbierz|zestaw|pokaz) (?:wszystkie |laczn(?:e|ie) )?(?:zapisane |odczytane |znalezione )?zrodla (?:z tego researchu|z wszystkich rund|z calego wyszukiwania)|podsumuj wszystkie znalezione zrodla)[.!?]*");}
 static JSONArray rows(JSONArray old,JSONArray fresh,String q)throws JSONException{
  JSONArray out=new JSONArray();Set<String> seen=new LinkedHashSet<>();
  for(JSONArray input:new JSONArray[]{old,fresh}){
   if(input==null)continue;
   for(int i=0;i<Math.min(MAX,input.length())&&out.length()<MAX;i++){
    JSONObject row=input.optJSONObject(i);if(row==null||!"web".equals(row.optString("kind")))continue;
    String url=row.optString("url");JSONArray values=row.optJSONArray("excerpts");
    if(values==null||seen.contains(url))continue;
    try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
    List<String> data=new ArrayList<>();for(int j=0;j<Math.min(32,values.length());j++)if(values.opt(j) instanceof String)data.add(values.optString(j));
    List<String> clean=PageEvidence.snapshot(data);if(clean.isEmpty())continue;
    List<String> cited=ResearchAudit059.quoted(row);
    List<String> body=ResearchAudit059.passages(row);
    // Keep only verified indexed body for modern captures. Preserve the
    // old display-only fallback for legacy unindexed rows, never proof.
    LinkedHashSet<String> selected=new LinkedHashSet<>(cited.isEmpty()?ResearchPolicy.rank(clean,q):body);
    if(cited.isEmpty())selected.addAll(clean);
    JSONArray excerpts=new JSONArray();for(String v:selected){excerpts.put(v);if(excerpts.length()==(cited.isEmpty()?2:8))break;}
    JSONObject saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",excerpts);
    if(!cited.isEmpty()){
     JSONArray indexes=new JSONArray();
     for(int k=0;k<new HashSet<>(cited).size();k++)indexes.put(k);
     saved.put("citation_indexes",indexes);
     if(body.size()>cited.size()&&cited.size()<excerpts.length()){
      JSONArray positions=new JSONArray();
      for(int k=0;k<excerpts.length();k++)positions.put(k);
      saved.put("body_indexes",positions);
     }
    }
    Object time=row.opt("read_at_epoch_ms");if(time instanceof Number)saved.put("read_at_epoch_ms",time);if(row.optJSONObject("source_dates065")!=null)saved.put("source_dates065",row.getJSONObject("source_dates065"));if(row.optJSONObject("source_identity065")!=null)saved.put("source_identity065",row.getJSONObject("source_identity065"));
    if(!SectionEvidence066.label(row).isEmpty()){JSONObject ctx=row.getJSONObject("section_context066");String v=row.getJSONArray("excerpts").getString(ctx.getInt("body_index"));JSONArray indexes=saved.optJSONArray("citation_indexes");if(indexes!=null)for(int k=0;k<indexes.length();k++){int x=indexes.optInt(k,-1);if(x>=0&&x<excerpts.length()&&v.equals(excerpts.optString(x))){saved.put("section_context066",new JSONObject().put("heading",ctx.getString("heading")).put("body_index",x));break;}}}
    out.put(saved);seen.add(url);
   }
  }return out;
 }
 static final class Result {final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result combine(JSONObject a)throws JSONException{
  if(a==null||!"research".equals(a.optString("kind"))||!(a.opt("research_query") instanceof String))return new Result("Najpierw wykonaj publiczny research.",null);
  JSONArray rows=rows(a.optJSONArray("research_all"),null,a.getString("research_query"));
  if(rows.length()==0)return new Result("Nie ma potwierdzonych zapisanych odczytów z tego researchu.",a);
  JSONArray links=new JSONArray();StringBuilder b=new StringBuilder("Zapisane odczyty z tego researchu: "+rows.length()+" źródeł. Bez ponownego wyszukiwania i bez pobierania stron.");
  for(int i=0;i<rows.length();i++){JSONObject r=rows.getJSONObject(i);String u=r.getString("url");links.put(u);b.append("\n[S").append(i+1).append("] ").append(u).append("\n").append(CaptureTime053.label(r));String ctx=SectionEvidence066.label(r);if(!ctx.isEmpty())b.append("\n").append(ctx);b.append("\n• „").append(r.getJSONArray("excerpts").getString(0)).append("”");}
  JSONObject e=new JSONObject(a.toString()).put("sources",links).put("read_sources",rows).put("research_bundle",true);
  boolean indexed=true;for(int i=0;i<rows.length();i++)if(ResearchAudit059.quoted(rows.optJSONObject(i)).isEmpty())indexed=false;
  if(rows.length()>=4&&indexed&&ResearchRefine061.safe(a.getString("research_query"))!=null)try{
   ResearchSynthesis068.Result synthesis=ResearchSynthesis068.assess(e,a.getString("research_query"),false,true);
   for(String key:new String[]{"goal_public068","evidence_trace068","verification_claim066","research_export","research_export_mode068"})e.remove(key);
   e.put(ResearchSynthesis068.KEY,synthesis.data);
   return new Result(b.append("\nTo zebrane wcześniej przeczytane fragmenty, nie nowe potwierdzenie.\n").append(synthesis.report).toString(),e);
  }catch(Exception ignored){}
  return new Result(b.append("\nTo zebrane wcześniej przeczytane fragmenty, nie nowe potwierdzenie. Nie oceniam automatycznie zgodności lub niezależności źródeł.").toString(),e);
 }
}
