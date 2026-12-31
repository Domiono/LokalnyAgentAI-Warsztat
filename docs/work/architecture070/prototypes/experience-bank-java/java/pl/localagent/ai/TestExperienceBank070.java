package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.io.*;import java.util.concurrent.atomic.*;
import static pl.localagent.ai.Portable070.*;
/** Actual JVM integration with audited synthetic file providers and Python golden bytes. */
public final class TestExperienceBank070{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Map<String,Object> json(Path p)throws Exception{return obj(parse(decode(Files.readAllBytes(p))));}
 static final class Store implements ExperienceBank070.AtomicText{
  final Runner070.Store s;Store(Path dir){s=new Runner070.Store(dir);}
  public String load()throws Exception{return s.load();}
  public boolean cas(String old,String next)throws Exception{return s.cas(old,next);}
 }
 static ExperienceBank070.Bound bound(Map<String,Object>p,Map<String,Object>cat,TestRunner070 provider,Store cp)throws Exception{
  return ExperienceBank070.Bound.host(p,p,provider.registry(cat),()->provider.project,cp,true);
 }
 static boolean fresh(TestRunner070 provider,ExperienceBank070.Bound b,Map<String,Object>row)throws Exception{
  List<Object> ss=Runner070.steps(b.plan),rr=arr(row.get("steps"));
  for(int i=0;i<ss.size();i++){Map<String,Object>s=obj(ss.get(i));if(s(s,"tool").equals("inspect_receipt"))continue;byte[] raw=provider.snapshot(s(obj(s.get("args")),"path"));
   if(!same(provider.receipt(s,raw),obj(rr.get(i)).get("result")))return false;
  }return true;
 }
 static Map<String,Object> run(ExperienceBank070.Bound b,Store cp,Auth auth)throws Exception{
  return Runner070.run(b.plan,b.expected,b.registry,cp.s,auth,false,()->false,e->{},()->System.nanoTime()/1000000L);
 }
 static boolean allVerified(Map<String,Object>r){for(Object x:arr(r.get("steps")))if(!"verified".equals(obj(x).get("status")))return false;return true;}
 static String report(Map<String,Object>r,int step){return s(obj(obj(arr(r.get("steps")).get(step)).get("result")),"message");}
 public static void main(String[] args)throws Exception{
  Path work=Paths.get(args[0]),root=work.resolve("project"),bankDir=work.resolve("bank");Files.createDirectory(bankDir);
  Map<String,Object> p1=json(work.resolve("plan1.json")),p2=json(work.resolve("plan2.json")),cat1=json(work.resolve("catalog1.json")),cat2=json(work.resolve("catalog2.json"));
  byte[] ck=Files.readAllBytes(work.resolve("host-checkpoint-key")),bk=Files.readAllBytes(work.resolve("host-bank-key"));Auth auth=new Auth(ck);
  Store cp=new Store(work),storage=new Store(bankDir);TestRunner070 p1v=new TestRunner070(root,p1,"normal"),p2v=new TestRunner070(root,p2,"normal");
  ExperienceBank070.Bound one=bound(p1,cat1,p1v,cp),two=bound(p2,cat2,p2v,cp);check(one!=null&&two!=null,"host bound");
  Map<String,Object> golden=json(work.resolve("golden.json"));check(ExperienceBank070.role(one).equals(golden.get("role"))&&ExperienceBank070.role(two).equals(golden.get("role")),"Python role digest parity");
  AtomicLong clock=new AtomicLong(1000000);AtomicInteger probes=new AtomicInteger();
  ExperienceBank070 bank=new ExperienceBank070(storage,auth,bk,clock::get,(b,r)->{probes.incrementAndGet();return fresh(b==one?p1v:p2v,b,r);},()->p1v.project);
  Map<String,Object> first=run(one,cp,auth);check(allVerified(first),"actual first");
  String raw=cp.load();check(raw.equals(golden.get("checkpoint")),"actual checkpoint parity");
  String id=bank.teach(one,raw,new ExperienceBank070.TeachApproval(one.project(),one.execution(),ExperienceBank070.rawSha(raw)));check(id!=null&&id.equals(golden.get("receipt")),"teach");
  String bankRaw=storage.load();check(bankRaw.equals(golden.get("bank")),"exact authenticated bank cross-language bytes");
  check(bank.listCurrent().size()==1&&!canonical(bank.listCurrent()).contains("Mono.wav"),"user-visible path-free list");
  ExperienceBank070.Preview preview=bank.preview(two);check(preview!=null&&preview.receipt.equals(id)&&preview.bankSha.equals(golden.get("preview_bank_sha")),"preview parity");
  check(probes.get()==1&&cp.load().equals(raw),"preview no read/write");
  check(bank.confirm(two,preview,new ExperienceBank070.SelectApproval(id,two.project(),two.execution())),"explicit current selection");
  clock.addAndGet(ExperienceBank070.MAX_AGE);check(bank.preview(two)==null&&!Boolean.TRUE.equals(bank.listCurrent().get(0).get("active")),"expired exact");
  clock.set(999999);check(bank.preview(two)==null,"clock before created held");clock.set(1000000);
  Map<String,Runner070.Tool> changedRegistry=new HashMap<>(two.registry);Runner070.Tool t=changedRegistry.get("png");Map<String,Object> changedMeta=copy(t.meta);changedMeta.put("description",s(changedMeta,"description")+" revised");changedRegistry.put("png",new Runner070.Tool(changedMeta,t.auth,t.call,t.verify,t.saved));
  Map<String,Object> changedPlan=copy(two.plan);changedPlan.put("catalog_sha",digest(Runner070.catalog(changedRegistry)));changedPlan.remove("execution_sha");changedPlan.put("execution_sha",digest(changedPlan));
  ExperienceBank070.Bound changedBound=ExperienceBank070.Bound.host(changedPlan,changedPlan,changedRegistry,()->p2v.project,cp,true);check(changedBound!=null&&bank.preview(changedBound)==null,"changed valid tool catalog held");
  // Actual current source changed in Python fixture before Java dispatch; read new bytes.
  Files.write(root.resolve("Stereo.wav"),Files.readAllBytes(work.resolve("new-stereo.wav")));
  Map<String,Object> second=run(two,cp,auth);check(allVerified(second)&&report(second,0).contains("22050 Hz")&&report(second,1).contains("600 × 450")&&report(second,2).contains("rekordy danych 3"),"fresh actual result");
  check(same(second,golden.get("fresh_second")),"actual Java/Python fresh receipt parity");
  check(!bankRaw.contains("Mono.wav")&&!bankRaw.contains("Stereo.wav")&&!bankRaw.contains("600 × 450"),"no old paths/results");
  ExperienceBank070 reopened=new ExperienceBank070(new Store(bankDir),new Auth(ck),bk,clock::get,(b,r)->false,()->p2v.project);
  check(reopened.preview(two).receipt.equals(id),"reopen");
  check(new ExperienceBank070(storage,new Auth(new byte[32]),bk,clock::get,(b,r)->false,()->p2v.project).preview(two)==null,"foreign checkpoint key");
  byte[] wrong=new byte[32];Arrays.fill(wrong,(byte)77);check(new ExperienceBank070(storage,auth,wrong,clock::get,(b,r)->false,()->p2v.project).preview(two)==null,"foreign bank key");
  Map<String,Object> f=obj(parse(bankRaw));Map<String,Object> changed=obj(arr(obj(f.get("payload")).get("rows")).get(0));changed.put("project","0".repeat(64));changed.put("id",digest(ExperienceBank070.identity(changed)));String forged=canonical(f);
  check(storage.cas(bankRaw,forged),"QA replace");check(bank.preview(two)==null&&bank.listCurrent()==null&&!bank.revoke(id,true)&&storage.load().equals(forged),"forged bank held");
  check(storage.cas(forged,canonical(f.get("payload"))),"QA unsealed row");check(bank.preview(two)==null&&bank.listCurrent()==null,"unsigned bank held");
  check(storage.cas(canonical(f.get("payload")),bankRaw),"QA restore exact");check(bank.preview(ExperienceBank070.Bound.host(p2,p2,p2v.registry(cat2),()->p2v.project,cp,false))==null,"unauthorized current");
  check(ExperienceBank070.Bound.host(p2,p2,p2v.registry(cat2),()->"0".repeat(64),cp,true)==null,"foreign scope");
  check(!bank.revoke(id,false)&&bank.revoke(id,true)&&bank.preview(two)==null&&!bank.confirm(two,preview,new ExperienceBank070.SelectApproval(id,two.project(),two.execution())),"revoke invalidates");
  check(bank.listCurrent().size()==1&&Boolean.TRUE.equals(bank.listCurrent().get(0).get("revoked")),"revoked visible");
  // Counterexample checkpoint tamper recomputes public digests, old MAC; independent fresh verifier not called.
  Map<String,Object> e=obj(parse(raw));Map<String,Object> rr=obj(arr(obj(e.get("payload")).get("steps")).get(0)),receipt=obj(rr.get("result"));receipt.put("message",s(receipt,"message").replace("8000","9000"));obj(receipt.get("evidence")).put("report_sha",digest(receipt.get("message")));rr.put("sha",digest(receipt));String bad=canonical(e);
  int before=probes.get();check(bank.teach(one,bad,new ExperienceBank070.TeachApproval(one.project(),one.execution(),ExperienceBank070.rawSha(bad)))==null&&probes.get()==before,"forged checkpoint before read");
  String secondRaw=cp.load();check(cp.cas(secondRaw,raw),"QA prior checkpoint restore");Files.write(root.resolve("Mono.wav"),utf8("changed invalid"));
  check(bank.teach(one,raw,new ExperienceBank070.TeachApproval(one.project(),one.execution(),ExperienceBank070.rawSha(raw)))==null&&probes.get()==before+1,"old source held");
  
  System.out.println("PASS JVM actual source adapter, Python role/checkpoint/bank/fresh receipt byte parity; fresh WAV22050 PNG600x450 CSV3; authenticated scope, forge, revoke, expiry, user-managed list and no old result execution");
 }
}
