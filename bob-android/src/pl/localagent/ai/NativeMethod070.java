package pl.localagent.ai;
import android.content.Context;import org.json.*;import java.io.*;import java.util.*;import java.util.function.*;
import static pl.localagent.ai.Portable070.*;
/** Optional actual Android read-pilot memory adapter. Host owns UI worker and lifecycle. */
final class NativeMethod070 implements AutoCloseable{
 final PrivateExperience070 storage;final AndroidReadState070 state;final NativeReadPilot070 host;
 final Supplier<JSONArray> history;final Supplier<String> generation;final ExperienceBank070.CurrentProject project;
 ExperienceBank070 bank;ExperienceUi070 ui;String challengeContext;
 NativeMethod070(Context context,boolean gate,AndroidReadState070 state,NativeReadPilot070 host,Supplier<JSONArray> history,Supplier<String> generation,ExperienceBank070.CurrentProject project)throws Exception{
  storage=new PrivateExperience070(context,gate);this.state=state;this.host=host;this.history=history;this.generation=generation;this.project=project;reset();
 }
 String status(){String s=storage.status();return "enabled".equals(s)&&(bank==null||bank.listCurrent()==null)?"unavailable":s;}
 synchronized boolean enable(boolean explicit)throws Exception{if(!explicit||state==null||host==null||!host.project.equals(project.project()))return false;boolean ok=storage.optIn(true);reset();return ok&&bank!=null;}
 synchronized boolean erase(boolean explicit)throws Exception{if(!explicit)return false;bank=null;ui=null;challengeContext=null;return storage.erase(true);}
 String context()throws Exception{
  String p=project.project(),g=generation.get();if(p==null||g==null)throw new IOException("scope");
  return digest(map("project",p,"generation",g,"history",history.get().toString()));
 }
 synchronized void reset(){
  challengeContext=null;bank=null;ui=null;
  try{if(state!=null&&host!=null&&host.project.equals(project.project())&&"enabled".equals(storage.status())){
   bank=storage.bank(state.runAuth,()->System.currentTimeMillis()/1000L,(b,r)->fresh(b,r),project);ui=new ExperienceUi070(bank,true);
  }}catch(Exception ignored){}
 }
 boolean fresh(ExperienceBank070.Bound b,Map<String,Object> row)throws Exception{
  List<Object> steps=Runner070.steps(b.plan),rs=arr(row.get("steps"));
  for(int i=0;i<steps.size();i++){Map<String,Object>s=obj(steps.get(i));if("inspect_receipt".equals(s.get("tool")))continue;
   String path=s(obj(s.get("args")),"path"),tool=s(s,"tool");byte[] raw=host.source.read(path);
   if(raw.length>4*1024*1024)return false;
   String h=digestBytes(raw),msg=NativeReadPilot070.report(tool,raw);
   Map<String,Object>r=obj(obj(rs.get(i)).get("result"));Map<String,Object>e=obj(r.get("evidence"));
   if(!h.equals(e.get("source_sha"))||!msg.equals(r.get("message"))||!digest(msg).equals(e.get("report_sha"))||!h.equals(digestBytes(host.source.read(path))))return false;
  }return true;
 }
 static final class Verified{
  final NativeReadPilot070.Prepared plan;final Map<String,Object>scope;final String raw,context;
  Verified(NativeReadPilot070.Prepared p,Map<String,Object>s,String raw,String context){plan=p;scope=s;this.raw=raw;this.context=context;}
 }
 Verified current()throws Exception{
  if(state==null||host==null||!host.project.equals(project.project()))throw new IOException("scope");
  String before=context();JSONArray h=new JSONArray(history.get().toString());
  if(!h.toString().equals(state.prefs.getString("chat_history","[]")))throw new IOException("history changed");
  Map<String,Object>x=state.load();if(NativeHealth074.mode(x))throw new IOException("health not eligible");NativeReadPilot070.Prepared p=state.current(h,host,x);String raw=state.store(x).load();
  Map<String,Object>row=Runner070.read(raw,p.plan,p.reg,state.runAuth);
  if(!"done".equals(row.get("phase")))throw new IOException("incomplete");
  for(Object z:arr(row.get("steps")))if(!"verified".equals(obj(z).get("status")))throw new IOException("not verified");
  Map<String,Object>view=NativeReadPilot070.view(row,true);JSONObject last=AndroidReadState070.last(h),a=last==null?null:last.optJSONObject("anchor");
  if(last==null||!"assistant".equals(last.optString("role"))||a==null||!view.get("answer").equals(last.optString("content"))||
    !same(parse(a.toString()),map("kind",NativeReadPilot070.KIND,"project",x.get("project"),"session",x.get("session"),"execution_sha",x.get("execution_sha"),"receipt_sha",view.get("receipt_sha"),"status","verified")))throw new IOException("unpresented");
  if(!before.equals(context())||!same(state.load(),x)||!raw.equals(state.store(x).load()))throw new IOException("changed");
  return new Verified(p,x,raw,before);
 }
 synchronized Map<String,Object> offer(){
  reset();if(ui==null)return null;
  try{Verified v=current();
   ExperienceBank070.AtomicText cp=new ExperienceBank070.AtomicText(){
    public String load()throws Exception{Verified now=current();return v.context.equals(now.context)&&same(v.scope,now.scope)&&v.raw.equals(now.raw)?now.raw:null;}
    public boolean cas(String old,String next){return false;}
   };
   ExperienceBank070.Bound b=ExperienceBank070.Bound.host(v.plan.plan,v.plan.plan,v.plan.reg,project,cp,true);
   Map<String,Object>m=ui.offer(b,v.raw);if(m!=null)challengeContext=v.context;return m;
  }catch(Exception e){reset();return null;}
 }
 synchronized String learn(boolean explicit){
  String expected=challengeContext;challengeContext=null;
  try{if(!explicit||ui==null||expected==null||!expected.equals(context()))return null;return ui.learn(true);}catch(Exception e){return null;}finally{reset();}
 }
 synchronized Map<String,Object> list(){
  reset();if(ui==null)return map("state","disabled".equals(status())?"disabled":"unavailable","rows",new ArrayList<>());
  Map<String,Object>m=ui.list();try{if("ready".equals(m.get("state")))challengeContext=context();return m;}catch(Exception e){reset();return map("state","unavailable","rows",new ArrayList<>());}
 }
 synchronized boolean manage(String id,String op,boolean explicit){
  String expected=challengeContext;challengeContext=null;
  try{return explicit&&ui!=null&&expected!=null&&expected.equals(context())&&ui.manage(id,op,true);}catch(Exception e){return false;}finally{reset();}
 }
 /** Called ONLY after ordinary current host prepare. No read/approval/dispatch. */
 synchronized boolean preview(NativeReadPilot070.Prepared p){
  if(p==null||p.health)return false;
  reset();if(bank==null||p==null)return false;
  try{
   ExperienceBank070.Bound b=ExperienceBank070.Bound.host(p.plan,p.plan,p.reg,project,new ExperienceBank070.AtomicText(){public String load(){return null;}public boolean cas(String old,String next){return false;}},true);
   return b!=null&&bank.preview(b)!=null;
  }catch(Exception e){return false;}finally{reset();}
 }
 public synchronized void close(){bank=null;ui=null;challengeContext=null;storage.close();}
}
