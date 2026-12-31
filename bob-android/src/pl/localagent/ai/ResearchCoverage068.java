package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Explain evidence coverage without joining separate paragraphs into one proposition. */
final class ResearchCoverage068{
 static final class Result{final JSONObject data;final String report;final boolean contextual;Result(JSONObject d,String r,boolean c){data=d;report=r;contextual=c;}}
 static Set<String> matched(String value,Set<String> keys){List<PageEvidence.Scored> hits=PageEvidence.matches(Collections.singletonList(value),keys,true);return hits.isEmpty()?Collections.emptySet():hits.get(0).found;}
 static Result assess(List<ResearchAudit059.Source> rows,String q)throws Exception{
  Set<String> keys=PageEvidence.localKeys(q);ResearchNumbers066 nums=new ResearchNumbers066(q);
  if(rows.isEmpty()||rows.size()>3||keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return new Result(null,"",false);
  Set<String> covered=new TreeSet<>();JSONArray sources=new JSONArray(),contexts=new JSONArray();List<String> ids=new ArrayList<>();boolean full=false;
  for(int n=0;n<rows.size();n++){
   ResearchAudit059.Source row=rows.get(n);int i=n+1;Set<String> found=new TreeSet<>();PageEvidence.Scored best=null;
   for(PageEvidence.Scored hit:PageEvidence.matches(row.parts,keys,true))if(nums.permits(hit.text)){if(best==null)best=hit;found.addAll(hit.found);}
   covered.addAll(found);
   if(best!=null){full|=best.found.equals(keys);sources.put(new JSONObject().put("source",i).put("terms",new JSONArray(found)).put("best_terms",new JSONArray(new TreeSet<>(best.found))).put("best_digest",GoalContract068.digest(best.text)));}
   if(SectionEvidence066.label(row.row).isEmpty())continue;
   JSONObject c=row.row.getJSONObject("section_context066");String h=c.getString("heading"),b=row.row.getJSONArray("excerpts").getString(c.getInt("body_index"));
   if(!row.parts.contains(b)||!nums.permits(b))continue;
   Set<String> hk=matched(h,keys),bk=matched(b,keys),union=new HashSet<>(hk),ho=new TreeSet<>(hk),bo=new TreeSet<>(bk);
   union.addAll(bk);ho.removeAll(bk);bo.removeAll(hk);
   if(!union.equals(keys)||ho.isEmpty()||bo.isEmpty())continue;
   contexts.put(new JSONObject().put("source",i).put("heading_digest",GoalContract068.digest(h)).put("body_digest",GoalContract068.digest(b)).put("heading_terms",new JSONArray(ho)).put("body_terms",new JSONArray(new TreeSet<>(bk))));ids.add("[S"+i+"]");
  }
  if(sources.length()==0&&contexts.length()==0||full&&contexts.length()==0)return new Result(null,"",false);
  Set<String> missing=new TreeSet<>(keys);missing.removeAll(covered);
  JSONObject data=new JSONObject().put("terms",new JSONArray(new TreeSet<>(keys))).put("missing_body_terms",new JSONArray(missing)).put("contextual_sources",contexts).put("body_sources",sources);
  List<String> report=new ArrayList<>();
  if(!ids.isEmpty())report.add("Dopasowanie z kontekstem sekcji (nagłówek + cytat, nie sam cytat): "+String.join(", ",ids)+".");
  if(!full)report.add(missing.isEmpty()?"Wszystkie hasła występują w różnych fragmentach, ale żaden sam nie obejmuje całego pytania; nie łączę ich w jeden fakt.":"W odczytanych akapitach brakuje haseł: "+String.join(", ",missing)+".");
  return new Result(data,String.join("\n",report),!ids.isEmpty());
 }
}
