package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;

/** One local read-only slice on existing single worker; no scheduler or model. */
final class GoalRunner068 {
 static final String KEY="local_goal_checkpoint068";
 static final int MAX_STEPS=6,MAX_ATTEMPTS=3,MAX_STATE=24*1024;
 static final long MAX_MILLIS=30000;
 interface Store {String load() throws Exception;void save(String raw)throws Exception;void clear()throws Exception;}
 interface CheckPlan {boolean check(JSONObject plan)throws Exception;}
 interface CheckResult {boolean check(JSONObject step,JSONObject result)throws Exception;}
 interface Adapter {JSONObject execute(JSONObject step)throws Exception;}
 interface Verify {boolean check(JSONObject step,JSONObject result)throws Exception;}
 interface Cancel {boolean requested();}
 interface Progress {void update(int i,int n);}
 interface Clock {long millis();}
 static Set<String> keys(JSONObject o){Set<String> out=new HashSet<>();Iterator<String> it=o.keys();while(it.hasNext())out.add(it.next());return out;}
 static String canonical(Object v)throws Exception{return GoalContract068.canonical(v);}
 static String digest(Object v)throws Exception{return GoalContract068.digest(v);}
 static boolean hex(String s,int n){return s!=null&&s.matches("[0-9a-f]{"+n+"}");}
 static boolean equal(Object a,Object b){return Objects.equals(a,b);}
 static JSONArray ids(JSONObject p)throws Exception{
  if(!hex(p.optString("goal_sha"),64)||!hex(p.optString("plan_sha"),64)||!hex(p.optString("project"),64))throw new IOException("goal identity");
  JSONObject c=p.getJSONObject("constraints");JSONArray steps=p.getJSONArray("steps"),ids=new JSONArray();HashSet<Object> seen=new HashSet<>();
  if(!Boolean.TRUE.equals(c.opt("local_first"))||!"none".equals(c.optString("network"))||steps.length()<1||steps.length()>MAX_STEPS)throw new IOException("local read only");
  for(int i=0;i<steps.length();i++){JSONObject step=steps.getJSONObject(i);Object id=step.opt("id");if(!"local_read".equals(step.optString("effect"))||!(id instanceof String)||id.toString().length()>48||!seen.add(id))throw new IOException("nonresumable step");ids.put(id);}return ids;
 }
 static JSONObject load(Store store)throws Exception{
  String raw=store.load();if(raw==null)return null;if(raw.getBytes(StandardCharsets.UTF_8).length>MAX_STATE)throw new IOException("checkpoint size");JSONObject row=new JSONObject(raw);
  Set<String> keys=new HashSet<>(Arrays.asList("id","goal_sha","project","plan_sha","ids","phase","next","inflight","attempts","reports","reason"));if(!keys.equals(keys(row))||!hex(row.optString("id"),32)||!hex(row.optString("goal_sha"),64)||!hex(row.optString("plan_sha"),64)||!hex(row.optString("project"),64))throw new IOException("checkpoint identity");
  JSONArray ids=row.getJSONArray("ids"),reports=row.getJSONArray("reports");int n=ids.length();if(!(row.opt("next") instanceof Integer)||!(row.opt("attempts") instanceof Integer))throw new IOException("checkpoint integer");int i=row.getInt("next"),a=row.getInt("attempts");String phase=row.getString("phase");
  if(n<1||n>MAX_STEPS||i<0||i>n||a<0||a>MAX_ATTEMPTS||!Arrays.asList("ready","running","paused","blocked","done").contains(phase)||!Arrays.asList("","cancelled","budget","unverified","attempt_limit").contains(row.optString("reason"))||phase.equals("done")!=(i==n)||reports.length()!=i)throw new IOException("checkpoint state");
  HashSet<Object> seen=new HashSet<>();for(int j=0;j<n;j++){Object id=ids.get(j);if(!(id instanceof String)||id.toString().length()>48||!seen.add(id))throw new IOException("checkpoint order");}
  if(phase.equals("running")){if(i==n||!equal(row.get("inflight"),ids.get(i)))throw new IOException("inflight");}else if(!row.isNull("inflight"))throw new IOException("inflight");
  for(int j=0;j<i;j++){JSONObject r=reports.getJSONObject(j),result=r.getJSONObject("result");if(r.length()!=2||!digest(result).equals(r.optString("sha"))||!equal(result.opt("id"),ids.get(j))||!"verified".equals(result.optString("status")))throw new IOException("checkpoint integrity");}return row;
 }
 static void save(Store store,JSONObject row)throws Exception{String raw=canonical(row);if(raw.getBytes(StandardCharsets.UTF_8).length>MAX_STATE)throw new IOException("checkpoint limit");store.save(raw);}
 static JSONObject state(Store store,JSONObject row,String phase,String reason,Object inflight)throws Exception{row.put("phase",phase).put("reason",reason).put("inflight",inflight==null?JSONObject.NULL:inflight);save(store,row);return row;}
 static JSONObject run(JSONObject plan,Store store,Adapter adapter,Verify verify,CheckPlan validatePlan,CheckResult validateResult,Verify verifySaved,boolean resume,Cancel cancel,Progress progress,long budget,Clock clock)throws Exception{
  if(!validatePlan.check(plan))throw new IOException("invalid contract");plan=new JSONObject(canonical(plan));JSONArray planIds=ids(plan),steps=plan.getJSONArray("steps");if(budget<=0||budget>MAX_MILLIS)throw new IOException("budget");JSONObject row=load(store);
  if(resume){if(row==null||!canonical(planIds).equals(canonical(row.getJSONArray("ids"))))throw new IOException("exact checkpoint required");for(String k:Arrays.asList("goal_sha","project","plan_sha"))if(!plan.getString(k).equals(row.getString(k)))throw new IOException("scope changed");JSONArray old=row.getJSONArray("reports");for(int i=0;i<old.length();i++)if(!validateResult.check(steps.getJSONObject(i),old.getJSONObject(i).getJSONObject("result"))||!(verifySaved==null?verify:verifySaved).check(steps.getJSONObject(i),old.getJSONObject(i).getJSONObject("result")))throw new IOException("invalid saved result");if("done".equals(row.optString("phase")))return row;}
  else{if(row!=null&&!"done".equals(row.optString("phase")))throw new IOException("unfinished goal");row=new JSONObject().put("id",UUID.randomUUID().toString().replace("-","")).put("goal_sha",plan.getString("goal_sha")).put("project",plan.getString("project")).put("plan_sha",plan.getString("plan_sha")).put("ids",planIds).put("next",0).put("attempts",0).put("reports",new JSONArray());state(store,row,"ready","",null);}
  if(row.getInt("attempts")>=MAX_ATTEMPTS)return state(store,row,"blocked","attempt_limit",null);
  row.put("attempts",row.getInt("attempts")+1);state(store,row,"ready","",null);long deadline=clock.millis()+budget;
  while(row.getInt("next")<steps.length()){
   if(cancel.requested())return state(store,row,"paused","cancelled",null);if(clock.millis()>=deadline)return state(store,row,"paused","budget",null);
   int i=row.getInt("next");JSONObject step=steps.getJSONObject(i);state(store,row,"running","",planIds.get(i));progress.update(i+1,steps.length());
   if(cancel.requested())return state(store,row,"paused","cancelled",null);if(clock.millis()>=deadline)return state(store,row,"paused","budget",null);
   JSONObject result=null;boolean ok=false;try{result=adapter.execute(new JSONObject(canonical(step)));ok=validateResult.check(step,result)&&equal(result.opt("id"),planIds.get(i))&&"verified".equals(result.optString("status"))&&verify.check(new JSONObject(canonical(step)),result)&&canonical(result).getBytes(StandardCharsets.UTF_8).length<=3000;}catch(Exception failed){}if(!ok)return state(store,row,"blocked","unverified",null);
   row.getJSONArray("reports").put(new JSONObject().put("result",result).put("sha",digest(result)));row.put("next",i+1);state(store,row,i+1==steps.length()?"done":"ready","",null);
  }return row;
 }
}
