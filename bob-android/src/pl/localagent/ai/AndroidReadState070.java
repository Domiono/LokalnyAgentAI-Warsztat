package pl.localagent.ai;
import android.content.SharedPreferences;import org.json.*;import java.io.*;import java.util.*;
import static pl.localagent.ai.Portable070.*;
/** App-private single-worker state; signed scope and exact chat turn. */
final class AndroidReadState070{
 final SharedPreferences prefs;final Auth scopeAuth,runAuth;
 AndroidReadState070(SharedPreferences p,Auth scope,Auth run){prefs=p;scopeAuth=scope;runAuth=run;}
 static boolean retained(SharedPreferences p){return p.contains(NativeReadPilot070.ACTIVE)||p.contains(NativeReadPilot070.CHECKPOINT);}
 static boolean revoke(SharedPreferences p){synchronized(p){return p.edit().remove(NativeReadPilot070.ACTIVE).remove(NativeReadPilot070.CHECKPOINT).commit();}}
 Runner070.Storage store(Map<String,Object> scope)throws Exception{final String expected=scopeAuth.seal(scope);return new Runner070.Storage(){
  public String load(){synchronized(prefs){return prefs.getString(NativeReadPilot070.CHECKPOINT,null);}}
  public boolean cas(String old,String next)throws Exception{synchronized(prefs){
   if(!Objects.equals(old,load())||!expected.equals(prefs.getString(NativeReadPilot070.ACTIVE,null)))return false;
   if(!prefs.edit().putString(NativeReadPilot070.CHECKPOINT,next).commit()){if(NativeHealth074.mode(scope))NativeHealthState074.deny(prefs);throw new IOException("Nie potwierdzono trwałego zapisu kroku");}
   return true;
  }}
 };}
 static JSONObject last(JSONArray h){return h.optJSONObject(h.length()-1);}
 static String request(NativeReadPilot070.Prepared p){return p.fresh||p.health?p.read:p.read+"\n"+p.criteria;}
 static Map<String,Object> parseScope(Auth auth,String raw)throws Exception{
  Map<String,Object>x=auth.open(raw);
  boolean old=keys(x,"session","project","request_sha","read_length","spec","execution_sha","phase"),fresh=keys(x,"session","project","request_sha","read_length","spec","execution_sha","phase","mode")&&"fresh_criteria".equals(x.get("mode"));
  boolean health=NativeHealth074.mode(x)&&(keys(x,"session","project","request_sha","read_length","spec","execution_sha","phase","mode")||keys(x,"session","project","request_sha","read_length","spec","execution_sha","phase","mode",NativeHealth074.FINAL)&&sha(x.get(NativeHealth074.FINAL)));
  if(!(old||fresh||health)||!s(x,"session").matches("[a-f0-9]{32}")||!sha(x.get("project"))||!sha(x.get("request_sha"))||!sha(x.get("execution_sha"))||n(x,"read_length")<1||n(x,"read_length")>1600||!"approved".equals(x.get("phase")))throw new IOException(NativeReadPilot070.HOLD);
  return x;
 }
 Map<String,Object> load()throws Exception{return parseScope(scopeAuth,prefs.getString(NativeReadPilot070.ACTIVE,null));}
 static Map<String,Object> scope(NativeReadPilot070.Prepared p)throws Exception{Map<String,Object>x=map("session",UUID.randomUUID().toString().replace("-",""),"project",p.spec.get("project"),"request_sha",NativeReadPilot070.strHash(request(p)),"read_length",(long)p.read.length(),"spec",p.spec,"execution_sha",p.plan.get("execution_sha"),"phase","approved");if(p.fresh)x.put("mode","fresh_criteria");else if(p.health)x.put("mode",NativeHealth074.MODE);return x;}
 JSONArray begin(JSONArray history,NativeReadPilot070.Prepared p)throws Exception{
  synchronized(prefs){
   if(!prefs.getBoolean(NativeReadPilot070.ENABLED,false))throw new IOException(NativeReadPilot070.HOLD);
   Map<String,Object>x=scope(p);JSONArray next=ChatProtocol.append(history,"user",request(p));last(next).put("pilot070_turn",x.get("session"));if(p.health)last(next).put("pilot074_health",true);
   if(!prefs.edit().putString(NativeReadPilot070.ACTIVE,scopeAuth.seal(x)).remove(NativeReadPilot070.CHECKPOINT).putString("chat_history",next.toString()).commit())throw new IOException("Nie potwierdzono zapisu wybranego planu");
   return next;
  }
 }
 static JSONObject sourceRow(JSONArray h,Map<String,Object>x,boolean allowResult)throws Exception{
  JSONObject row=last(h);if(row==null)throw new IOException(NativeReadPilot070.HOLD);
  if(NativeHealth074.mode(x)&&x.containsKey(NativeHealth074.FINAL)){
   JSONObject a=row.optJSONObject("anchor");if(!allowResult||!"assistant".equals(row.optString("role"))||a==null||!x.get(NativeHealth074.FINAL).equals(a.optString("receipt_sha")))throw new IOException(NativeReadPilot070.HOLD);
  }
  if(allowResult&&"assistant".equals(row.optString("role"))){JSONObject anchor=row.optJSONObject("anchor");if(anchor==null||!NativeReadPilot070.KIND.equals(anchor.optString("kind"))||!x.get("session").equals(anchor.optString("session"))||!x.get("execution_sha").equals(anchor.optString("execution_sha")))throw new IOException(NativeReadPilot070.HOLD);row=h.optJSONObject(h.length()-2);}
  if(row==null||!"user".equals(row.optString("role"))||NativeHealth074.mode(x)&&!row.optBoolean("pilot074_health",false)||!x.get("session").equals(row.optString("pilot070_turn"))||!x.get("request_sha").equals(NativeReadPilot070.strHash(row.optString("content"))))throw new IOException(NativeReadPilot070.HOLD);
  return row;
 }
 NativeReadPilot070.Prepared current(JSONArray history,NativeReadPilot070 host,Map<String,Object>x)throws Exception{
  if(!prefs.getBoolean(NativeReadPilot070.ENABLED,false)||!host.project.equals(x.get("project"))||!same(load(),x))throw new IOException(NativeReadPilot070.HOLD);
  JSONObject user=sourceRow(history,x,true);String text=user.getString("content");int pos=(int)n(x,"read_length");
  NativeReadPilot070.Prepared p;
  if(NativeHealth074.mode(x)){if(!NativeHealthState074.usable(prefs)||pos!=text.length())throw new IOException(NativeReadPilot070.HOLD);p=host.restoreHealth(text,obj(x.get("spec")));}
  else if("fresh_criteria".equals(x.get("mode"))){if(pos!=text.length())throw new IOException(NativeReadPilot070.HOLD);p=host.prepareCurrent(text,true);}
  else{if(pos>=text.length()||text.charAt(pos)!='\n')throw new IOException(NativeReadPilot070.HOLD);p=host.prepare(text.substring(0,pos),text.substring(pos+1));}
  if(!same(p.spec,x.get("spec"))||!p.plan.get("execution_sha").equals(x.get("execution_sha")))throw new IOException(NativeReadPilot070.HOLD);return p;
 }
 Map<String,Object> run(JSONArray history,NativeReadPilot070 host,Map<String,Object>x,java.util.function.BooleanSupplier cancel,Runner070.Progress progress)throws Exception{
  NativeReadPilot070.Prepared p=current(history,host,x);Runner070.Storage s=store(x);
  return Runner070.run(p.plan,p.plan,p.reg,s,runAuth,s.load()!=null,()->cancel.getAsBoolean()||p.health&&p.fatal.get(),progress,()->android.os.SystemClock.elapsedRealtime());
 }
 /** Worker-side immutable publication proof. Never holds prefs monitor across provider queries. */
 static final class Publication {
  private final AndroidReadState070 owner;private final NativeReadPilot070 host;private final Map<String,String> identities;private final String active,checkpoint,history,next;
  private Publication(AndroidReadState070 owner,NativeReadPilot070 host,Map<String,String> identities,String active,String checkpoint,String history,String next){this.owner=owner;this.host=host;this.identities=Collections.unmodifiableMap(new LinkedHashMap<>(identities));this.active=active;this.checkpoint=checkpoint;this.history=history;this.next=next;}
 }
 Publication preparePublication(JSONArray history,NativeReadPilot070 host,Map<String,Object>x,Map<String,Object>result)throws Exception{
  if(NativeHealth074.mode(x)||!"done".equals(result.get("phase")))throw new IOException(NativeReadPilot070.HOLD);
  final String active,checkpoint,before=history.toString();
  synchronized(prefs){
   active=prefs.getString(NativeReadPilot070.ACTIVE,null);checkpoint=prefs.getString(NativeReadPilot070.CHECKPOINT,null);
   if(active==null||checkpoint==null||!prefs.getBoolean(NativeReadPilot070.ENABLED,false)||!before.equals(prefs.getString("chat_history",null)))throw new IOException(NativeReadPilot070.HOLD);
  }
  if(!same(parseScope(scopeAuth,active),x))throw new IOException(NativeReadPilot070.HOLD);
  // All original typed scope, provider availability, signed result and report verification.
  NativeReadPilot070.Prepared p=current(history,host,x);
  if(!same(Runner070.read(checkpoint,p.plan,p.reg,runAuth),result))throw new IOException(NativeReadPilot070.HOLD);
  Map<String,Object>v=NativeReadPilot070.view(result,true);
  JSONObject anchor=new JSONObject().put("kind",NativeReadPilot070.KIND).put("project",x.get("project")).put("session",x.get("session")).put("execution_sha",x.get("execution_sha")).put("receipt_sha",v.get("receipt_sha")).put("status",v.get("status"));
  JSONObject old=last(history);JSONArray next;
  if("assistant".equals(old.optString("role"))){if(!same(parse(old.getJSONObject("anchor").toString()),parse(anchor.toString()))||!v.get("answer").equals(old.optString("content")))throw new IOException(NativeReadPilot070.HOLD);next=history;}
  else{next=ChatProtocol.append(history,"assistant",s(v,"answer"));last(next).put("anchor",anchor);}
  Map<String,String> identities=new LinkedHashMap<>();
  for(Object raw:Runner070.steps(p.plan)){String path=s(obj(obj(raw).get("args")),"path");if(!identities.containsKey(path)){String ident=host.source.publicationIdentity(path);if(ident==null||ident.isEmpty())throw new IOException(NativeReadPilot070.HOLD);identities.put(path,ident);}}
  if(identities.isEmpty()||identities.size()>3)throw new IOException(NativeReadPilot070.HOLD);
  return new Publication(this,host,identities,active,checkpoint,before,next.toString());
 }
 /** UI-side one fresh identity query per source before exact compare-and-commit.
  * All original signed result verification ran on the worker; no byte read or inference.
  * No prefs monitor held across provider calls. The result remains historical. */
 JSONArray commitPublication(JSONArray history,Publication proof)throws Exception{
  if(proof==null||proof.owner!=this)throw new IOException(NativeReadPilot070.HOLD);
  for(Map.Entry<String,String> entry:proof.identities.entrySet())if(!entry.getValue().equals(proof.host.source.publicationIdentity(entry.getKey())))throw new IOException(NativeReadPilot070.HOLD);
  synchronized(prefs){
  if(proof==null||proof.owner!=this||!prefs.getBoolean(NativeReadPilot070.ENABLED,false)||
     !proof.history.equals(history.toString())||!proof.history.equals(prefs.getString("chat_history",null))||
     !proof.active.equals(prefs.getString(NativeReadPilot070.ACTIVE,null))||!proof.checkpoint.equals(prefs.getString(NativeReadPilot070.CHECKPOINT,null)))throw new IOException(NativeReadPilot070.HOLD);
  if(proof.next.equals(proof.history))return history;
  JSONArray next=new JSONArray(proof.next);
  if(!prefs.edit().putString("chat_history",proof.next).commit())throw new IOException("Nie potwierdzono zapisu wyniku");
  return next;
 }}
 JSONArray publish(JSONArray history,NativeReadPilot070 host,Map<String,Object>x,Map<String,Object>result)throws Exception{synchronized(prefs){
  if(NativeHealth074.mode(x)||!"done".equals(result.get("phase"))||!same(load(),x))throw new IOException(NativeReadPilot070.HOLD);
  NativeReadPilot070.Prepared p=current(history,host,x);
  if(!same(Runner070.read(store(x).load(),p.plan,p.reg,runAuth),result))throw new IOException(NativeReadPilot070.HOLD);
  Map<String,Object>v=NativeReadPilot070.view(result,true);
  JSONObject anchor=new JSONObject().put("kind",NativeReadPilot070.KIND).put("project",x.get("project")).put("session",x.get("session")).put("execution_sha",x.get("execution_sha")).put("receipt_sha",v.get("receipt_sha")).put("status",v.get("status"));
  JSONObject old=last(history);
  if("assistant".equals(old.optString("role"))){if(!same(parse(old.getJSONObject("anchor").toString()),parse(anchor.toString()))||!v.get("answer").equals(old.optString("content")))throw new IOException(NativeReadPilot070.HOLD);return history;}
  JSONArray next=ChatProtocol.append(history,"assistant",s(v,"answer"));last(next).put("anchor",anchor);
  if(!prefs.edit().putString("chat_history",next.toString()).commit())throw new IOException("Nie potwierdzono zapisu wyniku");
  return next;
 }}
}
