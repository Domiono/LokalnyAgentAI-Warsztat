package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.function.*;import java.security.*;
import javax.crypto.Mac;import javax.crypto.spec.SecretKeySpec;
import static pl.localagent.ai.Portable070.*;
/** Portable path-free experience schema and advisory-only host adapter. Research HOLD. */
final class ExperienceBank070{
 static final String DOMAIN="BobAI/experience-bank070/2\u0000";
 static final int MAX_ROWS=16;static final long MAX_AGE=30L*24*60*60;
 interface AtomicText{String load()throws Exception;boolean cas(String old,String next)throws Exception;}
 interface Fresh{boolean verify(Bound b,Map<String,Object> row)throws Exception;}
 interface CurrentProject{String project()throws Exception;}
 static final class Bound{
  final Map<String,Object> plan,expected;final Map<String,Runner070.Tool> registry;final CurrentProject scope;final AtomicText checkpoint;
  private Bound(Map<String,Object> p,Map<String,Object> e,Map<String,Runner070.Tool> r,CurrentProject s,AtomicText cp)throws Exception{plan=copy(p);expected=copy(e);registry=Collections.unmodifiableMap(new HashMap<>(r));scope=s;checkpoint=cp;}
  static Bound host(Map<String,Object> supplied,Map<String,Object> expected,Map<String,Runner070.Tool> r,CurrentProject scope,AtomicText cp,boolean readAuthorized){
   try{if(!readAuthorized||!Runner070.validPlan(supplied,expected,r)||!scope.project().equals(obj(supplied.get("contract")).get("project")))return null;
    return new Bound(supplied,expected,r,scope,cp);
   }catch(Exception e){return null;}
  }
  String project()throws Exception{return s(obj(plan.get("contract")),"project");}
  String execution()throws Exception{return s(plan,"execution_sha");}
 }
 static String role(Bound b)throws Exception{
  if(b==null||!b.project().equals(b.scope.project())||!Runner070.validPlan(b.plan,b.expected,b.registry))throw new IOException("current scope");
  List<Object> steps=Runner070.steps(b.plan),roles=new ArrayList<>();Map<String,Integer> ids=new HashMap<>();
  for(int i=0;i<steps.size();i++)ids.put(s(obj(steps.get(i)),"id"),i);
  for(Object x:steps){Map<String,Object> step=obj(x),a=obj(step.get("args"));String tool=s(step,"tool");List<Object> deps=new ArrayList<>();
   for(Object id:Runner070.dep(b.plan,step))deps.add(ids.get(id));
   Map<String,Object> r=map("tool",tool,"depends",deps);
   if(tool.equals("inspect_receipt")){r.put("source_tool",a.get("source_tool"));r.put("metric",a.get("metric"));r.put("op",a.get("op"));r.put("values",a.get("values"));r.put("source",ids.get(a.get("source_id")));}
   else if(one(tool,"png","wav","csvstructure")){if(!Objects.equals(a.get("requested"),a.get("path")))throw new IOException("exact filename");r.put("expected",a.getOrDefault("expected",""));}
   else throw new IOException("unsupported");
   roles.add(r);
  }return digest(map("controller_version",b.plan.get("version"),"catalog_sha",b.plan.get("catalog_sha"),"roles",roles));
 }
 static String rawSha(String raw)throws Exception{return digestBytes(utf8(raw));}
 static final class TeachApproval{
  final String project,execution,checkpoint;
  TeachApproval(String p,String e,String c){project=p;execution=e;checkpoint=c;}
 }
 static final class Preview{
  final String project,execution,receipt,bankSha;Preview(String p,String e,String r,String h){project=p;execution=e;receipt=r;bankSha=h;}
  boolean samePreview(Preview other){return other!=null&&Objects.equals(project,other.project)&&Objects.equals(execution,other.execution)&&Objects.equals(receipt,other.receipt)&&Objects.equals(bankSha,other.bankSha);}
 }
 static final class SelectApproval{final String receipt,project,execution;SelectApproval(String r,String p,String e){receipt=r;project=p;execution=e;}}
 // Separate host-only raw test key. Native Android Keystore/Windows DPAPI handles
 // are not implemented here; this interface is not a provider-facing API.
 static final class BankAuth{
  final MacProvider provider;
  BankAuth(MacProvider provider){if(provider==null)throw new IllegalArgumentException("host key");this.provider=provider;}
  byte[] tag(Map<String,Object> m)throws Exception{byte[] out=provider.sign(utf8(DOMAIN+canonical(m)));if(out==null||out.length!=32)throw new IOException("HMAC unavailable");return out;}
  String seal(Map<String,Object> row)throws Exception{Map<String,Object> e=map("format",FORMAT,"payload",row);e.put("mac",hex(tag(e)));return canonical(e);}
  Map<String,Object> open(String raw)throws Exception{Map<String,Object> e=obj(parse(raw));if(!keys(e,"format","payload","mac")||!FORMAT.equals(e.get("format")))throw new IOException("envelope");Map<String,Object> p=obj(e.get("payload"));if(!MessageDigest.isEqual(unhex(s(e,"mac")),tag(map("format",FORMAT,"payload",p))))throw new IOException("MAC");return p;}
 }
 final AtomicText db;final Auth checkpointAuth;final BankAuth auth;final LongSupplier clock;final Fresh fresh;final CurrentProject scope;final String keyset;
 ExperienceBank070(AtomicText db,Auth checkpointAuth,byte[] bankKey,LongSupplier clock,Fresh fresh,CurrentProject scope)throws Exception{
  this(db,checkpointAuth,rawProvider(bankKey),clock,fresh,scope);
 }
 private static MacProvider rawProvider(byte[] key)throws Exception{
  if(key==null||key.length!=32)throw new IOException("key");
  SecretKeySpec secret=new SecretKeySpec(key,"HmacSHA256");return data->{Mac mac=Mac.getInstance("HmacSHA256");mac.init(secret);return mac.doFinal(data);};
 }
 // Native host supplies independent nonexportable MAC handle. Challenge on the
 // same domain-free random bytes detects accidental identical host key handles.
 ExperienceBank070(AtomicText db,Auth checkpointAuth,MacProvider bankKey,LongSupplier clock,Fresh fresh,CurrentProject scope)throws Exception{
  if(checkpointAuth==null||bankKey==null)throw new IOException("key");
  byte[] challenge=new byte[32];new SecureRandom().nextBytes(challenge);
  byte[] a=checkpointAuth.provider.sign(challenge),b=bankKey.sign(challenge);
  if(a==null||b==null||a.length!=32||b.length!=32||MessageDigest.isEqual(a,b))throw new IOException("separate keys");
  Arrays.fill(challenge,(byte)0);Arrays.fill(a,(byte)0);Arrays.fill(b,(byte)0);
  this.db=db;this.checkpointAuth=checkpointAuth;this.auth=new BankAuth(bankKey);this.clock=clock;this.fresh=fresh;this.scope=scope;
  keyset=hex(auth.tag(map("keyset_binding",hex(checkpointAuth.tag(map("purpose","experience-bank070-keyset/2"))))));
 }
 static Map<String,Object> identity(Map<String,Object> r){return map("project",r.get("project"),"shape",r.get("shape"),"checkpoint_sha",r.get("checkpoint_sha"),"created",r.get("created"),"expires",r.get("expires"));}
 Map<String,Object> load(String raw,boolean empty)throws Exception{
  if(raw==null){if(!empty)throw new IOException("bank missing");return map("version",2,"keyset",keyset,"rows",new ArrayList<>());}
  Map<String,Object> m=auth.open(raw);if(!keys(m,"version","keyset","rows")||n(m,"version")!=2||!keyset.equals(m.get("keyset")))throw new IOException("scope");
  List<Object> rows=arr(m.get("rows"));if(rows.size()>MAX_ROWS)throw new IOException("cap");Set<String> seen=new HashSet<>();
  for(Object x:rows){Map<String,Object> r=obj(x);
   if(!keys(r,"id","project","shape","checkpoint_sha","created","expires","revoked")||!sha(r.get("id"))||!sha(r.get("project"))||!sha(r.get("shape"))||!sha(r.get("checkpoint_sha"))||n(r,"expires")!=Math.addExact(n(r,"created"),MAX_AGE)||!(r.get("revoked") instanceof Boolean)||!seen.add(s(r,"id"))||!s(r,"id").equals(digest(identity(r))))throw new IOException("row");
  }return m;
 }
 boolean bound(Bound b)throws Exception{return b!=null&&b.project().equals(scope.project())&&b.project().equals(b.scope.project())&&Runner070.validPlan(b.plan,b.expected,b.registry);}
 String teach(Bound b,String checkpointRaw,TeachApproval approval){
  try{if(!bound(b)||approval==null||!b.project().equals(approval.project)||!b.execution().equals(approval.execution)||!rawSha(checkpointRaw).equals(approval.checkpoint))return null;
   String shape=role(b),project=b.project(),previous=db.load();Map<String,Object> bank=load(previous,true);
   Map<String,Object> row=Runner070.read(checkpointRaw,b.plan,b.registry,checkpointAuth);
   if(!"done".equals(row.get("phase")))return null;for(Object x:arr(row.get("steps")))if(!"verified".equals(obj(x).get("status")))return null;
   if(!Objects.equals(b.checkpoint.load(),checkpointRaw)||!fresh.verify(b,row)||!Objects.equals(b.checkpoint.load(),checkpointRaw)||!bound(b)||!role(b).equals(shape))return null;
   long now=clock.getAsLong();Map<String,Object> rec=map("project",project,"shape",shape,"checkpoint_sha",rawSha(checkpointRaw),"created",now,"expires",Math.addExact(now,MAX_AGE));
   rec.put("id",digest(rec));rec.put("revoked",false);List<Object> rows=arr(bank.get("rows"));
   List<Object> same=new ArrayList<>();
   for(Object x:rows){Map<String,Object> r=obj(x);if(project.equals(r.get("project"))&&shape.equals(r.get("shape"))){
    if(Boolean.TRUE.equals(r.get("revoked"))||n(r,"created")>now||rawSha(checkpointRaw).equals(r.get("checkpoint_sha")))return null;
    same.add(x);
   }}
   rows.removeAll(same);if(rows.size()>=MAX_ROWS)return null;
   for(Object x:rows)if(rec.get("id").equals(obj(x).get("id")))return null;
   rows.add(rec);return db.cas(previous,auth.seal(bank))?s(rec,"id"):null;
  }catch(Exception e){return null;}
 }
 Preview preview(Bound b){
  try{if(!bound(b))return null;String shape=role(b),project=b.project(),raw=db.load();long now=clock.getAsLong();
   List<Map<String,Object>> hits=new ArrayList<>();for(Object x:arr(load(raw,false).get("rows"))){Map<String,Object> r=obj(x);if(project.equals(r.get("project"))&&shape.equals(r.get("shape"))){
    if(Boolean.TRUE.equals(r.get("revoked"))||n(r,"created")>now)return null;
    if(now<n(r,"expires"))hits.add(r);
   }}
   if(hits.size()!=1)return null;return new Preview(project,b.execution(),s(hits.get(0),"id"),rawSha(raw));
  }catch(Exception e){return null;}
 }
 boolean confirm(Bound b,Preview p,SelectApproval a){return p!=null&&a!=null&&p.receipt.equals(a.receipt)&&p.project.equals(a.project)&&p.execution.equals(a.execution)&&p.samePreview(preview(b));}
 boolean revoke(String id,boolean hostClear){
  try{if(!hostClear)return false;String raw=db.load();Map<String,Object> bank=load(raw,false);List<Map<String,Object>> hits=new ArrayList<>();
   for(Object x:arr(bank.get("rows"))){Map<String,Object> r=obj(x);if(id.equals(r.get("id"))&&scope.project().equals(r.get("project"))&&Boolean.FALSE.equals(r.get("revoked")))hits.add(r);}
   if(hits.size()!=1)return false;hits.get(0).put("revoked",true);return db.cas(raw,auth.seal(bank));
  }catch(Exception e){return false;}
 }
 // User-visible management view: no old result, criteria values or filenames.
 List<Map<String,Object>> listCurrent(){
  try{List<Map<String,Object>> out=new ArrayList<>();String project=scope.project();long now=clock.getAsLong();
   for(Object x:arr(load(db.load(),true).get("rows"))){Map<String,Object> r=obj(x);if(project.equals(r.get("project")))out.add(map("id",r.get("id"),"created",r.get("created"),"expires",r.get("expires"),"revoked",r.get("revoked"),"active",Boolean.FALSE.equals(r.get("revoked"))&&n(r,"created")<=now&&now<n(r,"expires")));}
   return Collections.unmodifiableList(out);
  }catch(Exception e){return null;} // Unauthenticated storage is not "empty".
 }
}
