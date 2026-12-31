package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Evidence-only tied candidate ranking across independent accepted contexts. No tools. */
final class ReadAdaptation068{
 static String cluster(List<String> members)throws Exception{return ExampleMemory059.digest(String.join("\n",members));}
 static Map<String,List<String>> groups(List<IntentRetrieve066.Row> rows,JSONObject known)throws Exception{
  Map<String,List<String>> by=new HashMap<>(),out=new HashMap<>();for(IntentRetrieve066.Row r:rows)by.computeIfAbsent(r.score[0]+":"+r.score[1],x->new ArrayList<>()).add(r.key);
  for(List<String> keys:by.values())if(keys.size()>=2&&keys.size()<=3){List<String> ds=new ArrayList<>();for(String k:keys)ds.add(ReadFeedback067.definition(known.getJSONArray(k)));Collections.sort(ds);if(new HashSet<>(ds).size()!=ds.size())continue;for(String k:keys)out.put(k,ds);}
  return out;
 }
 static String validateMembers(JSONArray input,JSONObject known,String key,IntentCorrections066.Exists exists,String healthRaw,String project)throws Exception{
  if(input==null||input.length()<2||input.length()>3||!known.has(key))return null;List<String> members=new ArrayList<>();for(int i=0;i<input.length();i++){if(!ReadFeedback067.sha(input.opt(i)))return null;members.add(input.getString(i));}
  List<String> sorted=new ArrayList<>(new HashSet<>(members));Collections.sort(sorted);if(!sorted.equals(members)||!members.contains(ReadFeedback067.definition(known.getJSONArray(key))))return null;
  Map<String,JSONArray> matches=new HashMap<>();for(Iterator<String> it=known.keys();it.hasNext();){JSONArray row=known.getJSONArray(it.next());String df=ReadFeedback067.definition(row);if(members.contains(df))matches.put(df,row);}
  if(!matches.keySet().equals(new HashSet<>(members)))return null;
  for(JSONArray row:matches.values())try{if(!IntentCorrections066.phraseOk(row.getString(0))||IntentHealth067.blocked(healthRaw,project,row))return null;IntentCorrections066.Target t=IntentCorrections066.target(row.getString(1));if(!t.fingerprint.equals(row.getString(2))||!exists.check(t.path))return null;}catch(Exception ex){return null;}
  return cluster(members);
 }
 static Set<String> promotions(List<IntentRetrieve066.Row> rows,JSONObject known,String project,String ctx,String raw,long now)throws Exception{
  Set<String> out=new HashSet<>();if(!ReadFeedback067.sha(ctx))return out;Map<String,List<String>> gm=groups(rows,known);Map<String,String> lookup=new HashMap<>();for(Map.Entry<String,List<String>> entry:gm.entrySet())lookup.put(entry.getKey(),cluster(entry.getValue()));
  JSONObject data=ReadFeedback067.load(raw);Map<String,int[]> counts=new HashMap<>();
  for(Map.Entry<String,String> entry:lookup.entrySet()){String k=entry.getKey(),group=entry.getValue(),df=ReadFeedback067.definition(known.getJSONArray(k));if(ReadFeedback067.preference(raw,project,ctx,df,now)!=null)continue;Set<String> pos=new HashSet<>(),neg=new HashSet<>();
   for(Iterator<String> it=data.keys();it.hasNext();){JSONArray r=data.getJSONArray(it.next());if(r.length()==7&&project.equals(r.getString(0))&&df.equals(r.getString(2))&&!ctx.equals(r.getString(1))&&ReadFeedback067.active(r,now)&&group.equals(r.getString(6))){if("accept".equals(r.getString(3)))pos.add(r.getString(1));else neg.add(r.getString(1));}}
   counts.put(k,new int[]{pos.size(),neg.size()});}
  for(String group:new HashSet<>(lookup.values())){List<String> keys=new ArrayList<>();for(Map.Entry<String,String> e:lookup.entrySet())if(group.equals(e.getValue()))keys.add(e.getKey());if(keys.size()<2||!counts.keySet().containsAll(keys))continue;String winner=null;boolean conflict=false;for(String k:keys){int[] c=counts.get(k);if(c[0]>0){if(c[0]<2||c[1]>0||winner!=null){conflict=true;break;}winner=k;}}if(!conflict&&winner!=null)out.add(winner);}
  return out;
 }
}
