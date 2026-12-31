package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.util.concurrent.atomic.*;
import static pl.localagent.ai.Portable070.*;
import static pl.localagent.ai.TestExperienceBank070.*;
public final class TestExperienceUi070{
 public static void main(String[] args)throws Exception{
  Path work=Paths.get(args[0]),root=work.resolve("project"),bd=work.resolve("ui-bank");Files.createDirectory(bd);
  Map<String,Object> p1=json(work.resolve("plan1.json")),p2=json(work.resolve("plan2.json")),cat1=json(work.resolve("catalog1.json")),cat2=json(work.resolve("catalog2.json"));
  byte[] ck=Files.readAllBytes(work.resolve("host-checkpoint-key")),bk=Files.readAllBytes(work.resolve("host-bank-key"));Auth auth=new Auth(ck);
  Store cp=new Store(work),storage=new Store(bd);TestRunner070 p1v=new TestRunner070(root,p1,"normal"),p2v=new TestRunner070(root,p2,"normal");
  ExperienceBank070.Bound one=bound(p1,cat1,p1v,cp),two=bound(p2,cat2,p2v,cp);
  AtomicLong clock=new AtomicLong(1000000);AtomicInteger probes=new AtomicInteger();AtomicReference<String> scope=new AtomicReference<>(p1v.project);
  ExperienceBank070 bank=new ExperienceBank070(storage,auth,bk,clock::get,(b,r)->{probes.incrementAndGet();return fresh(b==one?p1v:p2v,b,r);},scope::get);
  ExperienceUi070 ui=new ExperienceUi070(bank,true);Map<String,Object> empty=map("state","ready","rows",new ArrayList<>()),gold=json(work.resolve("golden-ui.json"));
  check("disabled".equals(new ExperienceUi070(bank,false).list().get("state"))&&same(ui.list(),empty),"empty disabled");
  Map<String,Object> first=run(one,cp,auth);check(allVerified(first),"actual read");String raw=cp.load();
  check(same(ui.offer(one,raw),gold.get("offer"))&&storage.load()==null&&probes.get()==0,"offer only");
  check(ui.learn(false)==null&&ui.learn(true)==null,"no consent");ui.offer(one,raw);ui.list();check(ui.learn(true)==null,"navigation clears");
  check(same(ui.offer(one,raw),gold.get("offer")),"offer again");String id=ui.learn(true);check(id!=null&&probes.get()==1&&ui.learn(true)==null,"consent only");
  check(same(ui.list(),gold.get("initial"))&&!ui.manage("0".repeat(64),"delete",true),"path-free actual list");
  check(same(ui.list(),gold.get("initial"))&&!ui.manage(id,"revoke",false),"deny");
  clock.set(999999);check("clock".equals(obj(arr(ui.list().get("rows")).get(0)).get("status")),"clock");
  clock.set(1000000+ExperienceBank070.MAX_AGE);check(same(ui.list(),gold.get("expired")),"expiry parity");clock.set(1000000);
  ui.list();scope.set("0".repeat(64));check(!ui.manage(id,"delete",true)&&same(ui.list(),empty),"foreign scope");scope.set(p1v.project);
  byte[] foreign=new byte[32];new java.security.SecureRandom().nextBytes(foreign);
  ExperienceUi070 lost=new ExperienceUi070(new ExperienceBank070(storage,new Auth(foreign),bk,clock::get,(b,r)->false,scope::get),true);
  check("unavailable".equals(lost.list().get("state"))&&!lost.manage(id,"delete",true)&&lost.offer(one,raw)==null,"key loss");
  check("unavailable".equals(new ExperienceUi070(null,true).list().get("state")),"missing key");
  ui.list();check(bank.revoke(id,true)&&!ui.manage(id,"delete",true),"stale exact snapshot");
  check(same(ui.list(),gold.get("revoked")),"revocation parity");check(ui.manage(id,"delete",true)&&same(ui.list(),empty)&&bank.preview(two)==null,"confirmed delete");
  ui.offer(one,raw);byte[] original=Files.readAllBytes(root.resolve("Mono.wav"));Files.write(root.resolve("Mono.wav"),utf8("invalid"));
  check(ui.learn(true)==null&&same(ui.list(),empty)&&probes.get()==2,"fresh stale source refused");Files.write(root.resolve("Mono.wav"),original);
  Arrays.fill(ck,(byte)0);Arrays.fill(bk,(byte)0);Arrays.fill(foreign,(byte)0);
  System.out.println("PASS JVM actual controller / exact Python card and consent parity: scope/key loss, expiry/revocation/delete, stale snapshot/source, no automatic authority");
 }
}
