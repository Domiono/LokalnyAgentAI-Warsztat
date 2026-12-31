package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.util.concurrent.atomic.*;
import static pl.localagent.ai.Portable070.*;
import static pl.localagent.ai.TestExperienceBank070.*;
public final class TestReadExperience070{
 static final class Host implements ReadExperience070.ReadHost{
  ReadExperience070.Present current;ReadExperience070.Candidate candidate;String context="p1/generation/turn1";
  Object event;String action,token,id,operation;
  public ReadExperience070.Present current(){return current;}
  public ReadExperience070.Candidate candidate(){return candidate;}
  public String context(){return context;}
  Object click(String action,String token,String id,String op){event=new Object();this.action=action;this.token=token;this.id=id;operation=op;return event;}
  public boolean accept(Object e,String a,String t,String i,String op){boolean ok=event==e&&Objects.equals(a,action)&&Objects.equals(t,token)&&Objects.equals(i,id)&&Objects.equals(op,operation);event=null;return ok;}
 }
 public static void main(String[] args)throws Exception{
  Path work=Paths.get(args[0]),root=work.resolve("synthetic"),bd=work.resolve("java-bank");Files.createDirectory(bd);Path cpd=work.resolve("java-cp");Files.createDirectory(cpd);
  Map<String,Object> cur=json(work.resolve("current.json")),nxt=json(work.resolve("candidate.json")),gold=json(work.resolve("golden-state.json"));
  Map<String,Object> p1=obj(cur.get("plan")),p2=obj(nxt.get("plan"));
  byte[] ck=Files.readAllBytes(work.resolve("host-checkpoint-key")),bk=Files.readAllBytes(work.resolve("host-bank-key"));Auth active=new Auth(ck,ReadExperience070.ACTIVE),run=new Auth(ck,ReadExperience070.RUN);
  Store cp=new Store(cpd),storage=new Store(bd);String raw=s(cur,"checkpoint");check(cp.cas(null,raw),"fixture store");
  TestRunner070 p1v=new TestRunner070(root,p1,"normal"),p2v=new TestRunner070(root,p2,"normal");
  ExperienceBank070.Bound one=bound(p1,obj(cur.get("catalog")),p1v,cp),two=bound(p2,obj(nxt.get("catalog")),p2v,cp);
  // Actual Python authenticated session result verified independently by the Java runner.
  check(same(Runner070.read(raw,one.plan,one.registry,run),gold.get("result")),"signed exact result");
  Host host=new Host();host.current=new ReadExperience070.Present(one,s(cur,"scope"),raw,s(cur,"request"),s(cur,"answer"),n(cur,"turn"),n(cur,"latest"),obj(cur.get("anchor")));
  AtomicLong clock=new AtomicLong(1000000),mono=new AtomicLong(100);AtomicInteger probes=new AtomicInteger();AtomicBoolean staleDuringFresh=new AtomicBoolean(false);
  ExperienceBank070 bank=new ExperienceBank070(storage,run,bk,clock::get,(b,r)->{probes.incrementAndGet();boolean ok=fresh(same(b.plan,one.plan)?p1v:p2v,b,r);if(staleDuringFresh.get())host.context="p1/generation-changed-during-read";return ok;},()->p1v.project);
  ReadExperience070 bridge=new ReadExperience070(host,active,run,bank,true,mono::get,clock::get);
  Map<String,Object> offer=bridge.offer();check(offer!=null,"offer signed actual");
  String token=s(offer,"challenge");offer.remove("challenge");check(same(offer,gold.get("offer"))&&probes.get()==0&&storage.load()==null,"offer parity/no teach");
  check(bridge.learn(token,new Object())==null&&bridge.learn(token,host.click("learn",token,null,null))==null,"invalid event consumed");
  offer=bridge.offer();token=s(offer,"challenge");staleDuringFresh.set(true);
  check(bridge.learn(token,host.click("learn",token,null,null))==null&&storage.load()==null&&probes.get()==1,"scope changed during actual independent fresh read");
  staleDuringFresh.set(false);host.context="p1/new-generation/turn1";
  offer=bridge.offer();token=s(offer,"challenge");String id=bridge.learn(token,host.click("learn",token,null,null));
  check(id.equals(gold.get("receipt"))&&storage.load().equals(gold.get("bank"))&&probes.get()==2,"actual exact bank parity");
  // Wrong presentation or new scope is not teachable.
  ReadExperience070.Present original=host.current;host.current=new ReadExperience070.Present(one,original.signed,raw,original.request,"forged",original.turn,original.latest,original.anchor);
  check(bridge.offer()==null,"forged current presentation");host.current=original;
  host.candidate=new ReadExperience070.Candidate(two,s(nxt,"token"),s(nxt,"request"),n(nxt,"turn"));host.context="p1/generation/turn2";host.current=null;
  Map<String,Object> hint=bridge.suggest();check(hint!=null&&id.equals(hint.get("receipt_id"))&&!canonical(hint).contains("Szum.wav"),"advisory path-free");
  token=s(hint,"challenge");check(bridge.select(token,host.click("select",token,null,null))&&cp.load().equals(raw)&&probes.get()==2,"selection no dispatch");
  hint=bridge.suggest();token=s(hint,"challenge");host.context="p1/generation2/turn2";check(!bridge.select(token,host.click("select",token,null,null)),"generation held");
  Map<String,Object> list=bridge.list();token=s(list,"challenge");check(!bridge.manage(token,id,"delete",host.click("manage",token,id,"revoke")),"exact clicked operation");
  list=bridge.list();token=s(list,"challenge");check(bridge.manage(token,id,"revoke",host.click("manage",token,id,"revoke")),"explicit revoke");check(bridge.suggest()==null,"revoked advisory");
  byte[] lost=new byte[32];new java.security.SecureRandom().nextBytes(lost);
  ReadExperience070 wrong=new ReadExperience070(host,new Auth(lost,ReadExperience070.ACTIVE),new Auth(lost,ReadExperience070.RUN),new ExperienceBank070(storage,new Auth(lost,ReadExperience070.RUN),bk,clock::get,(b,r)->false,()->p1v.project),true,mono::get,clock::get);
  check("unavailable".equals(wrong.list().get("state")),"lost key unavailable");
  ReadExperience070 reopen=new ReadExperience070(host,active,run,new ExperienceBank070(new Store(bd),run,bk,clock::get,(b,r)->false,()->p1v.project),true,mono::get,clock::get);
  list=reopen.list();token=s(list,"challenge");check("revoked".equals(obj(arr(list.get("rows")).get(0)).get("status")),"restart revoked");
  check(reopen.manage(token,id,"delete",host.click("manage",token,id,"delete"))&&arr(reopen.list().get("rows")).isEmpty(),"delete exact row");
  System.out.println("PASS JVM actual signed ReadPilot scope/result, real provider fresh verification, byte-identical Python bank/role and consent; no dispatch, source/output exposure, stale generation and lost key held; restart revoke/delete.");
 }
}
