package pl.localagent.ai;
import org.json.*;
/** Restore only current-history research, never search again or cross reset. */
final class ResearchResume054 {
 static boolean requested(String text){return ResearchPolicy.fold(text).matches("(?:wroc do ostatniego (?:researchu|wyszukiwania)|wznow ostatni research|pokaz ostatni research)[.!?]*");}
 static ResearchBundle054.Result latest(JSONArray history)throws JSONException{
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;if(!"assistant".equals(row.optString("role")))continue;
   JSONObject a=row.optJSONObject("anchor");if(a==null||!"research".equals(a.optString("kind")))continue;
   if(!(a.opt("research_query") instanceof String)||ResearchBundle054.rows(a.optJSONArray("research_all"),null,a.getString("research_query")).length()==0)break;
   ResearchBundle054.Result bundle=ResearchBundle054.combine(a);
   JSONArray sources=bundle.evidence==null?null:bundle.evidence.optJSONArray("read_sources");
   if(sources==null||sources.length()==0)break;
   return new ResearchBundle054.Result("Wróciłem do ostatniego zachowanego researchu.\n"+bundle.text,bundle.evidence);
  }
  return new ResearchBundle054.Result("Nie ma potwierdzonego researchu do wznowienia w bieżącej historii.",null);
 }
}
