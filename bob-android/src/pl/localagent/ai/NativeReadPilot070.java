package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.function.*;import java.nio.charset.*;import java.nio.*;
import static pl.localagent.ai.Portable070.*;
/** Optional typed host-only read pilot. No model authority or effectful tools. */
final class NativeReadPilot070{
 static final String KIND="local_read_pilot070",ACTIVE="local_goal_pilot_active070_HOLD",CHECKPOINT="local_goal_pilot070_native_HOLD";
 static final String ENABLED="local_goal_pilot_opt_in070";
 static final String HOLD="Nie potwierdziłem zakresu lokalnego planu. Niczego nie zmieniam.";
 static final String LIVE_DOMAIN="BobAI/read-pilot070/1\u0000",RUN_DOMAIN="BobAI/read-pilot-run070/1\u0000";
 interface Source{boolean available(String path)throws Exception;byte[] read(String path)throws Exception;default String publicationIdentity(String path)throws Exception{return null;} default boolean healthOwner()throws Exception{return false;} default String healthIdentity(String path)throws Exception{return null;} default byte[] healthRead(String path,String expected)throws Exception{throw new IOException(HOLD);}}
 final Source source;final String project;
 NativeReadPilot070(String project,Source source){if(!sha(project)||source==null)throw new IllegalArgumentException("scope");this.project=project;this.source=source;}
 static Map<String,Object> schema(Map<String,Object> props,List<Object> required){return map("type","object","properties",props,"required",required,"additionalProperties",false);}
 static Map<String,Object> string(int cap){return map("type","string","maxLength",(long)cap);}
 static Map<String,Object> strEnum(int cap,List<Object> vals){return map("type","string","maxLength",(long)cap,"enum",vals);}
 static Map<String,Object> meta(String id,String description,Map<String,Object> schema,boolean retry,int deps,String verifier){return map("id",id,"description",description,"effect","local_read","network","none","availability","available","verifier",verifier,"retry_exact",retry,"prerequisites",(long)deps,"receipt_policy","historical_receipt","input_schema",schema);}
 static List<Object> longs(long[] values){List<Object> out=new ArrayList<>();for(long v:values)out.add(v);return out;}
 static String strHash(String x)throws Exception{return digestBytes(utf8(x));}
 static boolean exactPath(String path){return GoalFlow068.lexical(path)&&!GoalFlow068.autoPrivate(path);}
 static boolean validKind(String kind){return one(kind,"png","wav","csvstructure");}
 static String report(String tool,byte[] raw)throws Exception{
  if(tool.equals("png"))return PngInfo052.report(Arrays.copyOf(raw,Math.min(33,raw.length)),raw.length);
  if(tool.equals("wav"))return WavCheck055.reportStream(new ByteArrayInputStream(raw));
  if(tool.equals("csvstructure"))return CsvCheck053.report(StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString());
  throw new IOException("tool");
 }
 static boolean verified(String text,String tool){return text!=null&&text.length()<=1000&&!text.isEmpty()&&!PersonalMemory.sensitive(text)&&ProjectReadPolicy.scrub(text).equals(text)&&(tool.equals("png")?text.startsWith("PNG: "):tool.equals("wav")?text.startsWith("WAV PCM 16-bit: "):tool.equals("csvstructure")&&text.startsWith("CSV: separator "));}
 static class Prepared{
  final Map<String,Object> plan,spec;final Map<String,Runner070.Tool> reg;final String read,criteria,summary;final boolean fresh,health;final java.util.concurrent.atomic.AtomicBoolean fatal;
  Prepared(Map<String,Object> plan,Map<String,Object>spec,Map<String,Runner070.Tool> reg,String read,String criteria,String preview,boolean fresh){this(plan,spec,reg,read,criteria,preview,fresh,false,new java.util.concurrent.atomic.AtomicBoolean());}
  Prepared(Map<String,Object> plan,Map<String,Object>spec,Map<String,Runner070.Tool> reg,String read,String criteria,String preview,boolean fresh,boolean health,java.util.concurrent.atomic.AtomicBoolean fatal){this.fresh=fresh;this.health=health;this.fatal=fatal;this.plan=plan;this.spec=spec;this.reg=reg;this.read=read;this.criteria=criteria;summary=preview;}
 }
 Prepared prepareHealth(String body,boolean explicit)throws Exception{return NativeHealth074.prepare(this,body,null,explicit);}
 Prepared restoreHealth(String body,Map<String,Object>spec)throws Exception{return NativeHealth074.prepare(this,body,spec,true);}
 Prepared prepare(String read,String criteria)throws Exception{
  if(!GoalFlow068.validText(read)||!GoalFlow068.validText(criteria))throw new IOException(HOLD);
  GoalFlow068.Goal goal=GoalFlow068.interpret(read);List<GoalAcceptance069.Criterion> rules=GoalAcceptance069.parse(criteria);
  if(goal==null||!Arrays.asList("paired","health","dimensions","structure","audio","metadata").contains(goal.mode)||goal.targets.isEmpty()||rules==null||rules.isEmpty())throw new IOException(HOLD);
  List<GoalFlow068.Step> parsed=GoalFlow068.skeleton(goal,goal.targets);
  return buildBound(read,criteria,parsed,rules,false,strHash(read+"\n"+criteria));
 }
 /** Only a trusted local panel can choose current inspection; never an ordinary chat route. */
 Prepared prepareCurrent(String body,boolean explicitCurrentLocal)throws Exception{
  if(!explicitCurrentLocal||!GoalFlow068.validText(body)||GoalAcceptance069.looks(body))throw new IOException(HOLD);
  List<GoalAcceptance069.Criterion> rules=GoalAcceptance069.parse("Czy te wyniki spełniają warunki: "+body);
  if(rules==null||rules.isEmpty())throw new IOException(HOLD);
  List<GoalFlow068.Step> parsed=new ArrayList<>();Set<String> seen=new LinkedHashSet<>(),paths=new LinkedHashSet<>();
  for(GoalAcceptance069.Criterion rule:rules){
   if(!validKind(rule.tool)||!exactPath(rule.path))throw new IOException(HOLD);
   paths.add(rule.path);if(seen.add(rule.tool+"\0"+rule.path))parsed.add(new GoalFlow068.Step(rule.tool,rule.path,rule.path));
  }
  if(!paths.equals(new HashSet<>(GoalFlow068.paths(body))))throw new IOException(HOLD);
  return buildBound(body,"",parsed,rules,true,strHash("fresh criteria070\n"+body));
 }
 private Prepared buildBound(String read,String criteria,List<GoalFlow068.Step> parsed,List<GoalAcceptance069.Criterion> rules,boolean fresh,String goalSha)throws Exception{
  if(parsed==null||parsed.isEmpty()||parsed.size()+rules.size()>6)throw new IOException(HOLD);
  List<Object> steps=new ArrayList<>(),obs=new ArrayList<>(),pred=new ArrayList<>();Map<String,Object> deps=new LinkedHashMap<>();
  Map<String,Map<String,Object>> exact=new HashMap<>(),sourceStep=new HashMap<>();Map<String,GoalAcceptance069.Criterion> checks=new HashMap<>();Map<String,Map<String,Object>> observed=new HashMap<>();
  StringBuilder preview=new StringBuilder("Lokalny odczyt, bez zapisu i bez internetu.\n");
  for(GoalFlow068.Step x:parsed){
   String key=x.kind+"\0"+x.path;
   if(!validKind(x.kind)||!exactPath(x.path)||!source.available(x.path)||sourceStep.containsKey(key))throw new IOException(HOLD);
   String id="s"+(steps.size()+1);Map<String,Object>s=map("id",id,"tool",x.kind,"effect","local_read","args",map("path",x.path,"requested",x.requested));steps.add(s);deps.put(id,Collections.emptyList());exact.put(id,s);sourceStep.put(key,s);preview.append("Odczyt: ").append(x.path).append("\n");
  }
  Set<String> used=new HashSet<>();
  for(GoalAcceptance069.Criterion rule:rules){
   String key=rule.tool+"\0"+rule.path;if(!sourceStep.containsKey(key))throw new IOException(HOLD);used.add(key);
   String id="s"+(steps.size()+1),oid="o"+(obs.size()+1);Map<String,Object> src=sourceStep.get(key);String sid=s(src,"id");
   Map<String,Object> s=map("id",id,"tool","inspect_receipt","effect","local_read","args",map("source_id",sid,"path",rule.path,"source_tool",rule.tool,"metric",rule.label,"op",rule.op,"values",longs(rule.wanted)));
   steps.add(s);deps.put(id,Arrays.asList(sid));exact.put(id,s);checks.put(id,rule);
   obs.add(map("id",oid,"path",rule.path,"tool",rule.tool,"metric",rule.label));pred.add(map("lhs",oid,"relation",rule.op,"rhs",map("literal",longs(rule.wanted))));
   preview.append("Warunek: ").append(rule.path).append(" — ").append(rule.label).append(" ").append(rule.op).append(" ").append(GoalAcceptance069.nums(rule.wanted)).append("\n");
  }
  if(!used.equals(sourceStep.keySet()))throw new IOException(HOLD);
  Map<String,Object> spec=map("goal_sha",goalSha,"project",project,"outcome","compare","observations",obs,"criteria",pred);
  Map<String,Object> base=map("goal_sha",spec.get("goal_sha"),"project",project,"steps",steps,"constraints",map("local_first",true,"network","none","max_steps",6L));base.put("plan_sha",digest(base));
  Map<String,Runner070.Tool> reg=new HashMap<>();
  Runner070.Authz authority=s->exact.containsKey(s.get("id"))&&same(s,exact.get(s.get("id")))&&exactPath(s(obj(s.get("args")),"path"))&&source.available(s(obj(s.get("args")),"path"));
  Runner070.Verify saved=(s,r,d)->{
   if(!d.isEmpty()||!authority.ok(s)||!Runner070.validResult(s,r)||!"verified".equals(r.get("status")))return false;
   Map<String,Object>e=obj(r.get("evidence"));return keys(e,"report_sha","step_sha","source_sha")&&digest(r.get("message")).equals(e.get("report_sha"))&&digest(s).equals(e.get("step_sha"))&&sha(e.get("source_sha"))&&verified(s(r,"message"),s(s,"tool"));
  };
  Runner070.Call load=(s,d)->{
   if(!d.isEmpty()||!authority.ok(s))throw new IOException(HOLD);String path=s(obj(s.get("args")),"path");byte[] raw=source.read(path);if(raw.length>4*1024*1024)throw new IOException("cap");String h=digestBytes(raw),msg=report(s(s,"tool"),raw);
   if(!h.equals(digestBytes(source.read(path))))throw new Runner070.Retry();
   if(!verified(msg,s(s,"tool")))return Runner070.result(s,"inconclusive",map(),"Nie potwierdziłem odczytu.");
   Map<String,Object> r=Runner070.result(s,"verified",map("report_sha",digest(msg),"step_sha",digest(s),"source_sha",h),msg);observed.clear();observed.put(s(s,"id"),r);return r;
  };
  Runner070.Verify verify=(s,r,d)->{
   if(!saved.ok(s,r,d)||!same(observed.remove(s.get("id")),r))return false;
   byte[] raw=source.read(s(obj(s.get("args")),"path"));if(raw.length>4*1024*1024)throw new IOException("cap");
   if(!digestBytes(raw).equals(obj(r.get("evidence")).get("source_sha")))throw new Runner070.Retry();
   return report(s(s,"tool"),raw).equals(r.get("message"));
  };
  Map<String,Object> readSchema=schema(map("path",string(200),"requested",string(200),"expected",string(64)),Arrays.asList("path","requested"));
  for(Map<String,Object>s:sourceStep.values()){String k=s(s,"tool");reg.put(k,new Runner070.Tool(meta(k,"Odczyt istniejącego lokalnego narzędzia "+k,readSchema,true,0,"source_snapshot"),authority,load,verify,saved));}
  Runner070.Call criterion=(s,d)->{
   if(!authority.ok(s)||!checks.containsKey(s.get("id")))throw new IOException(HOLD);
   String sid=s(obj(s.get("args")),"source_id");if(d.size()!=1||!d.containsKey(sid))throw new IOException(HOLD);
   Map<String,Object> old=obj(d.get(sid));if(!saved.ok(exact.get(sid),old,map()))throw new IOException(HOLD);
   GoalAcceptance069.Criterion rule=checks.get(s.get("id"));String msg=GoalAcceptance069.render(Arrays.asList(rule),Arrays.asList(new GoalFlow068.Step(rule.tool,rule.path,rule.path)),Arrays.asList(s(old,"message")));
   if(!msg.contains("niepotwierdzone 0."))return Runner070.result(s,"inconclusive",map(),"Brak dokładnego pomiaru dla kryterium.");
   return Runner070.result(s,"verified",map("step_sha",digest(s),"receipt_sha",digest(old),"report_sha",digest(msg),"criterion_met",msg.contains("spełnione 1, niespełnione 0,")),msg);
  };
  List<Object> labels=new ArrayList<>();for(String[]m:GoalAcceptance069.METRICS)if(!labels.contains(m[1]))labels.add(m[1]);
  Map<String,Object> critSchema=schema(map("source_id",string(48),"path",string(200),"source_tool",strEnum(24,Arrays.asList("png","wav","csvstructure","json")),"metric",strEnum(32,labels),"op",strEnum(2,Arrays.asList("=","<",">","<=",">=")),"values",map("type","array","items",map("type","integer","minimum",0L,"maximum",99999999L),"minItems",1L,"maxItems",2L)),Arrays.asList("source_id","path","source_tool","metric","op","values"));
  Runner070.Verify cv=(s,r,d)->same(criterion.run(s,d),r);
  reg.put("inspect_receipt",new Runner070.Tool(meta("inspect_receipt","Sprawdzenie jawnego kryterium na potwierdzonym odczycie, bez ponownego czytania.",critSchema,false,1,"typed_observation"),authority,criterion,cv,cv));
  Map<String,Object> plan=map("version",Runner070.VERSION,"contract",base,"depends",deps,"catalog_sha",digest(Runner070.catalog(reg)));plan.put("execution_sha",digest(plan));
  if(!Runner070.validPlan(plan,plan,reg))throw new IOException(HOLD);
  return new Prepared(plan,spec,reg,read,criteria,preview.toString(),fresh);
 }
 static Map<String,Object> view(Map<String,Object>row,boolean present)throws Exception{
  List<Object> verified=new ArrayList<>();int total=arr(row.get("steps")).size(),met=0,checks=0;
  for(Object x:arr(row.get("steps"))){Map<String,Object>s=obj(x);if("verified".equals(s.get("status"))){Map<String,Object>r=obj(s.get("result"));verified.add(r);Map<String,Object>e=obj(r.get("evidence"));if(e.containsKey("criterion_met")){checks++;if(Boolean.TRUE.equals(e.get("criterion_met")))met++;}}}
  boolean full="done".equals(row.get("phase"))&&verified.size()==total;
  String status=present?(full?"verified":"inconclusive"):"paused";StringBuilder text=new StringBuilder(full?"Wynik lokalnych pomiarów (stan z chwili odczytu). ":"Nie potwierdziłem wszystkich kroków. ");
  for(Object o:verified)text.append("\n").append(s(obj(o),"message"));
  if(full)text.append("\nWarunki: ").append(met).append(" spełnionych, ").append(checks-met).append(" niespełnionych.");
  String answer=present?text.toString():"Wstrzymano. Potwierdzone kroki: "+verified.size()+"/"+total+". Wznów jawnie, aby kontynuować.";
  if(answer.length()>7900)answer=answer.substring(0,7900);
  return map("status",status,"answer",answer,"receipt_sha",digest(row),"verified_count",(long)verified.size(),"criterion_met",present&&full&&checks>0?met==checks:null);
 }
}
