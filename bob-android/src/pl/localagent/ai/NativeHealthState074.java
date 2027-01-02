package pl.localagent.ai;
import android.content.SharedPreferences;import org.json.*;import java.io.*;import java.util.*;import java.util.concurrent.atomic.AtomicBoolean;import java.util.function.*;
import static pl.localagent.ai.Portable070.*;
/** Same private ACTIVE and CHECKPOINT; no extra preference, key or scheduler. */
final class NativeHealthState074 {
 private final AndroidReadState070 state;private final NativeReadPilot070 host;private final LongSupplier now;
 // Failed synchronous commit may have changed Android's in-memory preference map.
 // Hold this prefs instance until process recreation; no durable hidden flag.
 private static final Set<SharedPreferences> unusable=Collections.newSetFromMap(new IdentityHashMap<>());
 static synchronized boolean usable(SharedPreferences p){return !unusable.contains(p);}
 static synchronized void deny(SharedPreferences p){unusable.add(p);}
 NativeHealthState074(AndroidReadState070 state,NativeReadPilot070 host,LongSupplier now){this.state=state;this.host=host;this.now=now;}
 private void require(boolean explicit)throws Exception{if(!explicit||!usable(state.prefs)||!host.source.healthOwner()||!state.prefs.getBoolean(NativeReadPilot070.ENABLED,false))throw new IOException(NativeReadPilot070.HOLD);}
 private void commit(SharedPreferences.Editor editor)throws Exception{if(!editor.commit()){deny(state.prefs);throw new IOException("Nie potwierdzono trwałego zapisu");}}
 JSONArray begin(JSONArray history,NativeReadPilot070.Prepared reviewed,boolean explicit)throws Exception{
  require(explicit);if(!reviewed.health)throw new IOException("mode");
  NativeReadPilot070.Prepared current=host.prepareHealth(reviewed.read,true);
  if(!same(current.plan,reviewed.plan)||!same(current.spec,reviewed.spec))throw new IOException("scope");
  synchronized(state.prefs){if(!history.toString().equals(state.prefs.getString("chat_history","[]")))throw new IOException("history");require(explicit);
   try{return state.begin(history,reviewed);}catch(IOException e){deny(state.prefs);throw e;}
  }
 }
 static final class Snapshot {
  final NativeHealthState074 owner;final String active,raw,history;final Map<String,Object>scope,row;final NativeReadPilot070.Prepared prepared;
  Snapshot(NativeHealthState074 owner,String a,String r,String h,Map<String,Object>x,Map<String,Object>v,NativeReadPilot070.Prepared p){this.owner=owner;active=a;raw=r;history=h;scope=x;row=v;prepared=p;}
 }
 private Snapshot snapshot(JSONArray history)throws Exception{
  require(true);String active,raw,h=history.toString();
  synchronized(state.prefs){active=state.prefs.getString(NativeReadPilot070.ACTIVE,null);raw=state.prefs.getString(NativeReadPilot070.CHECKPOINT,null);if(!h.equals(state.prefs.getString("chat_history","[]")))throw new IOException("history");}
  Map<String,Object>x=AndroidReadState070.parseScope(state.scopeAuth,active);
  if(!NativeHealth074.mode(x))throw new IOException("mode");
  NativeReadPilot070.Prepared p=state.current(history,host,x);Map<String,Object>r=Runner070.read(raw,p.plan,p.reg,state.runAuth);
  Snapshot s=new Snapshot(this,active,raw,h,x,r,p);
  synchronized(state.prefs){unchanged(history,s);}return s;
 }
 private void unchanged(JSONArray history,Snapshot s)throws Exception{
  require(true);
  if(s.owner!=this||!s.history.equals(history.toString())||!s.history.equals(state.prefs.getString("chat_history","[]"))||!s.active.equals(state.prefs.getString(NativeReadPilot070.ACTIVE,null))||!s.raw.equals(state.prefs.getString(NativeReadPilot070.CHECKPOINT,null)))throw new IOException("stale");
 }
 private boolean pending(JSONArray history,Snapshot s)throws Exception{
  if(s.scope.containsKey(NativeHealth074.FINAL)||!"done".equals(s.row.get("phase"))||!"user".equals(AndroidReadState070.last(history).optString("role")))return false;
  AndroidReadState070.sourceRow(history,s.scope,false);
  for(Object x:arr(s.row.get("steps")))if(!"verified".equals(obj(x).get("status")))return true;
  return false;
 }
 Map<String,Object> status(JSONArray h,boolean explicit)throws Exception{
  require(explicit);Snapshot s=snapshot(h);
  if(s.scope.containsKey(NativeHealth074.FINAL)){
   Map<String,Object>v=NativeHealth074.view(s.prepared,s.row,true);
   JSONObject last=AndroidReadState070.last(h),a=last.optJSONObject("anchor");
   if(!s.scope.get(NativeHealth074.FINAL).equals(v.get("receipt_sha"))||!same(parse(a.toString()),anchor(s,v))||!v.get("answer").equals(last.optString("content")))throw new IOException("final receipt");
   return v;
  }
  if(!"user".equals(AndroidReadState070.last(h).optString("role")))throw new IOException("unmarked presentation");
  if(pending(h,s))return NativeHealth074.view(s.prepared,s.row,false);
  if("done".equals(s.row.get("phase")))return map("status","awaiting_final","receipt_sha",digest(s.row),"answer","Potwierdzono odczyty; zapis końcowy oczekuje.");
  return NativeHealth074.view(s.prepared,s.row,false);
 }
 static final class Review{
  private final NativeHealthState074 owner;private final Snapshot snapshot;private final String action,id,token;private final long expires;private final AtomicBoolean used=new AtomicBoolean();
  final String label;
  private Review(NativeHealthState074 owner,Snapshot s,String action,String id,String token,long expires,String label){this.owner=owner;snapshot=s;this.action=action;this.id=id;this.token=token;this.expires=expires;this.label=label;}
 }
 private Map<String,Object> eligible(Snapshot s,String action,String id)throws Exception{
  if(one(action,"accept_partial","discard")){if(id!=null)throw new IOException("action");return null;}
  if(!"retry".equals(action)||id==null)throw new IOException("action");
  for(Object z:arr(s.row.get("steps"))){Map<String,Object>r=obj(z);if(id.equals(r.get("id"))&&one(r.get("status"),"failed","inconclusive")&&n(r,"attempts")>=1&&n(r,"attempts")<2)return r;}
  throw new IOException("retry");
 }
 private String retryPath(Snapshot s,String id,boolean check)throws Exception{
  for(Object raw:arr(s.prepared.spec.get("bindings"))){Map<String,Object>b=obj(raw);if(id.equals(b.get("id"))){String path=s(b,"path");if(check&&!b.get("identity").equals(host.source.healthIdentity(path)))throw new IOException("document changed");return path;}}
  throw new IOException("path");
 }
 Review review(JSONArray history,String receipt,String operation,String id,boolean explicit)throws Exception{
  require(explicit);Snapshot s=snapshot(history);if(!pending(history,s)||!digest(s.row).equals(receipt))throw new IOException("pending");
  eligible(s,operation,id);String label="retry".equals(operation)?retryPath(s,id,true):"accept_partial".equals(operation)?"Zapisz tylko pokazany częściowy wynik.":"Odrzuć pokazany plan.";
  long expires=now.getAsLong()+120000L;String token=state.scopeAuth.seal(map("operation",operation,"id",id,"active_sha",NativeReadPilot070.strHash(s.active),"run_sha",NativeReadPilot070.strHash(s.raw),"history_sha",NativeReadPilot070.strHash(s.history),"expires",expires,"nonce",UUID.randomUUID().toString()));
  return new Review(this,s,operation,id,token,expires,label);
 }
 static final class Selection{
  final String action;final JSONArray history;final Map<String,Object>scope;
  Selection(String a,JSONArray h,Map<String,Object>s){action=a;history=h;scope=s;}
 }
 static final class SelectionProof{
  final NativeHealthState074 owner;final Snapshot snapshot;final String action,id;final long expires;final AtomicBoolean used=new AtomicBoolean();
  private SelectionProof(NativeHealthState074 o,Snapshot s,String a,String i,long e){owner=o;snapshot=s;action=a;id=i;expires=e;}
 }
 SelectionProof prepareSelection(JSONArray history,Review v,boolean explicit)throws Exception{
  require(explicit);if(v==null||v.owner!=this||!v.used.compareAndSet(false,true)||now.getAsLong()>v.expires)throw new IOException("token");
  Snapshot s=v.snapshot;Map<String,Object>signed=state.scopeAuth.open(v.token);
  if(!v.action.equals(signed.get("operation"))||!Objects.equals(v.id,signed.get("id"))||!NativeReadPilot070.strHash(s.active).equals(signed.get("active_sha"))||!NativeReadPilot070.strHash(s.raw).equals(signed.get("run_sha"))||!NativeReadPilot070.strHash(s.history).equals(signed.get("history_sha")))throw new IOException("token");
  Snapshot current=snapshot(history);if(!s.active.equals(current.active)||!s.raw.equals(current.raw)||!s.history.equals(current.history)||!pending(history,current))throw new IOException("stale");
  eligible(s,v.action,v.id);
  if("retry".equals(v.action))retryPath(s,v.id,true);
  return new SelectionProof(this,s,v.action,v.id,v.expires);
 }
 Selection commitSelection(JSONArray history,SelectionProof v,boolean explicit)throws Exception{
  require(explicit);if(v==null||v.owner!=this||!v.used.compareAndSet(false,true)||now.getAsLong()>v.expires)throw new IOException("selection");
  Snapshot s=v.snapshot;Map<String,Object>selected=eligible(s,v.action,v.id);
  synchronized(state.prefs){
   unchanged(history,s);
   if("discard".equals(v.action)){commit(state.prefs.edit().remove(NativeReadPilot070.ACTIVE).remove(NativeReadPilot070.CHECKPOINT));return new Selection(v.action,history,null);}
   if("accept_partial".equals(v.action))return new Selection(v.action,finalizeLocked(history,s,true),s.scope);
   Map<String,Object>next=copy(s.row);
   for(Object z:arr(next.get("steps"))){Map<String,Object>x=obj(z);if(selected.get("id").equals(x.get("id"))){x.put("status","ready");x.put("reason","");x.put("result",null);x.put("sha",null);}}
   next.put("phase","paused");String sealed=state.runAuth.seal(next);Runner070.read(sealed,s.prepared.plan,s.prepared.reg,state.runAuth);
   commit(state.prefs.edit().putString(NativeReadPilot070.CHECKPOINT,sealed));return new Selection(v.action,history,s.scope);
  }
 }
 Selection select(JSONArray history,Review v,boolean explicit)throws Exception{return commitSelection(history,prepareSelection(history,v,explicit),explicit);}
 private Map<String,Object> anchor(Snapshot s,Map<String,Object>v){return map("kind",NativeReadPilot070.KIND,"project",s.scope.get("project"),"session",s.scope.get("session"),"execution_sha",s.scope.get("execution_sha"),"receipt_sha",v.get("receipt_sha"),"status",v.get("status"));}
 private JSONArray finalizeLocked(JSONArray h,Snapshot s,boolean partialExplicit)throws Exception{
  unchanged(h,s);
  if(!"done".equals(s.row.get("phase")))throw new IOException("not done");
  Map<String,Object>v=NativeHealth074.view(s.prepared,s.row,true),a=anchor(s,v);
  if("assistant".equals(AndroidReadState070.last(h).optString("role"))){
   JSONObject old=AndroidReadState070.last(h);
   if(!s.scope.containsKey(NativeHealth074.FINAL)||!s.scope.get(NativeHealth074.FINAL).equals(v.get("receipt_sha"))||!same(parse(old.getJSONObject("anchor").toString()),a)||!v.get("answer").equals(old.optString("content")))throw new IOException("immutable receipt");return h;
  }
  if(s.scope.containsKey(NativeHealth074.FINAL)||(!"verified".equals(v.get("status"))&&!partialExplicit))throw new IOException("pending");
  AndroidReadState070.sourceRow(h,s.scope,false);JSONArray next=ChatProtocol.append(h,"assistant",s(v,"answer"));AndroidReadState070.last(next).put("anchor",new JSONObject(canonical(a)));
  Map<String,Object>finalScope=copy(s.scope);finalScope.put(NativeHealth074.FINAL,v.get("receipt_sha"));
  commit(state.prefs.edit().putString(NativeReadPilot070.ACTIVE,state.scopeAuth.seal(finalScope)).putString("chat_history",next.toString()));return next;
 }
 // Worker proof only; UI commit sees the exact unchanged history/ACTIVE/checkpoint.
 Snapshot prepareFull(JSONArray h)throws Exception{
  Snapshot s=snapshot(h);if(!"done".equals(s.row.get("phase"))||!"verified".equals(NativeHealth074.view(s.prepared,s.row,true).get("status")))throw new IOException("pending");return s;
 }
 JSONArray commitFull(JSONArray h,Snapshot s,boolean explicit)throws Exception{
  require(explicit);synchronized(state.prefs){return finalizeLocked(h,s,false);}
 }
}
