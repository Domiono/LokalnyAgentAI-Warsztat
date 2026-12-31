package pl.localagent.ai;
import android.content.SharedPreferences;
import org.json.*;
import java.util.*;
import java.util.function.*;
import java.io.*;
/** Optional host-authorized scope; no public operation is initiated by the model. */
final class PublicUiScope070 {
 static final String KEY="public_capture_scope070_HOLD",EVER="public070_ever";
 static final String HOLD="Nie potwierdziłem publicznego planu. Nie uruchamiam odczytu automatycznie.";
 final SharedPreferences p; final Portable070.Auth auth;
 PublicUiScope070(SharedPreferences p)throws Exception{this.p=p;auth=new Portable070.Auth(PublicPilotKeys070.open(false),"BobAI/public-ui-scope070/1\u0000");}
 static boolean retained(SharedPreferences p){return p.contains(KEY)||p.contains(NativePublicState070.CHECKPOINT);}
 static boolean revoke(SharedPreferences p){synchronized(p){return p.edit().remove(KEY).remove(NativePublicState070.CHECKPOINT).commit();}}
 static boolean revokeExact(SharedPreferences p,String scope,String checkpoint){synchronized(p){return Objects.equals(scope,p.getString(KEY,null))&&Objects.equals(checkpoint,p.getString(NativePublicState070.CHECKPOINT,null))&&revoke(p);}}
 static void enable(SharedPreferences p)throws Exception{synchronized(p){PublicPilotKeys070.open(!p.getBoolean(EVER,false)&&!retained(p));if(!p.edit().putBoolean(EVER,true).putBoolean(AndroidPublicState070.ENABLED,true).commit())throw new IOException(HOLD);}}
 static void require(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 static void safe(String s)throws Exception{require(s.length()<=300&&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s)&&!GoalPublicResearch068.VETO.matcher(ResearchPolicy.fold(s)).find());for(char c:s.toCharArray())require(c>=32);}
 static PublicCaptureBridge070.Goal goal(String scope,String a,String b,String topic,String literal,String before,String unit,String after)throws Exception{
  for(String s:Arrays.asList(a,b,topic,literal,before,unit,after))safe(s);
  require(!a.equals(b)&&!topic.isEmpty());
  ArrayList<PublicCaptureBridge070.Criterion> criteria=new ArrayList<>();
  if(!literal.isEmpty())criteria.add(new PublicCaptureBridge070.Criterion("fragment","literal",literal));
  if(!before.isEmpty()||!unit.isEmpty()||!after.isEmpty()){require(Arrays.asList("KiB","MiB","GiB","KB","MB","GB","TB","MHz","GHz","Hz","fps","FPS","ms","s","kg","km","zł","PLN","%").contains(unit)&&(!before.isEmpty()||!after.isEmpty()));criteria.add(new PublicCaptureBridge070.Criterion("wartosc","measure",before,unit,after));}
  PublicCaptureBridge070.Goal g=new PublicCaptureBridge070.Goal(scope,"Porównaj źródła "+a+" i "+b+" pod kątem "+topic,topic,criteria,Arrays.asList(a,b),true);
  PublicCaptureBridge070.goalRecord(g);require(PublicCaptureBridge070.existingRoute(g));return g;
 }
 static final class Bound {
  final String raw; final PublicCaptureBridge070.Goal goal; final NativePublicState070.Binding binding;
  Bound(String r,PublicCaptureBridge070.Goal g,NativePublicState070.Binding b){raw=r;goal=g;binding=b;}
 }
 private Bound parse(String raw,String project)throws Exception{
  Map<String,Object> x=auth.open(raw);require(Portable070.keys(x,"turn","scope","generation","question","topic","criteria","urls","goal_sha")&&project.equals(x.get("scope")));
  JSONArray urls=new JSONArray(Portable070.canonical(x.get("urls")));JSONArray cs=new JSONArray(Portable070.canonical(x.get("criteria")));
  ArrayList<PublicCaptureBridge070.Criterion> criteria=new ArrayList<>();
  for(int i=0;i<cs.length();i++){JSONObject c=cs.getJSONObject(i);JSONArray vals=c.getJSONArray("text");String[] t=new String[vals.length()];for(int j=0;j<t.length;j++){t[j]=vals.getString(j);safe(t[j]);}criteria.add(new PublicCaptureBridge070.Criterion(c.getString("id"),c.getString("kind"),t));}
  PublicCaptureBridge070.Goal g=new PublicCaptureBridge070.Goal(project,Portable070.s(x,"question"),Portable070.s(x,"topic"),criteria,Arrays.asList(urls.getString(0),urls.getString(1)),true);
  require(PublicCaptureBridge070.existingRoute(g)&&NativePublicState070.sha(PublicCaptureBridge070.goalRecord(g)).equals(x.get("goal_sha")));
  return new Bound(raw,g,new NativePublicState070.Binding(Portable070.s(x,"turn"),project,Portable070.n(x,"generation"),Portable070.s(x,"goal_sha")));
 }
 Bound load(String project)throws Exception{synchronized(p){require(AndroidPublicState070.enabled(p));String raw=p.getString(KEY,null);require(raw!=null);Bound x=parse(raw,project);require(current(x,project));return x;}}
 boolean current(Bound b,String project){synchronized(p){try{if(!AndroidPublicState070.enabled(p)||!b.binding.scope.equals(project)||!b.raw.equals(p.getString(KEY,null)))return false;JSONArray h=new JSONArray(p.getString("chat_history","[]"));JSONObject r=h.optJSONObject(h.length()-1);return r!=null&&"user".equals(r.optString("role"))&&b.binding.turn.equals(r.optString(AndroidPublicState070.TURN))&&b.goal.question.equals(r.optString("content"));}catch(Exception e){return false;}}}
 JSONArray begin(JSONArray history,PublicCaptureBridge070.Goal g)throws Exception{synchronized(p){
  require(AndroidPublicState070.enabled(p)&&!retained(p)&&history.toString().equals(new JSONArray(p.getString("chat_history","[]")).toString()));
  JSONObject rec=PublicCaptureBridge070.goalRecord(g);String marker=UUID.randomUUID().toString().replace("-","");
  String raw=auth.seal(Portable070.map("turn",marker,"scope",g.scope,"generation",Math.max(1,System.currentTimeMillis()),"question",g.question,"topic",g.topic,"criteria",Portable070.parse(rec.getJSONArray("criteria").toString()),"urls",new ArrayList<>(g.urls),"goal_sha",NativePublicState070.sha(rec)));
  JSONArray h=ChatProtocol.append(history,"user",g.question);h.getJSONObject(h.length()-1).put(AndroidPublicState070.TURN,marker);require(p.edit().putString("chat_history",h.toString()).putString(KEY,raw).commit());return h;
 }}
 AndroidPublicState070 open(Bound b,Supplier<String> project)throws Exception{return AndroidPublicState070.open(p,b.goal,b.binding,()->current(b,project.get()),System::currentTimeMillis);}
 JSONArray publish(Bound b,String project,JSONArray history,JSONObject viewed)throws Exception{synchronized(p){
  require(current(b,project)&&history.toString().equals(new JSONArray(p.getString("chat_history","[]")).toString()));
  JSONObject checked=open(b,()->project).recover(true);
  require(checked.getJSONObject("anchor").toString().equals(viewed.getJSONObject("anchor").toString())&&checked.getString("answer").equals(viewed.getString("answer")));
  JSONArray next=ChatProtocol.append(history,"assistant",checked.getString("answer"));next.getJSONObject(next.length()-1).put("anchor",checked.getJSONObject("anchor"));
  require(p.edit().putString("chat_history",next.toString()).remove(KEY).remove(NativePublicState070.CHECKPOINT).commit());return next;
 }}
}
