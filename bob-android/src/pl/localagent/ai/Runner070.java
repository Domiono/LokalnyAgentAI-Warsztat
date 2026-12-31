package pl.localagent.ai;
import java.io.*;import java.util.*;import java.nio.file.*;import java.nio.channels.*;import java.nio.*;import java.util.function.*;
import static pl.localagent.ai.Portable070.*;
/** Rebuilt authenticated read-only typed dependency runner, JVM HOLD. */
final class Runner070{
 static final Set<String> TERMINAL=new HashSet<>(Arrays.asList("verified","inconclusive","failed","blocked"));
 static final String VERSION="bob-tool-contract/1";
 interface Authz{boolean ok(Map<String,Object> s)throws Exception;}
 interface Call{Map<String,Object> run(Map<String,Object>s,Map<String,Object>d)throws Exception;}
 interface Verify{boolean ok(Map<String,Object>s,Map<String,Object>r,Map<String,Object>d)throws Exception;}
 interface Progress{void event(Map<String,Object> e)throws Exception;}
 static final class Retry extends IOException{}
 static final class Tool{final Map<String,Object> meta;final Authz auth;final Call call;final Verify verify,saved;Tool(Map<String,Object>m,Authz a,Call c,Verify v,Verify s)throws Exception{meta=copy(m);auth=a;call=c;verify=v;saved=s;}}
 interface Storage{String load()throws Exception;boolean cas(String old,String next)throws Exception;}
 static final class Store implements Storage{
  final Path file,lock;Store(Path dir){file=dir.resolve("checkpoint.json");lock=dir.resolve("checkpoint.lock");}
  String raw()throws Exception{return Files.exists(file)?decode(Files.readAllBytes(file)):null;}
  public String load()throws Exception{try(FileChannel ch=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);FileLock l=ch.lock()){return raw();}}
  public boolean cas(String old,String next)throws Exception{try(FileChannel ch=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);FileLock l=ch.lock()){
   if(!Objects.equals(raw(),old))return false;Path tmp=Files.createTempFile(file.getParent(),"checkpoint-",".tmp");
   try{try(FileChannel out=FileChannel.open(tmp,StandardOpenOption.WRITE)){ByteBuffer b=ByteBuffer.wrap(utf8(next));while(b.hasRemaining())out.write(b);out.force(true);}Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(FileChannel dir=FileChannel.open(file.getParent(),StandardOpenOption.READ)){dir.force(true);}}finally{Files.deleteIfExists(tmp);}return true;
  }}
 }
 static Map<String,Object> catalog(Map<String,Tool> reg)throws Exception{List<Object> list=new ArrayList<>();for(String k:new TreeSet<>(reg.keySet())){Map<String,Object> m=reg.get(k).meta;if(!k.equals(m.get("id"))||!keys(m,"id","description","effect","network","availability","verifier","retry_exact","prerequisites","receipt_policy","input_schema"))throw new IOException("metadata");list.add(copy(m));}return map("version",VERSION,"tools",list);}
 static boolean match(Map<String,Object>s,Object v){String type=s(s,"type");
  if(type.equals("object")){Map<String,Object> m=obj(v),p=obj(s.get("properties"));if(!Boolean.FALSE.equals(s.get("additionalProperties"))||!p.keySet().containsAll(m.keySet())||!m.keySet().containsAll(arr(s.get("required"))))return false;for(String k:m.keySet())if(!match(obj(p.get(k)),m.get(k)))return false;return true;}
  if(type.equals("array")){List<Object>a=arr(v);if(a.size()<n(s,"minItems")||a.size()>n(s,"maxItems"))return false;for(Object x:a)if(!match(obj(s.get("items")),x))return false;return true;}
  if(type.equals("string")){if(!(v instanceof String)||((String)v).isEmpty()||((String)v).codePointCount(0,((String)v).length())>n(s,"maxLength"))return false;for(char x:((String)v).toCharArray())if(x<32)return false;return !s.containsKey("enum")||arr(s.get("enum")).contains(v);}
  if(type.equals("integer"))return n(v)>=n(s,"minimum")&&n(v)<=n(s,"maximum");return type.equals("boolean")&&v instanceof Boolean;
 }
 static List<Object> steps(Map<String,Object> p){return arr(obj(p.get("contract")).get("steps"));}
 static List<Object> dep(Map<String,Object> p,Map<String,Object>s){return arr(obj(p.get("depends")).get(s(s,"id")));}
 static boolean validPlan(Map<String,Object> p,Map<String,Object> expected,Map<String,Tool> reg)throws Exception{
  try{if(!same(p,expected)||!keys(p,"version","contract","depends","catalog_sha","execution_sha")||!VERSION.equals(p.get("version"))||!bounded(p,36000)||!p.get("catalog_sha").equals(digest(catalog(reg))))return false;
   Map<String,Object> tmp=copy(p);tmp.remove("execution_sha");if(!p.get("execution_sha").equals(digest(tmp)))return false;
   Map<String,Object> b=obj(p.get("contract")),clean=copy(b),limits=obj(b.get("constraints"));clean.remove("plan_sha");if(!keys(b,"goal_sha","project","steps","constraints","plan_sha")||!sha(b.get("goal_sha"))||!sha(b.get("project"))||!b.get("plan_sha").equals(digest(clean))||!keys(limits,"local_first","network","max_steps")||!Boolean.TRUE.equals(limits.get("local_first"))||!"none".equals(limits.get("network"))||n(limits,"max_steps")<1||n(limits,"max_steps")>12)return false;
   List<Object> ss=steps(p);if(ss.isEmpty()||ss.size()>6||ss.size()>n(limits,"max_steps"))return false;Set<Object> seen=new HashSet<>();
   for(Object x:ss){Map<String,Object>s=obj(x);Object id=s.get("id");Tool t=reg.get(s.get("tool"));if(!keys(s,"id","tool","effect","args")||!(id instanceof String)||!((String)id).matches("[A-Za-z0-9_-]{1,48}")||seen.contains(id)||!"local_read".equals(s.get("effect"))||t==null||!"local_read".equals(t.meta.get("effect"))||!"none".equals(t.meta.get("network"))||!one(t.meta.get("availability"),"available","limited")||!match(obj(t.meta.get("input_schema")),s.get("args"))||!bounded(s.get("args"),2048))return false;List<Object>d=dep(p,s);if(d.size()!=n(t.meta,"prerequisites")||new HashSet<>(d).size()!=d.size()||!seen.containsAll(d))return false;seen.add(id);}
   if(!seen.equals(obj(p.get("depends")).keySet()))return false;for(Object x:ss){Map<String,Object>s=obj(x);if(!reg.get(s.get("tool")).auth.ok(copy(s)))return false;}return true;
  }catch(Exception e){return false;}
 }
 static boolean validResult(Map<String,Object>s,Map<String,Object>r){return r!=null&&keys(r,"id","status","evidence","message")&&Objects.equals(s.get("id"),r.get("id"))&&one(r.get("status"),"verified","failed","inconclusive","needs_input","awaiting_approval")&&r.get("evidence") instanceof Map&&bounded(r.get("evidence"),4096)&&r.get("message") instanceof String&&!s(r,"message").isEmpty()&&s(r,"message").codePointCount(0,s(r,"message").length())<=1800;}
 static Map<String,Object> result(Map<String,Object>s,String status,Map<String,Object>e,String msg){return map("id",s.get("id"),"status",status,"evidence",e,"message",msg);}
 static Map<String,Object> prior(Map<String,Object>p,Map<String,Map<String,Object>> rows,Map<String,Object>s)throws Exception{Map<String,Object>d=new LinkedHashMap<>();for(Object x:dep(p,s)){Map<String,Object> r=rows.get(x);if(r==null||!"verified".equals(r.get("status")))return null;d.put((String)x,copy(r.get("result")));}return d;}
 static boolean all(List<Object>rr){for(Object x:rr)if(!TERMINAL.contains(obj(x).get("status")))return false;return true;}
 static Map<String,Object> read(String raw,Map<String,Object>p,Map<String,Tool>reg,Auth auth)throws Exception{
  Map<String,Object>row=auth.open(raw);if(!keys(row,"version","execution_sha","project","phase","steps")||!VERSION.equals(row.get("version"))||!p.get("execution_sha").equals(row.get("execution_sha"))||!obj(p.get("contract")).get("project").equals(row.get("project"))||!one(row.get("phase"),"running","paused","done")||!bounded(row,48000))throw new IOException("state scope");
  List<Object>rr=arr(row.get("steps")),ss=steps(p);if(rr.size()!=ss.size())throw new IOException("steps");Map<String,Map<String,Object>>before=new HashMap<>();
  for(int i=0;i<ss.size();i++){Map<String,Object>s=obj(ss.get(i)),r=obj(rr.get(i));Object status=r.get("status");long count=n(r,"attempts");if(!keys(r,"id","status","attempts","result","sha","reason")||!s.get("id").equals(r.get("id"))||!one(status,"verified","failed","inconclusive","blocked","ready","running")||count<0||count>2||!one(r.get("reason"),"","dependency_unverified","attempt_limit","adapter_failed","unverified","interrupted_unconfirmed"))throw new IOException("step state");
   Map<String,Object>d=prior(p,before,s);
   if("verified".equals(status)){Map<String,Object>rec=obj(r.get("result"));if(d==null||count==0||!"".equals(r.get("reason"))||!validResult(s,rec)||!"verified".equals(rec.get("status"))||!digest(rec).equals(r.get("sha"))||!reg.get(s.get("tool")).saved.ok(copy(s),copy(rec),copy(d)))throw new IOException("saved receipt");}
   else if(r.get("result")!=null||r.get("sha")!=null)throw new IOException("unverified receipt");
   if("blocked".equals(status)&&"dependency_unverified".equals(r.get("reason"))){boolean bad=false;for(Object x:dep(p,s)){Map<String,Object>old=before.get(x);if(old!=null&&TERMINAL.contains(old.get("status"))&&!"verified".equals(old.get("status")))bad=true;}if(count!=0||d!=null||!bad)throw new IOException("dependency receipt");}
   else if((TERMINAL.contains(status)||"running".equals(status))&&count==0)throw new IOException("attempt");
   if("interrupted_unconfirmed".equals(r.get("reason"))&&(!"blocked".equals(status)||count==0||Boolean.TRUE.equals(reg.get(s.get("tool")).meta.get("retry_exact"))))throw new IOException("interrupted receipt");
   if("running".equals(status)&&d==null)throw new IOException("running dependency");before.put(s(r,"id"),r);
  }
  if("done".equals(row.get("phase"))!=all(rr))throw new IOException("phase");return row;
 }
 static final class Session{final Map<String,Object>row;final Storage store;final Auth auth;final BooleanSupplier cancel;final LongSupplier clock;final long deadline;String raw;
  Session(Map<String,Object>r,Storage s,Auth a,String old,BooleanSupplier cancel,LongSupplier clock){row=r;store=s;auth=a;raw=old;this.cancel=cancel;this.clock=clock;deadline=clock.getAsLong()+30000;}
  void save(String phase)throws Exception{row.put("phase",all(arr(row.get("steps")))?"done":phase);if(!bounded(row,48000))throw new IOException("cap");String next=auth.seal(row);if(!store.cas(raw,next))throw new IOException("CAS");raw=next;}
  boolean stop()throws Exception{if(cancel.getAsBoolean()||clock.getAsLong()>=deadline){save("paused");return true;}return false;}
 }
 static void event(Progress cb,Map<String,Object>s,Map<String,Object>r,String event)throws Exception{cb.event(map("id",s.get("id"),"tool",s.get("tool"),"attempt",r.get("attempts"),"event",event));}
 static Map<String,Object> run(Map<String,Object>p,Map<String,Object>expected,Map<String,Tool>reg,Storage store,Auth auth,boolean resume,BooleanSupplier cancel,Progress cb,LongSupplier clock)throws Exception{
  p=copy(p);if(!validPlan(p,expected,reg))throw new IOException("unapproved plan");String raw=store.load();Map<String,Object>row;
  if(resume){row=read(raw,p,reg,auth);if("done".equals(row.get("phase")))return row;}
  else{if(raw!=null&&!"done".equals(auth.open(raw).get("phase")))throw new IOException("unfinished");List<Object>rr=new ArrayList<>();for(Object x:steps(p))rr.add(map("id",obj(x).get("id"),"status","ready","attempts",0L,"result",null,"sha",null,"reason",""));row=map("version",VERSION,"execution_sha",p.get("execution_sha"),"project",obj(p.get("contract")).get("project"),"phase","running","steps",rr);}
  Session run=new Session(row,store,auth,raw,cancel,clock);run.save("running");Map<String,Map<String,Object>>rows=new HashMap<>();for(Object x:arr(row.get("steps")))rows.put(s(obj(x),"id"),obj(x));
  for(Object x:steps(p)){Map<String,Object>s=obj(x),r=rows.get(s(s,"id"));if(TERMINAL.contains(r.get("status")))continue;if(run.stop())return row;Map<String,Object>d=prior(p,rows,s);
   if(d==null){for(Object k:dep(p,s))if(!TERMINAL.contains(rows.get(k).get("status")))throw new IOException("dependency");r.put("status","blocked");r.put("reason","dependency_unverified");run.save("running");event(cb,s,r,"blocked");continue;}
   Tool tool=reg.get(s.get("tool"));while(!TERMINAL.contains(r.get("status"))){if(run.stop())return row;if("running".equals(r.get("status"))&&!Boolean.TRUE.equals(tool.meta.get("retry_exact"))){r.put("status","blocked");r.put("reason","interrupted_unconfirmed");run.save("running");event(cb,s,r,"blocked");break;}if(n(r,"attempts")>=2){r.put("status","blocked");r.put("reason","attempt_limit");run.save("running");break;}
    if(!p.get("catalog_sha").equals(digest(catalog(reg)))||!tool.auth.ok(copy(s)))throw new IOException("scope");r.put("attempts",n(r,"attempts")+1);r.put("status","running");r.put("reason","");run.save("running");event(cb,s,r,"started");if(run.stop())return row;
    Map<String,Object>result=null;String status,reason;try{result=tool.call.run(copy(s),copy(d));if(!validResult(s,result))throw new IOException("result");boolean ok="verified".equals(result.get("status"))&&tool.verify.ok(copy(s),copy(result),copy(d));status=ok?"verified":"failed".equals(result.get("status"))?"failed":"inconclusive";reason=ok?"":status.equals("failed")?"adapter_failed":"unverified";}
    catch(Retry e){status=Boolean.TRUE.equals(tool.meta.get("retry_exact"))&&n(r,"attempts")<2?"ready":"blocked";reason=status.equals("ready")?"":"attempt_limit";result=null;}
    catch(Exception e){status="failed";reason="adapter_failed";result=null;}
    // Keep an actual completed receipt across a pause; owning UI still guards publication.
    if(!p.get("catalog_sha").equals(digest(catalog(reg))))throw new IOException("catalog changed");r.put("status",status);r.put("reason",reason);r.put("result","verified".equals(status)?result:null);r.put("sha","verified".equals(status)?digest(result):null);run.save("running");event(cb,s,r,status);if(run.stop())return row;
   }
  }run.save("running");return row;
 }
}
