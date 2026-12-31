package pl.localagent.ai;
import java.io.*;import java.util.*;import java.nio.file.*;import java.nio.file.attribute.*;import java.nio.charset.*;import java.nio.*;import java.security.*;
import static pl.localagent.ai.Portable070.*;
/** Actual synthetic local text comparison through read-only Runner070, then host challenge. */
public final class TestChallenge070{
 final Path root;final String project;final Map<String,Object>plan;final Map<String,Map<String,Object>> exact=new HashMap<>();final Map<String,Map<String,Object>> observed=new HashMap<>();
 TestChallenge070(Path root,Map<String,Object>plan)throws Exception{this.root=root.toRealPath();project=digestBytes(utf8(this.root.toString()));this.plan=plan;if(!project.equals(obj(plan.get("contract")).get("project")))throw new IOException("project");for(Object x:Runner070.steps(plan))exact.put(s(obj(x),"id"),obj(x));}
 boolean authorized(Map<String,Object>step)throws Exception{return exact.containsKey(step.get("id"))&&same(step,exact.get(step.get("id")))&&root.toRealPath().equals(root);}
 byte[] source(String name)throws Exception{
  if(!name.matches("[A-Za-z0-9_-]+\\.txt"))throw new IOException("exact text path");Path f=root.resolve(name);if(Files.isSymbolicLink(f)||!f.toRealPath().startsWith(root)||!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS))throw new IOException("scope");
  BasicFileAttributes before=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(before.size()>65536)throw new IOException("text cap");
  byte[] b=Files.readAllBytes(f);BasicFileAttributes after=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(b.length>65536||b.length!=after.size()||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Objects.equals(before.fileKey(),after.fileKey()))throw new Runner070.Retry();
  String t=decodeText(b);if(!ProjectReadPolicy.scrub(t).equals(t))throw new IOException("private text");return b;
 }
 static String decodeText(byte[] b)throws Exception{return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();}
 Map<String,Object> hashResult(Map<String,Object>s,byte[] raw)throws Exception{
  String path=s(obj(s.get("args")),"path"),report=FileHash055.report(new ByteArrayInputStream(raw),null);
  return Runner070.result(s,"verified",map("path",path,"source_sha",digestBytes(raw),"step_sha",digest(s),"report_sha",digest(report)),report);
 }
 boolean historicalHash(Map<String,Object>s,Map<String,Object>r,Map<String,Object>d)throws Exception{
  if(!authorized(s)||!d.isEmpty()||!Runner070.validResult(s,r)||!"verified".equals(r.get("status")))return false;
  Map<String,Object>e=obj(r.get("evidence"));return keys(e,"path","source_sha","step_sha","report_sha")&&obj(s.get("args")).get("path").equals(e.get("path"))&&sha(e.get("source_sha"))&&s(r,"message").contains(s(e,"source_sha"))&&digest(s).equals(e.get("step_sha"))&&digest(r.get("message")).equals(e.get("report_sha"));
 }
 Map<String,Object> hash(Map<String,Object>s,Map<String,Object>d)throws Exception{
  if(!authorized(s)||!d.isEmpty())throw new IOException("authority");String path=s(obj(s.get("args")),"path");byte[]raw=source(path);Map<String,Object>r=hashResult(s,raw);if(!digestBytes(raw).equals(digestBytes(source(path))))throw new Runner070.Retry();observed.put(s(s,"id"),r);return r;
 }
 boolean verifyHash(Map<String,Object>s,Map<String,Object>r,Map<String,Object>d)throws Exception{return historicalHash(s,r,d)&&same(observed.get(s.get("id")),r)&&same(hashResult(s,source(s(obj(s.get("args")),"path"))),r);}
 List<Object> paths(Map<String,Object>s){return arr(obj(s.get("args")).get("paths"));}
 List<Object> hashes(Map<String,Object>s,Map<String,Object>d)throws Exception{
  List<Object>paths=paths(s),ids=arr(obj(s.get("args")).get("source_ids"));if(paths.size()!=2||ids.size()!=2||d.size()!=2)throw new IOException("dependency");List<Object> hashes=new ArrayList<>();
  for(int i=0;i<2;i++){Object id=ids.get(i);Map<String,Object>src=exact.get(id),rec=obj(d.get(id));if(src==null||!paths.get(i).equals(obj(src.get("args")).get("path"))||!historicalHash(src,rec,map()))throw new IOException("dependency");hashes.add(obj(rec.get("evidence")).get("source_sha"));}
  return hashes;
 }
 Map<String,Object> compare(Map<String,Object>s,Map<String,Object>d)throws Exception{
  if(!authorized(s))throw new IOException("authority");List<Object> paths=paths(s),hashes=hashes(s,d);byte[] a=source((String)paths.get(0)),b=source((String)paths.get(1));
  if(!hashes.equals(Arrays.asList(digestBytes(a),digestBytes(b))))return Runner070.result(s,"inconclusive",map(),"Źródło zmieniło się od pomiaru.");
  String report=TextDiff053.report(decodeText(a),decodeText(b));if(!report.startsWith("Różnice tekstowe:")||report.length()>1800||!ProjectReadPolicy.scrub(report).equals(report))return Runner070.result(s,"inconclusive",map(),"Nie potwierdziłem porównania.");
  if(!hashes.equals(Arrays.asList(digestBytes(source((String)paths.get(0))),digestBytes(source((String)paths.get(1))))))throw new Runner070.Retry();
  Map<String,Object>r=Runner070.result(s,"verified",map("paths",paths,"source_sha",hashes,"report_sha",Challenge070.textSha(report),"step_sha",digest(s)),report);observed.put(s(s,"id"),r);return r;
 }
 boolean savedCompare(Map<String,Object>s,Map<String,Object>r,Map<String,Object>d)throws Exception{Map<String,Object>e=obj(r.get("evidence"));return authorized(s)&&Runner070.validResult(s,r)&&"verified".equals(r.get("status"))&&keys(e,"paths","source_sha","report_sha","step_sha")&&same(paths(s),e.get("paths"))&&same(hashes(s,d),e.get("source_sha"))&&Challenge070.textSha(s(r,"message")).equals(e.get("report_sha"))&&digest(s).equals(e.get("step_sha"))&&s(r,"message").startsWith("Różnice tekstowe:");}
 boolean verifyCompare(Map<String,Object>s,Map<String,Object>r,Map<String,Object>d)throws Exception{return savedCompare(s,r,d)&&same(observed.get(s.get("id")),r)&&same(compare(s,d),r);}
 Map<String,Runner070.Tool> registry(Map<String,Object>catalog)throws Exception{Map<String,Runner070.Tool>reg=new HashMap<>();for(Object o:arr(catalog.get("tools"))){Map<String,Object>meta=obj(o);String k=s(meta,"id");if(k.equals("text_hash"))reg.put(k,new Runner070.Tool(meta,this::authorized,this::hash,this::verifyHash,this::historicalHash));else if(k.equals("text_diff_receipt"))reg.put(k,new Runner070.Tool(meta,this::authorized,this::compare,this::verifyCompare,this::savedCompare));else throw new IOException("tool");}return reg;}
 boolean unchanged(Map<String,Object>r)throws Exception{List<Object>paths=arr(r.get("paths")),h=arr(r.get("source_sha"));return h.equals(Arrays.asList(digestBytes(source((String)paths.get(0))),digestBytes(source((String)paths.get(1)))));}
 Map<String,Object> liveFromVerified(Runner070.Store store,Auth auth,Map<String,Runner070.Tool>reg)throws Exception{
  Map<String,Object>r=Runner070.read(store.load(),plan,reg,auth);if(!"done".equals(r.get("phase")))throw new IOException("unfinished");List<Object>rows=arr(r.get("steps"));if(rows.size()!=3)throw new IOException("steps");for(Object x:rows)if(!"verified".equals(obj(x).get("status")))throw new IOException("unverified");
  Map<String,Object>last=obj(rows.get(2)),result=obj(last.get("result")),e=obj(result.get("evidence"));
  Map<String,Object>receipt=map("paths",e.get("paths"),"source_sha",e.get("source_sha"),"report",result.get("message"),"report_sha",e.get("report_sha"));
  if(!unchanged(receipt))throw new IOException("source drift");String goal=Challenge070.textSha("Pokaż różnice tekstowe plików Stary.txt i Nowy.txt\nwynik.txt");
  Map<String,Object>x=map("incarnation",Challenge070.uuid(),"generation",1L,"project",project,"goal_sha",goal,"mode","export_proposal","receipt",receipt,"pending",map("id",Challenge070.uuid(),"status","waiting","output","wynik.txt","preview_sha",null),"revoked",null);
  x.put("plan_sha",Challenge070.planSha(x));return x;
 }
 static Object read(Path p)throws Exception{return parse(decode(Files.readAllBytes(p)));}
 static void assertTrue(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static void emit(String role,Object data)throws Exception{System.out.println(role+" "+canonical(data));}
 public static void main(String[] args)throws Exception{
  String mode=args[0];Path work=Paths.get(args[1]);Map<String,Object>plan=obj(read(work.resolve("plan.json"))),cat=obj(read(work.resolve("catalog.json")));byte[] k=Files.readAllBytes(work.resolve("host-keys"));assertTrue(k.length==96,"test keys");
  Auth runner=new Auth(Arrays.copyOfRange(k,0,32)),live=new Auth(Arrays.copyOfRange(k,32,64),Challenge070.LIVE_DOMAIN),ch=new Auth(Arrays.copyOfRange(k,64,96),Challenge070.CH_DOMAIN);Arrays.fill(k,(byte)0);
  TestChallenge070 provider=new TestChallenge070(work.resolve("project"),plan);Map<String,Runner070.Tool>reg=provider.registry(cat);Runner070.Store receiptStore=new Runner070.Store(work);FilePairStore070 pair=new FilePairStore070(work);Challenge070 bridge=new Challenge070(pair,live,ch,provider::unchanged,()->1000L);
  if(mode.equals("init")){
   Map<String,Object>r=Runner070.run(plan,plan,reg,receiptStore,runner,false,()->false,e->{emit("EVENT",e);},()->System.nanoTime()/1000000L);
   assertTrue("done".equals(r.get("phase")),"read plan");for(Object x:arr(r.get("steps")))assertTrue("verified".equals(obj(x).get("status")),"verified reads");
   Map<String,Object>active=provider.liveFromVerified(receiptStore,runner,reg);bridge.initializeReadReceipt(active);emit("ACTIVE",active);return;
  }
  Map<String,Object>active=pair.transaction(x->bridge.live(x));assertTrue(active!=null,"live");
  if(mode.equals("flow")){
   Map<String,Object>advisory=obj(read(work.resolve("real-advisory.json")));String falseText=s(advisory,"text");Map<String,Object>start=bridge.beginIngress("falsecancel",falseText);
   Map<String,Object>choice=bridge.finishAdvisory(start,"falsecancel",falseText,s(advisory,"role"),n(advisory,"confidence_milli")/1000.0,n(advisory,"margin_milli")/1000.0);assertTrue("choice".equals(choice.get("kind")),"advisory only");assertTrue(same(active,pair.transaction(x->bridge.live(x))),"no automatic action");emit("FALSE_CANCEL_CHOICE",choice);
   assertTrue("kept".equals(bridge.choose(s(choice,"id"),"keep_task","keep1").get("kind")),"keep");assertTrue(same(active,pair.transaction(x->bridge.live(x))),"keep unchanged");
   Map<String,Object>old=bridge.beginIngress("older","Odpuść plik, pokaż wynik tutaj.");Map<String,Object>latest=bridge.beginIngress("newer","Nie potrzebuję eksportu, chcę porównanie.");
   assertTrue("superseded".equals(bridge.finishAdvisory(old,"older","Odpuść plik, pokaż wynik tutaj.","cancel",.8,.4).get("kind")),"late stale advisory");
   choice=bridge.finishAdvisory(latest,"newer","Nie potrzebuję eksportu, chcę porównanie.","cancel",.8,.4);emit("CHOICE",choice);return;
  }
  if(mode.equals("choose")){
   Map<String,Object>r=bridge.choose(args[2],"cancel_output","control1");emit("RESULT",r);return;
  }
  if(mode.equals("stale")){
   Map<String,Object>old=obj(read(work.resolve("old.json")));assertTrue(!bridge.proposalComplete(Challenge070.ticket(old),s(obj(old.get("pending")),"id"),utf8(s(obj(old.get("receipt")),"report"))),"old callback");boolean held=false;try{bridge.choose(args[2],"cancel_output","control2");}catch(IOException e){held=true;}
   assertTrue(held&&!bridge.authorizeWrite(),"stale choice");emit("STALE",map("held",true));return;
  }
  if(mode.equals("direct")){
   Map<String,Object>h=bridge.beginIngress("old","Mam pytanie.");Map<String,Object>r=bridge.directCancel(Challenge070.ticket(active),"button1");
   assertTrue("cancelled".equals(r.get("kind"))&&"superseded".equals(bridge.finishAdvisory(h,"old","Mam pytanie.","cancel",.9,.8).get("kind")),"direct no prompt");emit("DIRECT",r);return;
  }
  throw new IOException("mode");
 }
}
