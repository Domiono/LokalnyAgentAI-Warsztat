package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import static pl.localagent.ai.Portable070.*;

/** Actual JVM synthetic file-backed providers. Not SAF, Keystore or Android UI. */
final class TestReviewedLocal070 {
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Attempt {void run()throws Exception;}
 static void held(Attempt f)throws Exception{boolean h=false;try{f.run();}catch(Exception e){h=true;}check(h,"expected HOLD");}
 static final class Host implements ReviewedLocal070.Scope,NativeReadPilot070.Source {
  final Path root;String project,anchor;long now=1000;int reads,metadata;boolean permit=true;
  Host(Path root,String p)throws Exception{this.root=root;project=p;anchor=digest("initial");}
  public String project(){return project;}
  public String anchor(){return anchor;}
  public boolean permits(String p,List<String> selected){return permit&&project.equals(p);}
  Path safe(String name)throws Exception{
   Path p=root.resolve(name).normalize();if(!p.startsWith(root))throw new IOException("scope");
   Path q=root;for(Path part:root.relativize(p)){q=q.resolve(part);if(Files.isSymbolicLink(q))throw new IOException("link");}return p;
  }
  public boolean available(String p)throws Exception{metadata++;Path f=safe(p);return Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&Files.size(f)<=ReviewedLocal070.CAP_BYTES;}
  public byte[] read(String p)throws Exception{Path f=safe(p);if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||Files.size(f)>ReviewedLocal070.CAP_BYTES)throw new IOException("file");reads++;return Files.readAllBytes(f);}
  ReviewedLocal070 adapter(){return new ReviewedLocal070(this,this,new Auth(new byte[32],ReviewedLocal070.DOMAIN),()->now);}
 }
 static List<String> selected(Map<String,Object> v){List<String> r=new ArrayList<>();for(Object p:arr(v.get("selected")))r.add((String)p);return r;}
 static Map<String,Object> offer(ReviewedLocal070 r,Map<String,Object> v)throws Exception{return r.preview(s(v,"goal"),selected(v),obj(v.get("rows")),obj(v.get("spec")),true);}
 static void noRead(Host h,int before,int meta){check(h.reads==before&&h.metadata==meta,"no reads or source probes before review");}
 static void mainCases(Path root,Map<String,Object> input)throws Exception{
  Host h=new Host(root,s(input,"project"));ReviewedLocal070 r=h.adapter();List<Object> cases=arr(input.get("cases"));List<Object> tokens=new ArrayList<>();
  for(Object raw:cases){
   Map<String,Object> v=obj(raw);int reads=h.reads,meta=h.metadata;
   Map<String,Object> x=offer(r,v);noRead(h,reads,meta);
   check(same(x.get("plan"),v.get("plan")),s(v,"name")+" exact Python plan");tokens.add(x.get("token"));
   Map<String,Object> out=r.select(s(x,"token"),s(v,"goal"),true,null);
   check(same(out,v.get("expected")),s(v,"name")+" exact output: "+canonical(out));
   held(()->r.select(s(x,"token"),s(v,"goal"),true,null));check(h.reads-reads==n(out,"read_count"),"no replay reads");
   System.out.println("PASS "+s(v,"name")+" exact Python typed plan/result; "+out.get("read_count")+" real file reads");
  }
  // Foreign/changed host proposals, unsupported tool, duplicate observation,
  // incompatible observation RHS, malformed/unknown slots and selected path.
  Map<String,Object> v=obj(cases.get(0));String goal=s(v,"goal");
  Map<String,Object> original=obj(v.get("rows"));List<String> paths=selected(v);int before=h.reads,meta=h.metadata;
  held(()->r.preview(goal,paths,original,obj(v.get("spec")),false));
  Map<String,Object> mismatch=copy(v.get("spec"));mismatch.put("outcome","observe");
  held(()->r.preview(goal,paths,original,mismatch,true));
  List<String> extra=new ArrayList<>(paths);extra.add("Obcy.csv");held(()->r.preview(goal,extra,original,obj(v.get("spec")),true));
  for(String bad:new String[]{"../Obcy.wav","Pomiary/Pr\u202eóbka.wav","haslo.wav","/Obcy.wav"}){
   Map<String,Object> row=copy(original);for(Object z:arr(row.get("observations")))obj(z).put("path",bad);
   Map<String,Object> spec=copy(row);spec.put("goal_sha",NativeReadPilot070.strHash(goal));spec.put("project",h.project);
   held(()->r.preview(goal,Arrays.asList(bad),row,spec,true));
  }
  for(String kind:new String[]{"tool","metric","duplicate","duplicateIdentity","rhs","literal","unbound"}){
   Map<String,Object> row=copy(original);List<Object> obs=arr(row.get("observations"));List<Object> rules=arr(row.get("criteria"));
   Map<String,Object> a=obj(obs.get(0)),rule=obj(rules.get(0));
   switch(kind){
    case "tool":a.put("tool","exec");break;
    case "metric":a.put("metric","dowolne pole modelu");break;
    case "duplicate":obs.add(copy(a));break;
    case "duplicateIdentity":Map<String,Object> dupe=copy(a);dupe.put("id","new");obs.add(dupe);rules.add(map("lhs","new","relation","=","rhs",map("literal",Arrays.asList(16000L))));break;
    case "rhs":rule.put("rhs",map("observation",obj(obs.get(1)).get("id")));break;
    case "literal":rule.put("rhs",map("literal",Arrays.asList(true)));break;
    case "unbound":rules.remove(1);break;
   }
   Map<String,Object> spec=copy(row);spec.put("goal_sha",NativeReadPilot070.strHash(goal));spec.put("project",h.project);
   held(()->r.preview(goal,paths,row,spec,true));
  }
  // Same actual independent selection must not alias case or normalization.
  for(String alt:new String[]{paths.get(0).toLowerCase(Locale.ROOT),java.text.Normalizer.normalize(paths.get(0),java.text.Normalizer.Form.NFD)}){
   check(!alt.equals(paths.get(0)),"different spelling");
   Map<String,Object> row=copy(original);obj(arr(row.get("observations")).get(1)).put("path",alt);
   Map<String,Object> spec=copy(row);spec.put("goal_sha",NativeReadPilot070.strHash(goal));spec.put("project",h.project);
   held(()->r.preview(goal,Arrays.asList(paths.get(0),alt),row,spec,true));
  }
  held(()->parse("{\"outcome\":\"observe\",\"outcome\":\"compare\"}"));held(()->parse("{\"x\":1.5}"));
  noRead(h,before,meta);
  Map<String,Object> x=offer(r,v);String token=s(x,"token");
  held(()->r.select(token+" ",goal,true,null));char[] enormous=new char[Portable070.CAP+1];Arrays.fill(enormous,'x');held(()->r.select(new String(enormous),goal,true,null));held(()->r.select(token,goal+"?",true,null));held(()->r.select(token,goal,false,null));
  ReviewedLocal070 foreign=h.adapter();held(()->foreign.select(token,goal,true,null));byte[] wrongKey=new byte[32];wrongKey[0]=1;held(()->new Auth(wrongKey,ReviewedLocal070.DOMAIN).open(token));noRead(h,before,meta);
  h.anchor=digest("changed generation");held(()->r.select(token,goal,true,null));noRead(h,before,meta);
  x=offer(r,v);final String expired=s(x,"token");h.now+=121;held(()->r.select(expired,goal,true,null));noRead(h,before,meta);h.now=1000;
  x=offer(r,v);final String wrong=s(x,"token");h.project=digest("other");held(()->r.select(wrong,goal,true,null));noRead(h,before,meta);h.project=s(input,"project");
  x=offer(r,v);final String denied=s(x,"token");h.permit=false;held(()->r.select(denied,goal,true,null));noRead(h,before,meta);h.permit=true;
  System.out.println("PASS malformed/disagreement/unsafe paths, wrong token/goal/project, expiry, generation/selection drift and no pre-review reads");
  // Native-like file-backed mutation and exact independent re-read.
  Map<String,Object> changing=obj(cases.get(3));Path change=h.safe(selected(changing).get(0));byte[] old=Files.readAllBytes(change);
  x=offer(r,changing);String t=s(x,"token");Map<String,Object> out;
  try{out=r.select(t,s(changing,"goal"),true,st->{try{Files.write(change,utf8("Kolumna\nZ\n"));}catch(Exception e){throw new RuntimeException(e);}});}finally{Files.write(change,old);}
  check("inconclusive".equals(out.get("status"))&&!out.containsKey("values"),"changed source no values");held(()->r.select(t,s(changing,"goal"),true,null));
  x=offer(r,obj(cases.get(1)));String t2=s(x,"token");Map<String,Object> scopeChange=r.select(t2,s(obj(cases.get(1)),"goal"),true,st->{try{h.anchor=digest("accepted newer host turn");}catch(Exception e){throw new RuntimeException(e);}});
  check("inconclusive".equals(scopeChange.get("status"))&&n(scopeChange,"read_count")==1&&!scopeChange.containsKey("criteria"),"scope changes stop next step");
  // Explicit host thread cancellation after the first actual read.
  x=offer(r,obj(cases.get(1)));String t3=s(x,"token");Map<String,Object> interrupted;
  try{interrupted=r.select(t3,s(obj(cases.get(1)),"goal"),true,st->Thread.currentThread().interrupt());}finally{Thread.interrupted();}
  check("inconclusive".equals(interrupted.get("status"))&&n(interrupted,"read_count")==1&&!interrupted.containsKey("criteria"),"cancel stops next read");
  Map<String,Object> jcase=obj(cases.get(1));Path json=h.safe(selected(jcase).get(0));byte[] jsonOld=Files.readAllBytes(json);x=offer(r,jcase);
  try{Files.write(json,utf8("{"));out=r.select(s(x,"token"),s(jcase,"goal"),true,null);check("inconclusive".equals(out.get("status"))&&!out.containsKey("criteria"),"invalid JSON");}finally{Files.write(json,jsonOld);}
  // Real external symlink and absent file, no outside byte read.
  Path outside=root.getParent().resolve("outside.csv"),link=root.resolve("Link.csv");
  Files.write(outside,utf8("Kolumna\nTajemnica\n"));
  try{
   Files.createSymbolicLink(link,outside);
   Map<String,Object> row=map("outcome","observe","observations",Arrays.asList(map("id","o","path","Link.csv","tool","csvstructure","metric","rekordy")),"criteria",Collections.emptyList());
   Map<String,Object> spec=copy(row);spec.put("goal_sha",NativeReadPilot070.strHash(goal));spec.put("project",h.project);
   int prior=h.reads;Map<String,Object> review=r.preview(goal,Arrays.asList("Link.csv"),row,spec,true);out=r.select(s(review,"token"),goal,true,null);
   check("inconclusive".equals(out.get("status"))&&h.reads==prior,"symlink no source bytes");
   Files.delete(link);review=r.preview(goal,Arrays.asList("Link.csv"),row,spec,true);out=r.select(s(review,"token"),goal,true,null);
   check("inconclusive".equals(out.get("status"))&&h.reads==prior,"missing file no source bytes");
  }finally{Files.deleteIfExists(link);Files.deleteIfExists(outside);}
  System.out.println("PASS actual external symlink and absent file held before source bytes");
  System.out.println("PASS changed bytes/accepted host turn/invalid JSON inconclusive, consumed token cannot replay");
  // Return actual signed preview tokens for cross-runtime HMAC validation.
  System.out.println("TOKENS "+canonical(tokens));
 }
 public static void main(String[] args)throws Exception{mainCases(Paths.get(args[0]).toRealPath(),obj(parse(new String(Files.readAllBytes(Paths.get(args[1])),java.nio.charset.StandardCharsets.UTF_8))));}
}
