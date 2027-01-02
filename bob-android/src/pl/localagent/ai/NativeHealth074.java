package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.concurrent.atomic.AtomicBoolean;
import static pl.localagent.ai.Portable070.*;
/** Exact explicit health-only plan; no model/ordinary router. */
final class NativeHealth074 {
 static final String MODE="exact_health074",FINAL="health_final_sha074";
 static final int CAP=4*1024*1024;
 static boolean mode(Map<String,Object>x){return x!=null&&MODE.equals(x.get("mode"));}
 static NativeReadPilot070.Prepared prepare(NativeReadPilot070 host,String body,Map<String,Object> retained,boolean explicit)throws Exception{
  if(!explicit||!host.source.healthOwner()||!GoalFlow068.validText(body))throw new IOException(NativeReadPilot070.HOLD);
  GoalFlow068.Goal goal=GoalFlow068.interpret(body);
  if(goal==null||!"health".equals(goal.mode)||goal.targets.size()<2||goal.targets.size()>6)throw new IOException(NativeReadPilot070.HOLD);
  List<GoalFlow068.Step> parsed=GoalFlow068.skeleton(goal,goal.targets);
  if(parsed==null||parsed.size()!=goal.targets.size())throw new IOException(NativeReadPilot070.HOLD);
  List<Object> steps=new ArrayList<>(),bindings=new ArrayList<>();Map<String,Object>deps=new LinkedHashMap<>();
  Map<String,Map<String,Object>> exact=new HashMap<>();Map<String,String>ids=new HashMap<>();
  Set<String> names=new HashSet<>();StringBuilder preview=new StringBuilder("Lokalny odczyt, bez zapisu i bez internetu.\n");
  List<Object> old=retained==null?null:arr(retained.get("bindings"));
  if(old!=null&&old.size()!=parsed.size())throw new IOException(NativeReadPilot070.HOLD);
  for(int i=0;i<parsed.size();i++){
   GoalFlow068.Step x=parsed.get(i);
   if(!NativeReadPilot070.validKind(x.kind)||!NativeReadPilot070.exactPath(x.path)||!x.path.equals(x.requested)||!goal.targets.get(i).equals(x.path)||!names.add(x.path.toLowerCase(Locale.ROOT)))throw new IOException(NativeReadPilot070.HOLD);
   String id="s"+(i+1),ident=old==null?host.source.healthIdentity(x.path):s(obj(old.get(i)),"identity");
   if(!sha(ident))throw new IOException(NativeReadPilot070.HOLD);
   Map<String,Object> binding=map("id",id,"path",x.path,"tool",x.kind,"identity",ident);
   if(old!=null&&!same(binding,old.get(i)))throw new IOException(NativeReadPilot070.HOLD);
   Map<String,Object>step=map("id",id,"tool",x.kind,"effect","local_read","args",map("path",x.path,"requested",x.path));
   bindings.add(binding);steps.add(step);deps.put(id,Collections.emptyList());exact.put(id,step);ids.put(id,ident);preview.append("Odczyt: ").append(x.path).append("\n");
  }
  Map<String,Object>spec=map("goal_sha",NativeReadPilot070.strHash(body),"project",host.project,"outcome","health_read","bindings",bindings);
  if(retained!=null&&!same(spec,retained))throw new IOException(NativeReadPilot070.HOLD);
  Map<String,Object>base=map("goal_sha",spec.get("goal_sha"),"project",host.project,"steps",steps,"constraints",map("local_first",true,"network","none","max_steps",6L));base.put("plan_sha",digest(base));
  Map<String,Runner070.Tool>reg=new HashMap<>();AtomicBoolean fatal=new AtomicBoolean();Map<String,byte[]> captured=new HashMap<>();
  Runner070.Authz auth=s->host.source.healthOwner()&&same(exact.get(s.get("id")),s);
  Runner070.Verify saved=(s,r,d)->{
   if(!d.isEmpty()||!auth.ok(s)||!Runner070.validResult(s,r)||!"verified".equals(r.get("status")))return false;
   Map<String,Object>e=obj(r.get("evidence"));
   return keys(e,"report_sha","step_sha","source_sha","captured_ns")&&digest(r.get("message")).equals(e.get("report_sha"))&&digest(s).equals(e.get("step_sha"))&&sha(e.get("source_sha"))&&n(e,"captured_ns")>0&&NativeReadPilot070.verified(s(r,"message"),s(s,"tool"));
  };
  Runner070.Call load=(s,d)->{
   try{
    if(!d.isEmpty()||!auth.ok(s))throw new IOException("scope");
    String id=s(s,"id"),path=s(obj(s.get("args")),"path"),ident=ids.get(id);
    byte[] raw=host.source.healthRead(path,ident);if(raw==null||raw.length>CAP)throw new IOException("capture cap");
    long stamp=Math.multiplyExact(System.currentTimeMillis(),1000000L);String msg;
    // Existing parsers operate exclusively on captured byte[]/ByteArrayInputStream.
    // These known format exceptions are NOT provider I/O.
    try{msg=NativeReadPilot070.report(s(s,"tool"),raw);}
    catch(IOException|IllegalArgumentException malformed){return Runner070.result(s,"inconclusive",map(),"Nie potwierdziłem formatu z utrwalonych bajtów.");}
    if(PersonalMemory.sensitive(msg)||!ProjectReadPolicy.scrub(msg).equals(msg))throw new IOException("unsafe report");
    if(!NativeReadPilot070.verified(msg,s(s,"tool")))return Runner070.result(s,"inconclusive",map(),"Nie potwierdziłem formatu z utrwalonych bajtów.");
    String h=digestBytes(raw);byte[] second=host.source.healthRead(path,ident);
    if(second==null||second.length>CAP||!h.equals(digestBytes(second))||!auth.ok(s))throw new IOException("capture changed");
    captured.clear();captured.put(id,raw);
    return Runner070.result(s,"verified",map("report_sha",digest(msg),"step_sha",digest(s),"source_sha",h,"captured_ns",stamp),msg);
   }catch(Exception e){fatal.set(true);captured.clear();throw e;}
  };
  Runner070.Verify verify=(s,r,d)->{
   try{
    byte[] raw=captured.remove(s.get("id"));
    if(raw==null||!saved.ok(s,r,d)||!digestBytes(raw).equals(obj(r.get("evidence")).get("source_sha"))||!NativeReadPilot070.report(s(s,"tool"),raw).equals(r.get("message")))throw new IOException("verification");
    return true;
   }catch(Exception e){fatal.set(true);captured.clear();throw e;}
  };
  Map<String,Object>schema=NativeReadPilot070.schema(map("path",NativeReadPilot070.string(200),"requested",NativeReadPilot070.string(200)),Arrays.asList("path","requested"));
  for(Map<String,Object>s:exact.values()){String k=s(s,"tool");reg.put(k,new Runner070.Tool(NativeReadPilot070.meta(k,"Odczyt istniejącego lokalnego narzędzia "+k,schema,false,0,"source_snapshot"),auth,load,verify,saved));}
  Map<String,Object>plan=map("version",Runner070.VERSION,"contract",base,"depends",deps,"catalog_sha",digest(Runner070.catalog(reg)));plan.put("execution_sha",digest(plan));
  if(!Runner070.validPlan(plan,plan,reg))throw new IOException(NativeReadPilot070.HOLD);
  return new NativeReadPilot070.Prepared(plan,spec,reg,body,"",preview.toString(),false,true,fatal);
 }
 static Map<String,Object> view(NativeReadPilot070.Prepared p,Map<String,Object>r,boolean present)throws Exception{
  if(!p.health)throw new IOException("mode");
  int count=0;List<Object> opts=new ArrayList<>();StringBuilder text=new StringBuilder("Odczyty historyczne z utrwalonych chwil pomiaru (nie potwierdzam aktualnych plików).");
  List<Object> rr=arr(r.get("steps")),bound=arr(p.spec.get("bindings"));
  if(rr.size()!=bound.size())throw new IOException("scope");
  for(int i=0;i<rr.size();i++){
   Map<String,Object>x=obj(rr.get(i)),b=obj(bound.get(i));String path=s(b,"path");
   if(!x.get("id").equals(b.get("id")))throw new IOException("scope");
   text.append("\n").append(path).append(" — ");
   if("verified".equals(x.get("status"))){count++;Map<String,Object>v=obj(x.get("result"));long nanos=n(obj(v.get("evidence")),"captured_ns");text.append(java.time.Instant.ofEpochMilli(nanos/1000000L)).append(" — ").append(s(v,"message"));}
   else{text.append("niepotwierdzony");if(one(x.get("status"),"failed","inconclusive")&&n(x,"attempts")<2)opts.add(map("id",x.get("id"),"path",path));}
  }
  boolean done="done".equals(r.get("phase")),full=done&&count==rr.size();
  String status=present?(full?"verified":"inconclusive"):done?"pending_partial":"paused";
  if(!present&&done)text.insert(0,"Podgląd oczekujący na decyzję, nie końcowa odpowiedź.\n");
  if(!done)text.insert(0,"Wstrzymano. Potwierdzone kroki: "+count+"/"+rr.size()+". Wznów jawnie.\n");
  return map("status",status,"answer",text.substring(0,Math.min(text.length(),7900)),"receipt_sha",digest(r),"verified_count",(long)count,"criterion_met",null,"retry_options",present?Collections.emptyList():opts);
 }
}
