package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.function.*;
import java.text.Normalizer;
import java.nio.*;
import java.nio.charset.*;
import java.security.MessageDigest;
import org.json.*;
import static pl.localagent.ai.Portable070.*;

/** Research HOLD: independently reviewed typed local-only measurements.
 * No natural-language parser, UI, model authority, native storage or network.
 * Host supplies exact selected directory/path authority and bounded Source;
 * actual SAF handle remains a separate integration gate.
 */
final class ReviewedLocal070 {
 static final String DOMAIN="BobAI/reviewed-local070/1\u0000";
 static final int CAP_BYTES=4*1024*1024;
 static final String HOLD="Nie potwierdziłem zakresu lokalnego odczytu.";
 interface Scope {
  String project() throws Exception;
  String anchor() throws Exception; // host-owned current conversation/selection incarnation SHA
  boolean permits(String project,List<String> selected) throws Exception; // metadata/selection only
 }
 final Scope scope; final NativeReadPilot070.Source source; final Auth auth; final LongSupplier now;
 private String pendingToken; private Map<String,Object> pending;
 ReviewedLocal070(Scope scope,NativeReadPilot070.Source source,Auth auth,LongSupplier now){
  if(scope==null||source==null||auth==null||now==null||!DOMAIN.equals(auth.domain))throw new IllegalArgumentException("scope");
  this.scope=scope;this.source=source;this.auth=auth;this.now=now;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 static boolean id(Object x){return x instanceof String&&((String)x).matches("[A-Za-z0-9_-]{1,48}");}
 static String[] metric(Object tool,Object label){
  for(String[] m:GoalAcceptance069.METRICS)if(m[0].equals(tool)&&m[1].equals(label))return m;return null;
 }
 static int arity(String[] m){return "png".equals(m[0])?2:1;}
 static boolean values(Object x,int arity){
  try{List<Object> a=arr(x);if(a.size()!=arity)return false;for(Object v:a)if(n(v)<0||n(v)>99999999)return false;return true;}catch(Exception e){return false;}
 }
 static boolean lexical(String path){
  if(!GoalFlow068.lexical(path)||GoalFlow068.autoPrivate(path))return false;
  try{validString(path);}catch(Exception e){return false;}
  for(int i=0;i<path.length();){int c=path.codePointAt(i),t=Character.getType(c);
   if(t==Character.CONTROL||t==Character.FORMAT||t==Character.SURROGATE)return false;i+=Character.charCount(c);}
  return true;
 }
 static String alias(String p){
  // Conservative native collision guard (also rejects NFC aliases).
  // Java Locale.ROOT upper/lower expansion is not claimed to implement full
  // Python Unicode casefold for every code point.
  return Normalizer.normalize(p,Normalizer.Form.NFC).toUpperCase(Locale.ROOT).toLowerCase(Locale.ROOT);
 }
 static List<String> paths(Object raw)throws Exception{
  List<Object> a=arr(raw);need(a.size()>=1&&a.size()<=8);List<String> out=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(Object x:a){need(x instanceof String);String p=(String)x;need(lexical(p)&&seen.add(alias(p)));for(String q:out)need(!q.equalsIgnoreCase(p));out.add(p);}
  return out;
 }
 static Map<String,Object> prepare(Map<String,Object> trusted,Object selected,Map<String,Object> proposal,Scope scope)throws Exception{
  // Goal authority is independently provided by host; equality is not authorization by itself.
  need(bounded(trusted,16000)&&bounded(proposal,16000));
  Map<String,Object> spec=copy(trusted);need(same(spec,copy(proposal)));need(keys(spec,"goal_sha","project","outcome","observations","criteria")&&sha(spec.get("goal_sha"))&&sha(spec.get("project"))&&one(spec.get("outcome"),"observe","compare"));
  List<String> picked=paths(selected);List<Object> obs=arr(spec.get("observations")),rules=arr(spec.get("criteria"));
  need(obs.size()>=1&&obs.size()<=6&&rules.size()<=6);
  Map<String,Map<String,Object>> rows=new LinkedHashMap<>();Set<String> seen=new HashSet<>(),usedPaths=new HashSet<>();
  for(Object x:obs){
   Map<String,Object> o=obj(x);need(keys(o,"id","path","tool","metric")&&id(o.get("id"))&&!rows.containsKey(o.get("id")));
   String path=s(o,"path"),tool=s(o,"tool"),name=s(o,"metric");String[] m=metric(tool,name);
   need(picked.contains(path)&&lexical(path)&&m!=null&&GoalFlow068.ext(path).equals(tool.equals("csvstructure")?".csv":"."+tool));
   need(seen.add(canonical(Arrays.asList(path,tool,name))));rows.put(s(o,"id"),o);usedPaths.add(path);
  }
  need(usedPaths.equals(new HashSet<>(picked)));
  if("observe".equals(spec.get("outcome")))need(rules.isEmpty());
  else {
   need(!rules.isEmpty());Set<String> used=new HashSet<>(),ruleSeen=new HashSet<>();
   for(Object x:rules){
    Map<String,Object> r=obj(x);need(keys(r,"lhs","relation","rhs")&&rows.containsKey(r.get("lhs"))&&one(r.get("relation"),"=","<",">","<=",">=")&&ruleSeen.add(digest(r)));
    String l=s(r,"lhs");Map<String,Object> left=rows.get(l),rhs=obj(r.get("rhs"));used.add(l);String[] m=metric(left.get("tool"),left.get("metric"));
    if(keys(rhs,"literal")){need(values(rhs.get("literal"),arity(m)));if("png".equals(m[0]))for(Object v:arr(rhs.get("literal")))need(n(v)>0);}
    else if(keys(rhs,"observation")){String right=s(rhs,"observation");need(rows.containsKey(right)&&!l.equals(right));Map<String,Object> o=rows.get(right);need(left.get("tool").equals(o.get("tool"))&&left.get("metric").equals(o.get("metric")));used.add(right);}
    else throw new IOException(HOLD);
   }
   need(used.equals(rows.keySet()));
  }
  String proj=s(spec,"project");need(proj.equals(scope.project())&&scope.permits(proj,Collections.unmodifiableList(picked)));
  List<Object> steps=new ArrayList<>();Map<String,Object> mapping=new LinkedHashMap<>();Map<String,String> dedup=new HashMap<>();
  for(Object x:obs){
   Map<String,Object> o=obj(x);String tool=s(o,"tool"),path=s(o,"path"),k=canonical(Arrays.asList(tool,path));
   String sid=dedup.get(k);
   if(sid==null){sid="s"+(steps.size()+1);dedup.put(k,sid);steps.add(map("id",sid,"tool",tool,"args",map("path",path),"effect","local_read"));}
   mapping.put(s(o,"id"),sid);
  }
  Map<String,Object> plan=map("goal_sha",spec.get("goal_sha"),"project",proj,"steps",steps,"constraints",map("local_first",true,"network","none","max_steps",6L));
  plan.put("plan_sha",digest(plan));need(GoalContract068.validPlan(new JSONObject(canonical(plan))));
  Map<String,Object> binding=map("spec",spec,"selected",picked,"plan",plan,"observation_steps",mapping);
  return map("status","ready","binding",binding,"binding_sha",digest(binding));
 }
 static String report(String tool,String path,byte[] raw)throws Exception{
  need(raw!=null&&raw.length<=CAP_BYTES);
  String msg;
  if("json".equals(tool)){
   String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();
   msg=path+": "+JsonKeys052.check(text)+" Nie zapisałem zmian ani nie ujawniam wartości.";
   need(Pattern.compile("^"+Pattern.quote(path)+": Powtórzone klucze w tych samych obiektach JSON: [0-9]+[.]").matcher(msg).find());
  }else{
   need(NativeReadPilot070.validKind(tool));msg=NativeReadPilot070.report(tool,raw);need(NativeReadPilot070.verified(msg,tool));
  }
  need(msg.length()<=1000&&!msg.isEmpty()&&!PersonalMemory.sensitive(msg)&&ProjectReadPolicy.scrub(msg).equals(msg));return msg;
 }
 static Map<String,Object> result(Map<String,Object> step,byte[] raw)throws Exception{
  String path=s(obj(step.get("args")),"path"),tool=s(step,"tool"),msg=report(tool,path,raw);
  Map<String,Object> r=map("id",step.get("id"),"status","verified","message",msg,"evidence",map("source_sha",digestBytes(raw),"report_sha",digest(msg),"step_sha",digest(step)));
  need(GoalContract068.validResult(new JSONObject(canonical(step)),new JSONObject(canonical(r))));return r;
 }
 static List<Object> readValues(String tool,String metric,String path,String report)throws Exception{
  String[] m=metric(tool,metric);need(m!=null);String text=NaturalChat.fold(report),prefix=NaturalChat.fold(path)+": ";
  if("json".equals(tool)&&text.startsWith(prefix))text=text.substring(prefix.length());
  Matcher v=Pattern.compile(m[3]).matcher(text);need(v.find());List<Object> out=new ArrayList<>();
  for(int i=1;i<=v.groupCount();i++)out.add(Long.parseLong(v.group(i)));need(values(out,arity(m)));return out;
 }
 static boolean compare(long x,long y,String op){switch(op){case "=":return x==y;case "<":return x<y;case ">":return x>y;case "<=":return x<=y;case ">=":return x>=y;default:throw new IllegalArgumentException("relation");}}
 private static Map<String,Object> finalizeResult(Map<String,Object> prepared,Map<String,Object> results,Map<String,Object> verified)throws Exception{
  Map<String,Object> b=obj(prepared.get("binding")),spec=obj(b.get("spec")),mapping=obj(b.get("observation_steps")),plan=obj(b.get("plan"));
  Map<String,Object> values=map();Set<String> ids=new HashSet<>();
  for(Object x:arr(plan.get("steps"))){Map<String,Object> step=obj(x);String sid=s(step,"id");ids.add(sid);
   Map<String,Object> r=obj(results.get(sid));need("verified".equals(r.get("status"))&&same(r,verified.get(sid))&&GoalContract068.validResult(new JSONObject(canonical(step)),new JSONObject(canonical(r))));}
  need(ids.equals(results.keySet())&&ids.equals(verified.keySet()));
  for(Object x:arr(spec.get("observations"))){Map<String,Object> o=obj(x);Map<String,Object> r=obj(results.get(s(mapping,s(o,"id"))));
   values.put(s(o,"id"),readValues(s(o,"tool"),s(o,"metric"),s(o,"path"),s(r,"message")));}
  if("observe".equals(spec.get("outcome")))return map("status","verified","outcome","observe","values",values);
  List<Object> out=new ArrayList<>();boolean all=true;
  for(Object x:arr(spec.get("criteria"))){Map<String,Object> r=obj(x),right=obj(r.get("rhs"));String lhs=s(r,"lhs"),op=s(r,"relation");
   List<Object> a=arr(values.get(lhs)),z=arr(right.containsKey("literal")?right.get("literal"):values.get(s(right,"observation")));need(a.size()==z.size());boolean met=true;
   for(int i=0;i<a.size();i++)met&=compare(n(a.get(i)),n(z.get(i)),op);all&=met;out.add(map("lhs",lhs,"relation",op,"actual",a,"target",z,"met",met));}
  return map("status","verified","outcome","compare","criteria",out,"all_met",all);
 }
 String anchor()throws Exception{String a=scope.anchor();need(sha(a));return a;}
 synchronized Map<String,Object> preview(String goal,List<String> selected,Map<String,Object> hostRows,Map<String,Object> proposal,boolean explicit)throws Exception{
  need(explicit&&GoalFlow068.validText(goal)&&bounded(hostRows,16000)&&keys(hostRows,"outcome","observations","criteria"));
  String initial=anchor(),project=scope.project();need(sha(project));Map<String,Object> spec=copy(hostRows);
  String goalSha=NativeReadPilot070.strHash(goal);spec.put("goal_sha",goalSha);spec.put("project",project);
  Map<String,Object> p=prepare(spec,selected,proposal,scope);need(initial.equals(anchor())&&project.equals(scope.project()));
  Map<String,Object> row=map("id",UUID.randomUUID().toString().replace("-",""),"spec",spec,"selected",paths(obj(p.get("binding")).get("selected")),"goal_sha",goalSha,"anchor",initial,"expires",now.getAsLong()+120,"binding_sha",p.get("binding_sha"));
  String token=auth.seal(row);pendingToken=token;pending=copy(row);
  return map("token",token,"plan",obj(p.get("binding")).get("plan"),"review",copy(spec),"source_read",false,"network",false);
 }
 void current(Map<String,Object> row)throws Exception{
  Map<String,Object> spec=obj(row.get("spec"));List<String> selected=paths(row.get("selected"));String project=s(spec,"project");
  need(!Thread.currentThread().isInterrupted()&&now.getAsLong()<=n(row,"expires")&&s(row,"anchor").equals(anchor())&&project.equals(scope.project())&&scope.permits(project,Collections.unmodifiableList(selected)));
 }
 synchronized Map<String,Object> select(String token,String goal,boolean explicit,Consumer<Map<String,Object>> afterRead)throws Exception{
  need(explicit&&pending!=null&&token!=null&&token.length()<=Portable070.CAP&&pendingToken!=null&&MessageDigest.isEqual(utf8(token),utf8(pendingToken))&&same(auth.open(token),pending));
  Map<String,Object> row=copy(pending);need(GoalFlow068.validText(goal)&&NativeReadPilot070.strHash(goal).equals(row.get("goal_sha")));current(row);
  Map<String,Object> spec=obj(row.get("spec")),p=prepare(spec,row.get("selected"),spec,scope);need(p.get("binding_sha").equals(row.get("binding_sha")));
  pending=null;pendingToken=null; // consume exact host token before any source read
  Map<String,Object> results=map(),verified=map();long reads=0;
  try{
   List<Object> steps=arr(obj(obj(p.get("binding")).get("plan")).get("steps"));
   for(Object x:steps){Map<String,Object> st=obj(x);current(row);String path=s(obj(st.get("args")),"path");need(source.available(path));
    byte[] raw=source.read(path);reads++;Map<String,Object> v=result(st,raw);results.put(s(st,"id"),v);if(afterRead!=null)afterRead.accept(copy(st));current(row);}
   for(Object x:steps){Map<String,Object> st=obj(x);current(row);String path=s(obj(st.get("args")),"path");need(source.available(path));
    byte[] raw=source.read(path);reads++;Map<String,Object> v=result(st,raw);need(same(v,results.get(s(st,"id"))));verified.put(s(st,"id"),v);}
   current(row);need(same(p,prepare(spec,row.get("selected"),spec,scope)));Map<String,Object> v=finalizeResult(p,results,verified);
   v.put("read_count",reads);v.put("unique_sources",(long)steps.size());v.put("network",false);v.put("writes",false);return v;
  }catch(Exception e){return map("status","inconclusive","read_count",reads,"network",false,"writes",false);}
 }
}
