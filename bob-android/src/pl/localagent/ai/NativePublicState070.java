
package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.LongSupplier;
import java.security.*;
import org.json.*;
/** Native host-only persisted public capture, OFF by default. Never a runner/model tool. */
final class NativePublicState070 {
 static final String CHECKPOINT="public_capture_state070_HOLD",DOMAIN="BobAI/public-capture-state070/1\u0000",RECEIPT_DOMAIN="BobAI/public-evidence070/recovery1\u0000";
 static final long TTL=600000L;
 static final class Binding {
  final String turn,scope,goalSha;final long generation;
  Binding(String turn,String scope,long generation,String goalSha){this.turn=turn;this.scope=scope;this.generation=generation;this.goalSha=goalSha;}
  boolean same(Binding b){return b!=null&&turn.equals(b.turn)&&scope.equals(b.scope)&&generation==b.generation&&goalSha.equals(b.goalSha);}
 }
 interface Current{boolean ok(Binding binding,String question)throws Exception;}
 interface Storage{String load()throws Exception;boolean cas(String old,String next)throws Exception;}
 interface Progress{void report(String url,String state,int attempt)throws Exception;}
 static final class Pending {
  final String token,raw;final Binding binding;final List<String> urls;final long expires;
  Pending(String t,Binding b,String r,List<String> u,long until){token=t;binding=b;raw=r;urls=Collections.unmodifiableList(new ArrayList<>(u));expires=until;}
 }
 private final boolean enabled;
 private final Storage store;
 private final Portable070.MacProvider provider;
 private final Portable070.Auth auth;
 private final Current active;
 private final PublicCaptureBridge070.Reader reader;
 private final LongSupplier now;
 private final AtomicBoolean stopped=new AtomicBoolean();
 private Pending pending;
 private boolean busy;
 NativePublicState070(boolean enabled,Storage store,Portable070.MacProvider key,Current active,PublicCaptureBridge070.Reader reader,LongSupplier now){
  this.enabled=enabled;this.store=store;provider=key;this.active=active;this.reader=reader;this.now=now;
  req(!enabled||(store!=null&&key!=null&&active!=null&&reader!=null&&now!=null));
  auth=enabled?new Portable070.Auth(key,DOMAIN):null;
 }
 static void req(boolean v){if(!v)throw new IllegalArgumentException("Unverified public state");}
 static String sha(JSONObject row)throws Exception{return GoalContract068.digest(row);}
 static String random(){return UUID.randomUUID().toString().replace("-","")+UUID.randomUUID().toString().replace("-","");}
 static boolean keys(JSONObject x,String... names){return GoalContract068.keys(x,names);}
 private JSONObject current(PublicCaptureBridge070.Goal goal,Binding binding)throws Exception{
  req(enabled&&binding!=null&&binding.turn!=null&&binding.turn.matches("[a-f0-9]{32,64}")&&binding.scope!=null&&binding.generation>=0&&binding.scope.equals(goal.scope)&&active.ok(binding,goal.question));
  JSONObject record=PublicCaptureBridge070.goalRecord(goal);req(sha(record).equals(binding.goalSha)&&PublicCaptureBridge070.existingRoute(goal));return record;
 }
 private String sign(JSONObject b)throws Exception{
  byte[] tag=provider.sign(Portable070.utf8(RECEIPT_DOMAIN+GoalContract068.canonical(b)));req(tag!=null&&tag.length==32);return Portable070.hex(tag);
 }
 private JSONObject capture(PublicCaptureBridge070.Goal g,String url,PublicCaptureBridge070.Observation o,long at)throws Exception{
  req(o!=null&&url.equals(o.url)&&o.type!=null&&o.type.split(";",2)[0].trim().equalsIgnoreCase("text/html")&&at>=0&&at<=Long.MAX_VALUE-TTL);
  String base=PageCharset059.decode(o.raw,"text/html");req(base.equals(PageCharset059.decode(o.raw,o.type)));
  List<String> strict=PublicCaptureBridge070.rows(base);strict.retainAll(o.documentRows.subList(0,Math.min(128,o.documentRows.size())));strict=new ArrayList<>(strict.subList(0,Math.min(24,strict.size())));req(!strict.isEmpty());
  JSONObject origin=new JSONObject().put("url",url).put("raw_sha",ArtifactPhoto.sha(o.raw));JSONObject source=new JSONObject(origin.toString()).put("rows",new JSONArray(strict)).put("origin_sha",sha(origin));
  JSONObject b=new JSONObject().put("version",1).put("scope",g.scope).put("topic_sha",GoalContract068.digest(g.topic)).put("capture_question_sha",GoalContract068.digest(g.question)).put("captured_ms",at).put("expires_ms",at+TTL).put("sources",new JSONArray().put(source));
  req(GoalContract068.bounded(b,60000));return new JSONObject().put("body",b).put("mac",sign(b));
 }
 private JSONObject checked(PublicCaptureBridge070.Goal g,String url,JSONObject r,long when)throws Exception{
  req(keys(r,"body","mac"));JSONObject b=r.getJSONObject("body");req(keys(b,"version","scope","topic_sha","capture_question_sha","captured_ms","expires_ms","sources"));
  req(MessageDigest.isEqual(Portable070.unhex(r.getString("mac")),Portable070.unhex(sign(b)))&&b.getInt("version")==1&&b.getString("scope").equals(g.scope)&&b.getString("topic_sha").equals(GoalContract068.digest(g.topic))&&b.getString("capture_question_sha").equals(GoalContract068.digest(g.question)));
  long at=b.getLong("captured_ms");req(at>=0&&at<=Long.MAX_VALUE-TTL&&at<=when&&when<b.getLong("expires_ms")&&b.getLong("expires_ms")==at+TTL);
  JSONArray sources=b.getJSONArray("sources");req(sources.length()==1);JSONObject s=sources.getJSONObject(0);req(keys(s,"url","raw_sha","rows","origin_sha")&&url.equals(s.getString("url"))&&Portable070.sha(s.getString("raw_sha"))&&s.getString("origin_sha").equals(sha(new JSONObject().put("url",url).put("raw_sha",s.getString("raw_sha")))));
  JSONArray rows=s.getJSONArray("rows");req(rows.length()>=1&&rows.length()<=24);for(int i=0;i<rows.length();i++){String v=rows.getString(i);int l=v.codePointCount(0,v.length());req(l>=3&&l<=340);}
  return r;
 }
 static final class Loaded{final String raw;final JSONObject row;Loaded(String s,JSONObject r){raw=s;row=r;}}
 private Loaded load(PublicCaptureBridge070.Goal g,Binding b)throws Exception{
  current(g,b);String raw=store.load();if(raw==null)return new Loaded(null,null);
  JSONObject r=new JSONObject(Portable070.canonical(auth.open(raw)));
  req(keys(r,"session","turn","generation","scope","goal_sha","created_ms","phase","slots")&&r.getString("session").matches("[a-f0-9]{64}")&&r.getString("turn").equals(b.turn)&&r.getLong("generation")==b.generation&&r.getString("scope").equals(b.scope)&&r.getString("goal_sha").equals(b.goalSha)&&Arrays.asList("running","paused","done").contains(r.getString("phase")));
  long at=r.getLong("created_ms"),when=now.getAsLong();req(at>=0&&at<=when&&when-at<TTL);JSONArray slots=r.getJSONArray("slots");req(slots.length()==2);
  for(int i=0;i<2;i++){JSONObject s=slots.getJSONObject(i);String state=s.getString("state");int attempts=s.getInt("attempts");
   req(keys(s,"url","state","attempts","receipt")&&g.urls.get(i).equals(s.getString("url"))&&Arrays.asList("ready","reading","captured","unavailable","interrupted").contains(state)&&attempts>=0&&attempts<=2);
   if(state.equals("captured")){req(attempts>=1);checked(g,s.getString("url"),s.getJSONObject("receipt"),when);}else req(s.isNull("receipt")&&(state.equals("ready")?attempts==0:attempts>=1));
  }return new Loaded(raw,r);
 }
 private String save(String old,JSONObject row)throws Exception{
  String sealed=auth.seal(Portable070.obj(Portable070.parse(GoalContract068.canonical(row))));req(store.cas(old,sealed));return sealed;
 }
 static List<String> missing(JSONObject row)throws Exception{List<String> r=new ArrayList<>();JSONArray a=row.getJSONArray("slots");for(int i=0;i<a.length();i++){JSONObject s=a.getJSONObject(i);if(!s.getString("state").equals("captured")&&s.getInt("attempts")<2)r.add(s.getString("url"));}return r;}
 void cancel(){stopped.set(true);}
 void revokePending(){cancel();pending=null;}
 JSONObject prepare(PublicCaptureBridge070.Goal goal,Binding binding,boolean event,boolean retry)throws Exception{
  if(!enabled)return null;req(event&&!busy);Loaded l=load(goal,binding);
  List<String> urls;if(retry){req(l.row!=null);urls=missing(l.row);}else{req(l.row==null);urls=goal.urls;}req(!urls.isEmpty());
  long at=now.getAsLong();req(at>=0&&at<=Long.MAX_VALUE-120000);
  pending=new Pending(random(),binding,l.raw,urls,at+120000);return new JSONObject().put("status","awaiting_approval").put("token",pending.token).put("goal_sha",binding.goalSha).put("urls",new JSONArray(urls)).put("network_started",false);
 }
 JSONObject select(PublicCaptureBridge070.Goal goal,Binding binding,String token,boolean explicitNetwork,Progress progress)throws Exception{
  req(enabled&&explicitNetwork&&!busy&&pending!=null&&token!=null);Pending p=pending;
  req(MessageDigest.isEqual(Portable070.utf8(token),Portable070.utf8(p.token))&&p.binding.same(binding)&&now.getAsLong()<=p.expires);
  pending=null;Loaded l=load(goal,binding);String raw=l.raw;JSONObject row=l.row;req(Objects.equals(raw,p.raw));
  if(row==null){JSONArray slots=new JSONArray();for(String url:goal.urls)slots.put(new JSONObject().put("url",url).put("state","ready").put("attempts",0).put("receipt",JSONObject.NULL));row=new JSONObject().put("session",random()).put("turn",binding.turn).put("generation",binding.generation).put("scope",binding.scope).put("goal_sha",binding.goalSha).put("created_ms",now.getAsLong()).put("phase","paused").put("slots",slots);raw=save(raw,row);}else req(p.urls.equals(missing(row)));
  stopped.set(false);busy=true;boolean attempted=false;JSONArray slots=row.getJSONArray("slots");
  try{
   for(int i=0;i<slots.length();i++){JSONObject s=slots.getJSONObject(i);String url=s.getString("url");if(!p.urls.contains(url))continue;if(stopped.get())break;
    current(goal,binding);ResearchStop059.check();req(!s.getString("state").equals("captured")&&s.getInt("attempts")<2);s.put("state","reading").put("attempts",s.getInt("attempts")+1);row.put("phase","running");raw=save(raw,row);
    if(progress!=null)progress.report(url,"reading",s.getInt("attempts"));
    if(stopped.get()){s.put("state","interrupted");row.put("phase","paused");raw=save(raw,row);break;}
    current(goal,binding);
    try{attempted=true;PublicCaptureBridge070.Observation o=reader.read(url);current(goal,binding);ResearchStop059.check();if(stopped.get())s.put("state","interrupted");else s.put("receipt",checked(goal,url,capture(goal,url,o,now.getAsLong()),now.getAsLong())).put("state","captured");}
    catch(ResearchStop059.Cancelled e){current(goal,binding);s.put("state","interrupted");row.put("phase","paused");raw=save(raw,row);break;}
    catch(Exception e){current(goal,binding);s.put("state","unavailable");}
    row.put("phase","paused");raw=save(raw,row);if(progress!=null)progress.report(url,s.getString("state"),s.getInt("attempts"));
   }
   current(goal,binding);boolean done=true;for(int i=0;i<slots.length();i++){JSONObject s=slots.getJSONObject(i);if(!s.getString("state").equals("captured")&&(s.getInt("attempts")<2||s.getString("state").equals("reading")))done=false;}
   row.put("phase",done?"done":"paused");raw=save(raw,row);return view(goal,binding,row,attempted);
  }catch(ResearchStop059.Cancelled e){current(goal,binding);for(int i=0;i<slots.length();i++){JSONObject s=slots.getJSONObject(i);if(s.getString("state").equals("reading"))s.put("state","interrupted");}row.put("phase","paused");save(raw,row);return view(goal,binding,row,attempted);}
  finally{busy=false;}
 }
 JSONObject recover(PublicCaptureBridge070.Goal goal,Binding binding,boolean explicitEvent)throws Exception{req(enabled&&explicitEvent&&!busy);Loaded l=load(goal,binding);req(l.row!=null);return view(goal,binding,l.row,false);}
 JSONObject view(PublicCaptureBridge070.Goal g,Binding binding,JSONObject r,boolean attempted)throws Exception{
  current(g,binding);JSONArray receipts=new JSONArray(),slots=new JSONArray(),a=r.getJSONArray("slots");for(int i=0;i<a.length();i++){JSONObject s=a.getJSONObject(i);String state=s.getString("state"),url=s.getString("url");if(state.equals("captured"))receipts.put(checked(g,url,s.getJSONObject("receipt"),now.getAsLong()));slots.put(new JSONObject().put("url",url).put("state",state.equals("reading")?"interrupted":state).put("attempts",s.getInt("attempts")));}
  JSONArray cs=PublicCaptureBridge070.evaluate(g,receipts),links=new JSONArray(),cards=new JSONArray();StringBuilder text=new StringBuilder("Zachowane odczyty: deklaracje źródeł, nie potwierdzone fakty.");boolean limited=false;
  for(int i=0;i<cs.length();i++){JSONObject c=cs.getJSONObject(i);String state=c.getString("state");text.append("\n").append(c.getString("id")).append(": ").append(state.equals("unknown")?"brak odczytanego dowodu":state.equals("unknown_limited")?"za wiele kontekstów do pewnego porównania":state.equals("conflicting_declarations")?"sprzeczne deklaracje":"odczytany kontekst");JSONArray ev=c.getJSONArray("evidence");
   for(int j=0;j<ev.length();j++){JSONObject e=ev.getJSONObject(j);String line="\n„"+e.getString("context")+"” — "+e.getString("url");if(text.length()+line.length()>7400){limited=true;continue;}text.append(line);cards.put(new JSONObject().put("url",e.getString("url")).put("context",e.getString("context")).put("criterion",c.getString("id")));links.put(new JSONObject().put("criterion",c.getString("id")).put("url",e.getString("url")).put("ref",e.getJSONObject("ref")).put("receipt_id",e.getString("receipt_id")));}
  }if(limited)text.append("\nNie wszystkie zachowane cytaty mieszczą się w podglądzie; nie traktuj go jako pełnego rozstrzygnięcia.");
  JSONObject anchor=new JSONObject().put("kind","public_capture070_HOLD").put("status","inconclusive").put("truth_verified",false).put("goal_sha",binding.goalSha).put("session",r.getString("session")).put("receipt_id",sha(r)).put("source_refs",links);
  return new JSONObject().put("status",r.getString("phase").equals("done")?"inconclusive":"paused").put("truth_verified",false).put("network_attempted",attempted).put("answer",text.toString()).put("session",r.getString("session")).put("slots",slots).put("retry_urls",new JSONArray(missing(r))).put("source_cards",cards).put("anchor",anchor);
 }
}
