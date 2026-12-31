package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import org.json.*;
/** Actual native recovery classifier + real GoalRunner checkpoint, no UI/model. */
public final class TestOrphanRecovery070{
 static final String P=String.join("",Collections.nCopies(64,"a")),OTHER=String.join("",Collections.nCopies(64,"b"));
 static final String SHA=String.join("",Collections.nCopies(64,"c")),OUT=String.join("",Collections.nCopies(64,"d"));
 static class Store implements ArtifactReceipt068.Store,GoalFlow068.ScopeStore,GoalRunner068.Store,DerivedFollow068.Store{
  String raw;public String load(){return raw;}public void save(String s){raw=s;}public void clear(){raw=null;}public boolean cas(String old,String next){if(!Objects.equals(old,raw))return false;raw=next;return true;}
 }
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static JSONObject user(String q)throws Exception{return new JSONObject().put("role","user").put("content",q);}
 static JSONObject assistant(String q)throws Exception{return new JSONObject().put("role","assistant").put("content",q);}
 static JSONArray orphan(String q)throws Exception{return new JSONArray().put(user(q));}
 static DerivedGoal068.Host pngHost(String project,Store receipt,Store proof){
  DerivedGoal068.Host h=new DerivedGoal068.Host(project,path->{throw new AssertionError("no content reads in selector");},path->{throw new AssertionError("no output preflight");},(a,b,c)->{throw new AssertionError("no writes");},(a,b)->{throw new AssertionError("no SAF");},()->true,()->false,s->{},receipt);h.proofs=proof;return h;
 }
 static JSONObject artifact(String project,String q,String src,String output,int longest)throws Exception{
  DerivedGoal068.Goal g=new DerivedGoal068.Goal(src,output,longest);
  JSONObject plan=DerivedGoal068.plan(project,q,g);
  return ArtifactReceipt068.spec(plan.getString("goal_sha"),project,plan.getString("plan_sha"),src,SHA,output,OUT,120,longest,longest/2);
 }
 static void verified(Store p,JSONObject spec)throws Exception{
  ArtifactReceipt068.prepare(p,spec);ArtifactReceipt068.beginWrite(p,spec);
  JSONObject obs=new JSONObject();for(String k:ArtifactReceipt068.OBS_FIELDS)obs.put(k,spec.get(k));
  check("verified".equals(ArtifactReceipt068.verify(p,spec,()->obs,false).optString("phase")),"fixture receipt");
 }
 static OrphanRecovery070.Route route(JSONArray h,String q,String project,DerivedGoal068.Host png,Store wav,Store scope,Store workflow,Store cp)throws Exception{
  return OrphanRecovery070.select(h,q,project,png,wav,scope,workflow,cp);
 }
 public static void main(String[] args)throws Exception{
  Store png=new Store(),proof=new Store(),wav=new Store(),scope=new Store(),work=new Store(),cp=new Store();
  DerivedGoal068.Host host=pngHost(P,png,proof);
  String q="Sprawdz grafika.png i zmniejsz jako mini.png do 64 px bez zmian oryginalu.";
  check(DerivedGoal068.request(q)!=null&&!DerivedGoal068.request(q).hold,"actual request grammar");
  JSONObject spec=artifact(P,q,"grafika.png","mini.png",64);ArtifactReceipt068.prepare(png,spec);ArtifactReceipt068.beginWrite(png,spec);
  JSONArray h=orphan(q);
  OrphanRecovery070.Route a=route(h,"Sprawdz zapis kopii",P,host,wav,scope,work,cp);
  check(a!=null&&"png".equals(a.kind)&&"verify".equals(a.control),"PNG exact crash verify");
  a=route(h,"I jak idzie?",P,host,wav,scope,work,cp);check(a!=null&&"status".equals(a.control),"PNG progress");
  String raw=png.load();
  TextWorkshop065.Result status=DerivedGoal068.control(host,new DerivedGoal068.Goal("status"),null,h);
  check(status.text.contains("pozostał niepotwierdzony")&&raw.equals(png.load()),"actual status metadata no read/write");
  check("hold".equals(route(orphan("Napisz opowiadanie"),"Sprawdz zapis kopii",P,host,wav,scope,work,cp).kind),"unrelated old PNG held");
  check("hold".equals(route(h,"Sprawdz zapis kopii",OTHER,pngHost(OTHER,png,proof),wav,scope,work,cp).kind),"wrong project PNG held");
  check(route(h,"Zrob nowa kopie",P,host,wav,scope,work,cp)==null,"no new task replay");
  ArtifactReceipt068.verify(png,spec,()->{JSONObject o=new JSONObject();for(String k:ArtifactReceipt068.OBS_FIELDS)o.put(k,spec.get(k));return o;},true);
  // Real followup proof validated against exact earlier goal + latest approval.
  String follow="Teraz zejdz do polowy rozmiaru",approval="tak",output="mini_32px.png";
  JSONObject nextPlan=DerivedGoal068.plan(P,follow,new DerivedGoal068.Goal("mini.png",output,32));
  JSONObject next=ArtifactReceipt068.spec(nextPlan.getString("goal_sha"),P,nextPlan.getString("plan_sha"),"mini.png",spec.getString("output_sha"),output,OUT,80,32,16);
  JSONObject proofRow=new JSONObject().put("plan_sha",next.getString("plan_sha")).put("goal_sha",next.getString("goal_sha")).put("parent",spec).put("approval_sha",TextWorkshop065.digest(approval)).put("proposed",output).put("output",output);
  DerivedFollow068.remember(host,proofRow);ArtifactReceipt068.prepare(png,next);ArtifactReceipt068.beginWrite(png,next);
  JSONArray followHistory=new JSONArray().put(user(q)).put(assistant("Poprzednia kopia")).put(user(follow)).put(assistant("Propozycja").put("anchor",DerivedFollow068.proposal(spec,follow,32,output))).put(user(approval));
  check("png".equals(route(followHistory,"Sprawdz zapis kopii",P,host,wav,scope,work,cp).kind),"followup exact approved orphan");
  followHistory.put(user("Inne polecenie"));check("hold".equals(route(followHistory,"Sprawdz zapis kopii",P,host,wav,scope,work,cp).kind),"stale earlier approval held");
  followHistory.put(assistant("Inna rozmowa")).put(user(approval));check("hold".equals(route(followHistory,"Sprawdz zapis kopii",P,host,wav,scope,work,cp).kind),"repeated generic approval unrelated held");

  png.clear();
  String wq="Zrob kopie bez ciszy na brzegach jako Nowe.wav";
  JSONObject wp=WavTrimFollow068.plan(TextWorkshop065.digest(wq),P,"Mono.wav","Nowe.wav");
  JSONObject ws=ArtifactReceipt068.wavSpec(wp.getString("goal_sha"),P,wp.getString("plan_sha"),"Mono.wav",SHA,"Nowe.wav",OUT,64,20,10,8000,1,5,5);
  ArtifactReceipt068.prepare(wav,ws);ArtifactReceipt068.beginWrite(wav,ws);
  String priorRead="Sprawdz pliki Logo.png i Mono.wav";
  JSONObject priorReadAnchor=GoalFlow068.anchor(P,TextWorkshop065.digest(priorRead),"done",new JSONObject());
  JSONArray wavHistory=new JSONArray().put(user(priorRead)).put(assistant("Poprzedni pomiar").put("anchor",priorReadAnchor)).put(user(wq));
  check("wav".equals(route(wavHistory,"Sprawdz zapis kopii WAV",P,host,wav,scope,work,cp).kind),"WAV exact receipt and prior scope");
  check("hold".equals(route(orphan("Inne"),"Sprawdz zapis kopii WAV",P,host,wav,scope,work,cp).kind),"WAV stale held");wav.clear();

  // Actual native local runner checkpoint with real PNG/WAV reports.
  String read="Sprawdz pliki Logo.png i Mono.wav";GoalFlow068.Goal g=GoalFlow068.interpret(read);
  check(g!=null,"native read interpretation");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);check(steps!=null&&steps.size()==2,"typed two steps");
  JSONArray descriptors=new JSONArray();int i=0;
  for(GoalFlow068.Step step:steps)descriptors.put(new JSONObject().put("id","s"+(++i)).put("tool",step.kind).put("effect","local_read").put("args",new JSONObject().put("path",step.path).put("requested",step.requested)));
  String source=TextWorkshop065.digest(read);JSONObject plan=GoalContract068.build(source,P,descriptors,"none",6);
  JSONObject sc=GoalFlow068.anchor(P,source,"ready",new JSONObject()).put("plan_sha068",plan.getString("plan_sha"));sc.remove("phase068");scope.save(GoalContract068.canonical(sc));
  Path root=Paths.get(args[0]);final int[] calls={0};
  JSONObject done=GoalRunner068.run(plan,cp,step->{
    calls[0]++;String tool=step.getString("tool"),path=step.getJSONObject("args").getString("path");byte[] b=Files.readAllBytes(root.resolve(path));
    String report="png".equals(tool)?PngInfo052.report(Arrays.copyOf(b,33),b.length):WavCheck055.reportStream(new ByteArrayInputStream(b));
    JSONObject e=new JSONObject().put("report_sha",GoalContract068.digest(report)).put("step_sha",GoalContract068.digest(step)).put("scope","bounded_tool_report");return GoalContract068.stepResult(step,"verified",e,report);
  },(step,result)->GoalFlow068.reportVerified(step.getString("tool"),step.getJSONObject("args").getString("path"),result.getString("message")),GoalContract068::validPlan,GoalContract068::validResult,null,false,()->false,(j,n)->{},1000,()->0);
  check("done".equals(done.optString("phase"))&&calls[0]==2,"actual checkpoint");
  h=orphan(read);a=route(h,"I jak idzie?",P,host,wav,scope,work,cp);
  check(a!=null&&"plan".equals(a.kind)&&"status_checkpoint".equals(a.plan.operation),"checkpoint exact status");
  GoalFlow068.Host reader=new GoalFlow068.Host(P,path->new GoalFlow068.Resolution(path,Collections.emptyList()),(tool,argv)->{throw new AssertionError("No current content reread");},()->true,cp,scope,()->false,(j,n)->{});
  reader.workflow=work;
  TextWorkshop065.Result report=GoalFlow068.run(h,a.plan,reader);check(report.text.contains("2/2 kroków"),"actual checkpoint report");
  a=route(h,"Wznow plan",P,host,wav,scope,work,cp);check(a!=null&&a.plan.resume,"exact explicit resume");
  String oldCheckpoint=cp.load();TextWorkshop065.Result replay=GoalFlow068.run(h,a.plan,reader);
  check(replay.text.contains("Odzyskałem zapisane wyniki")&&oldCheckpoint.equals(cp.load()),"actual completed report replay without source reads");

  check("hold".equals(route(h,"Wznow plan",OTHER,pngHost(OTHER,png,proof),wav,scope,work,cp).kind),"wrong project plan held");
  check("hold".equals(route(orphan("Opowiedz bajke"),"Wznow plan",P,host,wav,scope,work,cp).kind),"unrelated old plan held");
  check(route(orphan("Opowiedz bajke"),"I jak idzie?",P,host,wav,scope,work,cp)==null,"unrelated ordinary status no old recovery");
  check(route(orphan("Opowiedz bajke"),"Wyjasnij to",P,host,wav,scope,work,cp)==null,"ordinary unresolved reference remains original boundary");
  // Actual native atomic revised-plan checkpoint: simulate exception precisely
  // after existing revision writer saves both records, before any suffix read.
  Store revScope=new Store(),revCp=new Store();
  String revRead="Sprawdz Tabela.csv i Missing.png",fix="Nie o to chodzilo, sprawdz Logo.png zamiast Missing.png",yes="Tak";
  GoalFlow068.Goal rg=GoalFlow068.interpret(revRead);List<GoalFlow068.Step> rs=GoalFlow068.skeleton(rg,rg.targets);
  String rd=TextWorkshop065.digest(revRead);JSONObject rp=GoalContract068.build(rd,P,GoalRevision068.descriptors(rs),"none",6);
  JSONObject sc0=GoalFlow068.anchor(P,rd,"ready",new JSONObject()).put("plan_sha068",rp.getString("plan_sha"));sc0.remove("phase068");revScope.save(GoalContract068.canonical(sc0));
  JSONObject blocked=GoalRunner068.run(rp,revCp,step->{
    String kind=step.getString("tool");if(!"csvstructure".equals(kind))return GoalContract068.stepResult(step,"inconclusive",new JSONObject(),"Nie potwierdzono odczytu.");
    String value=CsvCheck053.report(new String(Files.readAllBytes(root.resolve("Tabela.csv")),java.nio.charset.StandardCharsets.UTF_8));
    return GoalContract068.stepResult(step,"verified",new JSONObject().put("report_sha",GoalContract068.digest(value)).put("step_sha",GoalContract068.digest(step)).put("scope","bounded_tool_report"),value);
  },(step,result)->GoalFlow068.reportVerified(step.getString("tool"),step.getJSONObject("args").getString("path"),result.getString("message")),GoalContract068::validPlan,GoalContract068::validResult,null,false,()->false,(j,n)->{},1000,()->0);
  check(blocked.optInt("next")==1&&"blocked".equals(blocked.optString("phase")),"actual revision prefix");
  GoalFlow068.Host rh=new GoalFlow068.Host(P,path->new GoalFlow068.Resolution(path,Collections.emptyList()),(tool,argv)->{throw new AssertionError("revision suffix before explicit recovery");},()->true,revCp,revScope,()->false,(j,n)->{});rh.workflow=work;
  JSONObject paused=new JSONObject(sc0.toString()).put("phase068","paused").put("verified_count068",1).put("step_count068",2);
  JSONArray revHistory=new JSONArray().put(user(revRead)).put(assistant("Poprzedni raport").put("anchor",paused)).put(user(fix));
  GoalFlow068.Action propose=new GoalFlow068.Action((GoalFlow068.Goal)null,TextWorkshop065.digest(fix),Collections.emptyList(),new JSONObject(),false);propose.keep=paused;
  TextWorkshop065.Result revision=GoalRevision068.propose(revHistory,propose,rh);check(revision.anchor!=null&&revision.anchor.has(GoalRevision068.CANDIDATE),"actual proposed correction");
  revHistory.put(assistant(revision.text).put("anchor",revision.anchor)).put(user(yes));
  GoalFlow068.Action confirm=new GoalFlow068.Action((GoalFlow068.Goal)null,TextWorkshop065.digest(yes),Collections.emptyList(),new JSONObject(),false);confirm.keep=revision.anchor;
  rh.revisionWriter=(oldScope,oldRow,newScope,newRow)->{revScope.save(GoalContract068.canonical(newScope));revCp.save(GoalContract068.canonical(newRow));throw new IOException("synthetic interruption after exact atomic writer");};
  try{GoalRevision068.confirm(revHistory,confirm,rh);throw new AssertionError("expected interruption");}catch(IOException expected){}
  check(GoalFlow068.storedScope(revScope).has(GoalRevision068.KEY),"revision receipt saved");
  a=route(revHistory,"I jak idzie?",P,host,wav,revScope,work,revCp);check(a!=null&&"status_checkpoint".equals(a.plan.operation),"revised orphan status");
  check(GoalFlow068.run(revHistory,a.plan,rh).text.contains("1/2 kroków"),"actual revised-prefix status");
  a=route(revHistory,"Wznow plan",P,host,wav,revScope,work,revCp);check(a!=null&&a.plan.resume,"revised exact resume");
  revHistory.put(assistant("Inne pytanie")).put(user(yes));check("hold".equals(route(revHistory,"Wznow plan",P,host,wav,revScope,work,revCp).kind),"unrelated repeated approval must not recover revision");

  System.out.println("PASS native exact orphan PNG/WAV receipt controls incl approved follow-up, actual read checkpoint/status/replay and revised prefix recovery, wrong project/stale unrelated/ordinary held, no source IO from selector");
 }
}
