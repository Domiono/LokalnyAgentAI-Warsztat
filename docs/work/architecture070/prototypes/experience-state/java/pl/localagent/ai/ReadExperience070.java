package pl.localagent.ai;
import java.util.*;import java.util.function.*;import java.security.*;
import static pl.localagent.ai.Portable070.*;
/** HOLD integration bridge to host's actual signed ReadPilot session. No routes.
 * Native host must independently construct Bound from exact current user scope.
 */
final class ReadExperience070 {
 static final String ACTIVE="BobAI/read-pilot070/1\u0000",RUN="BobAI/read-pilot-run070/1\u0000";
 static final class Present {
  final ExperienceBank070.Bound bound;final String signed,checkpoint,request,answer;final long turn,latest;final Map<String,Object> anchor;
  Present(ExperienceBank070.Bound b,String signed,String cp,String request,String answer,long turn,long latest,Map<String,Object>a){bound=b;this.signed=signed;checkpoint=cp;this.request=request;this.answer=answer;this.turn=turn;this.latest=latest;anchor=a;}
 }
 static final class Candidate{
  final ExperienceBank070.Bound bound;final String token,request;final long current;
  Candidate(ExperienceBank070.Bound b,String token,String request,long current){bound=b;this.token=token;this.request=request;this.current=current;}
 }
 interface ReadHost {
  Present current()throws Exception;
  Candidate candidate()throws Exception;
  String context()throws Exception; // includes project + non-reused host generation + turn
  boolean accept(Object event,String action,String token,String id,String operation)throws Exception;
 }
 final ReadHost host;final Auth active,run;final ExperienceBank070 bank;final boolean enabled;final LongSupplier mono,wall;
 ExperienceUi070 ui;String action,token,scope,evidence;long issued;Present present;ExperienceBank070.Preview preview;Set<String> ids;
 ReadExperience070(ReadHost host,Auth active,Auth run,ExperienceBank070 bank,boolean enabled,LongSupplier mono,LongSupplier wall){
  this.host=host;this.enabled=enabled;this.active=active;this.run=run;this.bank=bank;this.mono=mono;this.wall=wall;invalidate();
 }
 void invalidate(){action=null;token=null;scope=null;evidence=null;present=null;preview=null;ids=null;ui=new ExperienceUi070(bank,enabled);}
 boolean scopeMatches(Map<String,Object>r,ExperienceBank070.Bound b,String request,long turn)throws Exception{
  if(r==null||!"approved".equals(r.get("phase"))||b==null||!bank.bound(b)||!b.project().equals(r.get("project"))||!b.execution().equals(r.get("execution_sha"))||n(r,"turn")!=turn||!digestBytes(utf8(request)).equals(r.get("request_sha")))return false;
  Map<String,Object> spec=obj(r.get("spec")),contract=obj(b.plan.get("contract"));
  if(!"compare".equals(spec.get("outcome"))||!b.project().equals(spec.get("project"))||!contract.get("goal_sha").equals(spec.get("goal_sha"))||!r.get("request_sha").equals(spec.get("goal_sha")))return false;
  Map<String,Map<String,Object>> obs=new HashMap<>();Set<String> paths=new HashSet<>(),read=new HashSet<>(),want=new HashSet<>(),actual=new HashSet<>();
  for(Object x:arr(spec.get("observations"))){Map<String,Object> o=obj(x);if(obs.put(s(o,"id"),o)!=null)return false;paths.add(s(o,"path"));read.add(canonical(map("path",o.get("path"),"tool",o.get("tool"))));}
  if(!paths.equals(new HashSet<>(arr(r.get("selected")))))return false;
  Set<String> used=new HashSet<>();
  for(Object x:arr(spec.get("criteria"))){Map<String,Object> rule=obj(x),o=obs.get(s(rule,"lhs")),rhs=obj(rule.get("rhs"));if(o==null||!keys(rhs,"literal"))return false;used.add(s(rule,"lhs"));
   if(!want.add(canonical(map("path",o.get("path"),"tool",o.get("tool"),"metric",o.get("metric"),"op",rule.get("relation"),"values",rhs.get("literal")))))return false;}
  if(!used.equals(obs.keySet()))return false;
  Set<String> actualReads=new HashSet<>();
  for(Object x:Runner070.steps(b.plan)){Map<String,Object> step=obj(x),a=obj(step.get("args"));if("inspect_receipt".equals(step.get("tool"))){if(!actual.add(canonical(map("path",a.get("path"),"tool",a.get("source_tool"),"metric",a.get("metric"),"op",a.get("op"),"values",a.get("values")))))return false;}else if(!actualReads.add(canonical(map("path",a.get("path"),"tool",step.get("tool")))))return false;}
  return want.equals(actual)&&read.equals(actualReads);
 }
 Present verified()throws Exception{
  Present p=host.current();if(p==null)return null;Map<String,Object> r=active.open(p.signed);
  if(!scopeMatches(r,p.bound,p.request,p.turn)||p.latest!=p.turn+1||!Objects.equals(p.bound.checkpoint.load(),p.checkpoint))return null;
  Map<String,Object> receipt=Runner070.read(p.checkpoint,p.bound.plan,p.bound.registry,run);
  if(!"done".equals(receipt.get("phase")))return null;
  List<String>reports=new ArrayList<>();int checks=0,passed=0;
  for(Object x:arr(receipt.get("steps"))){Map<String,Object> step=obj(x);if(!"verified".equals(step.get("status")))return null;
   Map<String,Object> result=obj(step.get("result"));reports.add(s(result,"message"));
   Map<String,Object> ev=obj(result.get("evidence"));if(ev.containsKey("criterion_met")){checks++;if(Boolean.TRUE.equals(ev.get("criterion_met")))passed++;}
  }
  String answer="Wynik lokalnych pomiarów (stan z chwili odczytu). \n"+String.join("\n",reports)+"\nWarunki: "+passed+" spełnionych, "+(checks-passed)+" niespełnionych.";
  if(!answer.equals(p.answer)||!same(p.anchor,map("kind","local_read_pilot070","project",r.get("project"),"session",r.get("session"),"execution_sha",r.get("execution_sha"),"receipt_sha",digest(receipt),"status","verified")))return null;
  ExperienceBank070.role(p.bound);return p;
 }
 String issue(String what)throws Exception{
  byte[] nonce=new byte[16];new SecureRandom().nextBytes(nonce);token=hex(nonce);action=what;scope=host.context();issued=mono.getAsLong();return token;
 }
 boolean consume(String what,String t,Object event,String id,String op)throws Exception{
  String a=action,k=token,s=scope;action=null;token=null;
  long now=mono.getAsLong();return enabled&&Objects.equals(a,what)&&k!=null&&k.equals(t)&&Objects.equals(s,host.context())&&issued<=now&&now-issued<=30&&host.accept(event,what,t,id,op)&&Objects.equals(s,host.context());
 }
 Map<String,Object> offer(){
  invalidate();if(!enabled||bank==null)return null;
  try{Present p=verified();if(p==null)return null;
   // Recheck actual host receipt during bank.teach's before/after checkpoint
   // checks. This cannot write to the checkpoint.
   String expectedContext=host.context();
   ExperienceBank070.AtomicText guarded=new ExperienceBank070.AtomicText(){
    public String load()throws Exception{Present v=verified();return v!=null&&expectedContext.equals(host.context())&&p.signed.equals(v.signed)&&p.checkpoint.equals(v.checkpoint)&&same(p.anchor,v.anchor)?p.checkpoint:null;}
    public boolean cas(String old,String next){return false;}
   };
   ExperienceBank070.Bound bound=ExperienceBank070.Bound.host(p.bound.plan,p.bound.expected,p.bound.registry,p.bound.scope,guarded,true);
   Map<String,Object>m=ui.offer(bound,p.checkpoint);if(m==null)return null;present=p;m.put("challenge",issue("learn"));return m;
  }catch(Exception e){invalidate();return null;}
 }
 String learn(String t,Object event){
  try{if(!consume("learn",t,event,null,null)||present==null)return null;Present now=verified();
   if(now==null||!present.signed.equals(now.signed)||!present.checkpoint.equals(now.checkpoint)||!same(present.anchor,now.anchor))return null;
   return ui.learn(true);
  }catch(Exception e){return null;}finally{invalidate();}
 }
 Map<String,Object> list(){
  invalidate();Map<String,Object> m=ui.list();if(!"ready".equals(m.get("state"))||arr(m.get("rows")).isEmpty())return m;
  try{ids=new HashSet<>();for(Object r:arr(m.get("rows")))ids.add(s(obj(r),"id"));m.put("challenge",issue("manage"));return m;}catch(Exception e){invalidate();return map("state","unavailable","rows",new ArrayList<>());}
 }
 boolean manage(String t,String id,String op,Object event){
  try{return consume("manage",t,event,id,op)&&ids!=null&&ids.contains(id)&&ui.manage(id,op,true);}catch(Exception e){return false;}finally{invalidate();}
 }
 Candidate ready()throws Exception{
  Candidate q=host.candidate();if(q==null)return null;Map<String,Object> signed=active.open(q.token);Map<String,Object> row=obj(signed.get("row"));
  if(!keys(signed,"row","expires")||wall.getAsLong()>n(signed,"expires")||!scopeMatches(row,q.bound,q.request,q.current))return null;
  ExperienceBank070.role(q.bound);return q;
 }
 Map<String,Object> suggest(){
  invalidate();if(!enabled||bank==null)return null;
  try{Candidate q=ready();if(q==null)return null;preview=bank.preview(q.bound);if(preview==null)return null;evidence=digestBytes(utf8(q.token));return map("state","advisory_only","receipt_id",preview.receipt,"challenge",issue("select"));}catch(Exception e){invalidate();return null;}
 }
 boolean select(String t,Object event){
  try{if(!consume("select",t,event,null,null)||preview==null)return false;Candidate q=ready();
   return q!=null&&evidence.equals(digestBytes(utf8(q.token)))&&bank.confirm(q.bound,preview,new ExperienceBank070.SelectApproval(preview.receipt,preview.project,preview.execution));
  }catch(Exception e){return false;}finally{invalidate();}
 }
}
