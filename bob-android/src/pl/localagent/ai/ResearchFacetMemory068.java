package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Restore actual same-topic captures; no additional provider action. */
final class ResearchFacetMemory068{
 static final String KEY="facet_captures068";static final int MAX=3;
 static JSONObject snapshot(JSONObject a,String root){
  try{
   if(a==null||!"research".equals(a.optString("kind"))||a.has("research_site")||a.has("research_direct")||!"web".equals(a.optString("research_provider061","web")))return null;
   String q=ResearchRefine061.safe(a.optString("research_query",null));
   if(q==null||!root.equals(ResearchRefine061.safe(a.optString("research_topic061",q)))||!(q.equals(root)||q.startsWith(root+" ")))return null;
   List<ResearchAudit059.Source> verified=ResearchAudit059.sources(a);
   if(verified.isEmpty()||verified.size()>3)return null;
   JSONArray urls=new JSONArray(),rows=new JSONArray();
   for(ResearchAudit059.Source source:verified){
    if(source.parts.isEmpty())return null;
    JSONObject row=new JSONObject();
    for(String k:new String[]{"kind","url","excerpts","citation_indexes","body_indexes","read_at_epoch_ms","source_dates065","source_identity065","links",InternalReferences069.KEY})if(source.row.has(k))row.put(k,source.row.get(k));
    rows.put(row);urls.put(row.getString("url"));
   }
   return new JSONObject().put("kind","research").put("research_query",q).put("research_topic061",root).put("sources",urls).put("read_sources",rows);
  }catch(Exception e){return null;}
 }
 static Set<String> keys(JSONObject a)throws JSONException{
  Set<String> out=new HashSet<>();JSONArray urls=a.getJSONArray("sources");
  for(int i=0;i<urls.length();i++){String k=PublicResearch.resourceKey(urls.getString(i));if(k==null)throw new JSONException("Invalid source");out.add(k);}return out;
 }
 static JSONObject carry(JSONObject old,JSONObject fresh,ResearchRefine061.Plan plan){
  if(plan==null||plan.site!=null||old==null||old==fresh)return fresh;
  JSONObject snap=snapshot(fresh,plan.root);if(snap==null)return fresh;
  try{
   Set<String> seen=keys(snap);JSONArray recent=old.optJSONArray(KEY),kept=new JSONArray();
   for(int i=-1;i<Math.min(MAX,recent==null?0:recent.length());i++){
    JSONObject saved=snapshot(i<0?old:recent.optJSONObject(i),plan.root);if(saved==null)continue;
    Set<String> k=keys(saved);if(!Collections.disjoint(seen,k))continue;
    seen.addAll(k);kept.put(saved);if(kept.length()==MAX)break;
   }
   if(kept.length()>0)fresh.put(KEY,kept);else fresh.remove(KEY);
   return fresh;
  }catch(Exception e){return fresh;}
 }
 static final class Result{final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result restore(JSONObject a,ResearchRefine061.Plan plan){
  if(plan==null||plan.site!=null)return null;
  String hit=ResearchReuse067.answer(a,plan);if(hit!=null)return new Result(hit,a);
  if(snapshot(a,plan.root)==null)return null;
  JSONArray recent=a.optJSONArray(KEY);if(recent==null)return null;
  for(int i=0;i<Math.min(MAX,recent.length());i++){
   JSONObject saved=snapshot(recent.optJSONObject(i),plan.root);if(saved==null)continue;
   String answer=ResearchReuse067.answer(saved,plan);if(answer==null)continue;
   try{
    PublicResearch.Result r=new PublicResearch.Result("",saved.getJSONArray("sources"),saved.getJSONArray("read_sources"));
    JSONObject restored=ResearchMore054.anchor(saved.getString("research_query"),r,Collections.emptySet(),1).put("research_topic061",plan.root);
    return new Result(answer,carry(a,restored,plan));
   }catch(Exception e){return null;}
  }
  return null;
 }
}
