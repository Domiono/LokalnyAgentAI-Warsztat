package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Shape and integrity only; each tool adapter still authorizes semantic scope. */
final class GoalContract068{
 static final Set<String> EFFECTS=new HashSet<>(Arrays.asList("local_read","public_read","local_candidate","review_proposal"));
 static final Set<String> STATUSES=new HashSet<>(Arrays.asList("verified","inconclusive","failed","needs_input","awaiting_approval"));
 static final Set<String> NETWORK=new HashSet<>(Arrays.asList("none","public_read","explicit"));
 static final int MAX_STEPS=12;
 static String quote(String s){StringBuilder b=new StringBuilder("\"");for(int i=0;i<s.length();i++){char c=s.charAt(i);switch(c){case '"':b.append("\\\"");break;case '\\':b.append("\\\\");break;case '\b':b.append("\\b");break;case '\f':b.append("\\f");break;case '\n':b.append("\\n");break;case '\r':b.append("\\r");break;case '\t':b.append("\\t");break;default:if(c<32)b.append(String.format(Locale.ROOT,"\\u%04x",(int)c));else b.append(c);}}return b.append('"').toString();}
 static String canonical(Object v)throws Exception{return canonical(v,0);}
 private static String canonical(Object v,int depth)throws Exception{
  if(depth>32)throw new IllegalArgumentException("Depth");
  if(v==null||v==JSONObject.NULL)return "null";
  if(v instanceof String)return quote((String)v);
  if(v instanceof Boolean)return v.toString();
  if(v instanceof Number){if(v instanceof Double&&!Double.isFinite((Double)v)||v instanceof Float&&!Float.isFinite((Float)v))throw new IllegalArgumentException("Nonfinite");return v.toString();}
  if(v instanceof JSONArray){JSONArray a=(JSONArray)v;List<String> values=new ArrayList<>();for(int i=0;i<a.length();i++)values.add(canonical(a.get(i),depth+1));return "["+String.join(",",values)+"]";}
  if(v instanceof JSONObject){JSONObject o=(JSONObject)v;SortedSet<String> keys=new TreeSet<>();for(Iterator<String> i=o.keys();i.hasNext();)keys.add(i.next());List<String> values=new ArrayList<>();for(String k:keys)values.add(quote(k)+":"+canonical(o.get(k),depth+1));return "{"+String.join(",",values)+"}";}
  throw new IllegalArgumentException("JSON object expected");
 }
 static String digest(Object v)throws Exception{return ArtifactPhoto.sha(canonical(v).getBytes(StandardCharsets.UTF_8));}
 static boolean keys(JSONObject o,String... expected){if(o==null||o.length()!=expected.length)return false;for(String k:expected)if(!o.has(k))return false;return true;}
 static boolean hex(Object x){return x instanceof String&&((String)x).matches("[a-f0-9]{64}");}
 static boolean id(Object x){return x instanceof String&&((String)x).matches("[A-Za-z0-9_-]{1,48}");}
 static boolean bounded(Object v,int n){try{return canonical(v).getBytes(StandardCharsets.UTF_8).length<=n;}catch(Exception e){return false;}}
 static JSONObject build(String source,String project,JSONArray steps,String network,int maxSteps)throws Exception{
  JSONObject plan=new JSONObject().put("goal_sha",source).put("project",project).put("steps",steps).put("constraints",new JSONObject().put("local_first",true).put("network",network).put("max_steps",maxSteps));
  plan.put("plan_sha",digest(plan));if(!validPlan(plan))throw new IllegalArgumentException("Invalid bounded plan");return plan;
 }
 static boolean validPlan(JSONObject p){try{
  if(!keys(p,"goal_sha","project","steps","constraints","plan_sha")||!hex(p.opt("goal_sha"))||!hex(p.opt("project"))||!hex(p.opt("plan_sha")))return false;
  JSONObject c=p.optJSONObject("constraints");JSONArray steps=p.optJSONArray("steps");
  if(!keys(c,"local_first","network","max_steps")||!Boolean.TRUE.equals(c.opt("local_first"))||!(c.opt("network") instanceof String)||!NETWORK.contains(c.optString("network"))||!(c.opt("max_steps") instanceof Integer))return false;
  int max=c.optInt("max_steps");if(max<1||max>MAX_STEPS||steps==null||steps.length()<1||steps.length()>max)return false;
  Set<String> seen=new HashSet<>();for(int i=0;i<steps.length();i++){JSONObject s=steps.optJSONObject(i);
   if(!keys(s,"id","tool","args","effect")||!id(s.opt("id"))||!id(s.opt("tool"))||!seen.add(s.optString("id"))||!(s.opt("effect") instanceof String)||!EFFECTS.contains(s.optString("effect")))return false;
   if(s.optString("effect").equals("public_read")&&c.optString("network").equals("none"))return false;
   if(s.optJSONObject("args")==null||!bounded(s.optJSONObject("args"),2048))return false;}
  JSONObject clean=new JSONObject(p.toString());clean.remove("plan_sha");return bounded(p,32000)&&p.optString("plan_sha").equals(digest(clean));
 }catch(Exception e){return false;}}
 static JSONObject stepResult(JSONObject step,String status,JSONObject evidence,String message)throws Exception{
  JSONObject r=new JSONObject().put("id",step==null?JSONObject.NULL:step.opt("id")).put("status",status).put("evidence",evidence).put("message",message);
  if(!validResult(step,r))throw new IllegalArgumentException("Invalid bounded step evidence");return r;
 }
 static boolean validResult(JSONObject s,JSONObject r){
  if(s==null||!id(s.opt("id"))||!keys(r,"id","status","evidence","message")||!s.optString("id").equals(r.optString("id"))||!(r.opt("status") instanceof String)||!STATUSES.contains(r.optString("status"))||r.optJSONObject("evidence")==null||!bounded(r.optJSONObject("evidence"),4096)||!(r.opt("message") instanceof String)||r.optString("message").isEmpty()||r.optString("message").length()>1800)return false;
  return !("review_proposal".equals(s.optString("effect"))&&"verified".equals(r.optString("status")));
 }
}
