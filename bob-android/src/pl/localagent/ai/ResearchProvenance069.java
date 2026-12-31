package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Declared origin is a selection signal, not proof of publisher independence. */
final class ResearchProvenance069 {
 static String[] keys(JSONObject fields){
  String c=SourceIdentity065.single(fields,"canonical"),n=SourceIdentity065.single(fields,"site_name");
  return new String[]{c==null?null:PublicResearch.resourceKey(c),n==null?null:ResearchPolicy.fold(n)};
 }
 static boolean related(JSONObject fields,JSONArray retained){
  String[] x=keys(fields);
  for(int i=0;i<retained.length();i++){JSONObject row=retained.optJSONObject(i);if(row==null)continue;String[] y=keys(row.optJSONObject("source_identity065"));
   for(int k=0;k<x.length;k++)if(x[k]!=null&&x[k].equals(y[k]))return true;
  }return false;
 }
 static String contrary(List<String> body,JSONArray retained,String q){
  Set<String> wanted=PageEvidence.localKeys(q);ResearchNumbers066 required=new ResearchNumbers066(q);
  List<ResearchChecks059.Numeric068> prior=new ArrayList<>();
  for(int i=0;i<retained.length();i++){JSONObject row=retained.optJSONObject(i);if(row==null)continue;
   for(PageEvidence.Scored hit:PageEvidence.matches(ResearchAudit059.passages(row),wanted,true))if(hit.found.equals(wanted)&&required.permits(hit.text)){
    ResearchChecks059.Numeric068 m=ResearchChecks059.numeric068(hit.text);if(m!=null)prior.add(m);
   }
  }
  for(PageEvidence.Scored hit:PageEvidence.matches(body,wanted,true))if(hit.found.equals(wanted)&&required.permits(hit.text)){
   ResearchChecks059.Numeric068 m=ResearchChecks059.numeric068(hit.text);if(m==null)continue;
   for(ResearchChecks059.Numeric068 old:prior)if(m.key.equals(old.key)&&m.number.compareTo(old.number)!=0)return hit.text;
  }return null;
 }
}
