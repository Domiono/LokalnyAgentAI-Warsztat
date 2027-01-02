package pl.localagent.ai;
import android.content.SharedPreferences;
import org.json.*;
import java.io.*;
import java.util.*;
import java.util.function.LongSupplier;
import static pl.localagent.ai.Portable070.*;

/** Optional host-only conversation frame. No model or tool dispatch. Native UI HOLD. */
final class NativeTurnFrame070 {
 static final String KEY="conversation_frame070_HOLD",GEN="conversation_frame_generation070_HOLD",ENABLED="conversation_frame_enabled070_HOLD";
 static final String DOMAIN="BobAI/conversation-frame070/1\u0000";
 static final String HOLD="Nie potwierdziłem zakresu rozmowy. Niczego nie wykonuję.";
 private final SharedPreferences prefs;
 private final AndroidReadState070 state;
 private final NativeReadPilot070 host;
 private final Auth auth;
 private final LongSupplier now;
 // Single host owner worker; caller must use its existing stop/busy gate.
 NativeTurnFrame070(AndroidReadState070 state,NativeReadPilot070 host,Auth auth,LongSupplier now){
  if(state==null||host==null||auth==null||now==null||!DOMAIN.equals(auth.domain))throw new IllegalArgumentException("scope");
  this.state=state;this.host=host;this.prefs=state.prefs;this.auth=auth;this.now=now;
 }
 static NativeTurnFrame070 protectedHost(AndroidReadState070 state,NativeReadPilot070 host)throws Exception{
  // Existing native pilot protected alias only; never generate a missing key.
  Auth live=PilotKeys070.live(false);
  return new NativeTurnFrame070(state,host,new Auth(live.provider,DOMAIN),()->System.currentTimeMillis()/1000);
 }
 static String id(){return UUID.randomUUID().toString().replace("-","");}
 static boolean nonce(Object s){return s instanceof String&&((String)s).matches("[a-f0-9]{32}");}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 void require(boolean explicit)throws Exception{need(explicit&&prefs.getBoolean(ENABLED,false)&&prefs.getBoolean(NativeReadPilot070.ENABLED,false));}
 /** Explicit initial opt-in, using existing protected auth. Never recover unsigned frame. */
 void enable(boolean explicit)throws Exception{synchronized(prefs){
  need(explicit&&prefs.getBoolean(NativeReadPilot070.ENABLED,false));
  if(prefs.contains(KEY)||prefs.contains(GEN)){need(nonce(prefs.getString(GEN,null)));if(prefs.contains(KEY))load();}
  else need(prefs.edit().putString(GEN,id()).commit());
  need(prefs.edit().putBoolean(ENABLED,true).commit());
 }}
 /** Host integration must call on each ordinary ingress/clear/project change.
  * Same commit as new history and generation; no ABA of identical history. */
 void rotateIngress(JSONArray history,boolean explicit)throws Exception{synchronized(prefs){
  require(explicit);
  String raw=history.toString();boundedHistory(raw);
  need(prefs.edit().putString("chat_history",raw).putString(GEN,id()).remove(KEY)
      .remove(NativeReadPilot070.ACTIVE).remove(NativeReadPilot070.CHECKPOINT).commit());
 }}
 static void boundedHistory(String raw)throws Exception{
  need(raw!=null&&raw.length()<=400000&&utf8(raw).length<=1600000);
 }
 static class Context {
  final String historySha,generation;final Map<String,Object> binding;final String payload;
  Context(String h,String g,Map<String,Object>b,String p){historySha=h;generation=g;binding=b;payload=p;}
 }
 Context context()throws Exception{
  String raw=prefs.getString("chat_history","[]"),generation=prefs.getString(GEN,null);
  need(nonce(generation));boundedHistory(raw);
  JSONArray h=new JSONArray(raw);need(h.length()<=40);
  String hash=NativeReadPilot070.strHash(raw);
  try{if(NativeHealth074.mode(state.load()))return new Context(hash,generation,map("kind","unbound"),null);}catch(Exception ignored){}
  JSONObject last=AndroidReadState070.last(h),a=last==null?null:last.optJSONObject("anchor");
  JSONObject healthUser=last!=null&&"user".equals(last.optString("role"))?last:h.optJSONObject(h.length()-2);
  if(healthUser!=null&&healthUser.optBoolean("pilot074_health",false))return new Context(hash,generation,map("kind","unbound"),null);
  if(last!=null&&"assistant".equals(last.optString("role"))&&a!=null&&NativeReadPilot070.KIND.equals(a.optString("kind"))){
   try{
    Map<String,Object>x=state.load();
    NativeReadPilot070.Prepared p=state.current(h,host,x);
    Map<String,Object>r=Runner070.read(state.store(x).load(),p.plan,p.reg,state.runAuth);
    Map<String,Object>v=NativeReadPilot070.view(r,true);
    Map<String,Object>expected=map("kind",NativeReadPilot070.KIND,"project",x.get("project"),"session",x.get("session"),"execution_sha",x.get("execution_sha"),"receipt_sha",v.get("receipt_sha"),"status","verified");
    need("done".equals(r.get("phase"))&&"verified".equals(v.get("status"))&&same(parse(a.toString()),expected)&&s(v,"answer").equals(last.optString("content")));
    return new Context(hash,generation,map("kind","signed_local_read","session",x.get("session"),"execution_sha",x.get("execution_sha"),"receipt_sha",v.get("receipt_sha")),s(v,"answer"));
   }catch(Exception ignored){/* no trusted read evidence; never infer from anchor */}
  }
  if(last!=null&&("user".equals(last.optString("role"))||"assistant".equals(last.optString("role"))&&a!=null&&"interrupted_generation".equals(a.optString("kind")))){
   JSONObject u="user".equals(last.optString("role"))?last:h.optJSONObject(h.length()-2);
   if(u!=null&&"user".equals(u.optString("role"))&&GoalFlow068.validText(u.optString("content"))){
    String draft=u.optString("content");return new Context(hash,generation,map("kind","interrupted_draft","user_sha",NativeReadPilot070.strHash(draft)),draft);
   }
  }
  return new Context(hash,generation,map("kind","unbound"),null);
 }
 Map<String,Object> load()throws Exception{
  String raw=prefs.getString(KEY,null);
  Map<String,Object>x=auth.open(raw);
  need(keys(x,"version","id","project","draft_sha","history_sha","generation","binding","phase","chosen","expires")&&n(x,"version")==1&&nonce(x.get("id"))&&nonce(x.get("generation"))&&sha(x.get("project"))&&sha(x.get("draft_sha"))&&sha(x.get("history_sha"))&&one(x.get("phase"),"offered","new_selected","consumed","cancelled")&&x.get("binding") instanceof Map);
  n(x,"expires");Map<String,Object>b=obj(x.get("binding"));
  need(keys(b,"kind")&&"unbound".equals(b.get("kind"))||keys(b,"kind","user_sha")&&"interrupted_draft".equals(b.get("kind"))&&sha(b.get("user_sha"))||keys(b,"kind","session","execution_sha","receipt_sha")&&"signed_local_read".equals(b.get("kind"))&&nonce(b.get("session"))&&sha(b.get("execution_sha"))&&sha(b.get("receipt_sha")));
  return x;
 }
 Context current(Map<String,Object>x,String draft)throws Exception{
  need(GoalFlow068.validText(draft)&&host.project.equals(x.get("project"))&&NativeReadPilot070.strHash(draft).equals(x.get("draft_sha"))&&now.getAsLong()<=n(x,"expires"));
  Context c=context();need(c.historySha.equals(x.get("history_sha"))&&c.generation.equals(x.get("generation"))&&same(c.binding,x.get("binding")));return c;
 }
 Map<String,Object> view(Map<String,Object>x)throws Exception{
  String kind=s(obj(x.get("binding")),"kind");List<Object> options=new ArrayList<>();options.add("new");
  String question="Nie mam potwierdzonego wyniku do kontynuacji. Zaczynamy nowe zadanie?";
  if(kind.equals("signed_local_read")){options.add("continue");question="Nowe zadanie czy poprzedni potwierdzony wynik?";}
  if(kind.equals("interrupted_draft")){options.add("retry");question="Nowe zadanie czy wracamy do przerwanego polecenia?";}
  options.add("cancel");
  return map("status",x.get("phase"),"token",x.get("id"),"question",question,"choices",options,"binding",kind,"source_read",false,"network",false);
 }
 Map<String,Object> offer(String draft,boolean explicit)throws Exception{synchronized(prefs){
  require(explicit);need(GoalFlow068.validText(draft));
  if(prefs.contains(KEY))load(); // malformed retained frame never silently adopted
  Context c=context();
  Map<String,Object>x=map("version",1L,"id",id(),"project",host.project,"draft_sha",NativeReadPilot070.strHash(draft),"history_sha",c.historySha,"generation",c.generation,"binding",c.binding,"phase","offered","chosen",null,"expires",now.getAsLong()+300);
  need(prefs.edit().putString(KEY,auth.seal(x)).commit());return view(x);
 }}
 Map<String,Object> restore(String draft,boolean explicit)throws Exception{synchronized(prefs){
  require(explicit);Map<String,Object>x=load();need(one(x.get("phase"),"offered","new_selected"));current(x,draft);
  if("new_selected".equals(x.get("phase")))return map("status","new_selected","token",x.get("id"),"draft",draft,"performed",false,"source_read",false,"network",false);
  return view(x);
 }}
 Map<String,Object> choose(String token,String draft,String choice,boolean explicit)throws Exception{synchronized(prefs){
  require(explicit);Map<String,Object>x=load();need("offered".equals(x.get("phase"))&&Objects.equals(token,x.get("id"))&&one(choice,"new","continue","retry","cancel"));
  Context c=current(x,draft);String kind=s(c.binding,"kind");
  need(!"continue".equals(choice)||"signed_local_read".equals(kind));need(!"retry".equals(choice)||"interrupted_draft".equals(kind));
  Map<String,Object>next=copy(x);next.put("chosen",choice);next.put("phase","new".equals(choice)?"new_selected":"cancel".equals(choice)?"cancelled":"consumed");
  SharedPreferences.Editor edit=prefs.edit();
  if(one(choice,"new","cancel")&&"signed_local_read".equals(kind)){
   // Only the exact authenticated read owner bound to this frame is retired.
   // Unbound/interrupted choices never delete an unrelated retained journal.
   need(Objects.equals(state.load().get("session"),c.binding.get("session")));
   next.put("binding",map("kind","unbound"));
   edit.remove(NativeReadPilot070.ACTIVE).remove(NativeReadPilot070.CHECKPOINT);
  }
  need(edit.putString(KEY,auth.seal(next)).commit());
  current(next,draft);
  Map<String,Object>result=map("token",token,"performed",false,"source_read",false,"network",false);
  if("continue".equals(choice)){result.put("status","historical_evidence");result.put("receipt_sha",c.binding.get("receipt_sha"));result.put("answer","Poprzedni potwierdzony wynik (nie sprawdzałem go ponownie):\n"+c.payload);}
  else if("retry".equals(choice)){result.put("status","retry_draft");result.put("draft",c.payload);}
  else if("new".equals(choice)){result.put("status","new_draft");result.put("draft",draft);}
  else result.put("status","cancelled");
  return result;
 }}
 /** Existing native typed parser validates scope; caller may only render preview.
  * Separate existing explicit AndroidReadState.begin/run required. */
 NativeReadPilot070.Prepared prepareRead(String token,String draft,String criteria,boolean explicit)throws Exception{synchronized(prefs){
  require(explicit);Map<String,Object>x=load();need("new_selected".equals(x.get("phase"))&&Objects.equals(token,x.get("id")));current(x,draft);
  NativeReadPilot070.Prepared p=host.prepare(draft,criteria);
  x.put("phase","consumed");need(prefs.edit().putString(KEY,auth.seal(x)).commit());
  current(x,draft);return p;
 }}
}
