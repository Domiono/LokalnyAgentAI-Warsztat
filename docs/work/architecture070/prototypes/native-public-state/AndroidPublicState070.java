
package pl.localagent.ai;
import android.content.SharedPreferences;
import java.util.*;
import java.util.function.*;
import java.io.*;
import org.json.*;
/** Public-only wrapper; MainActivity/common host owns chat insertion, scope/generation and display. */
final class AndroidPublicState070 {
 static final String ENABLED="public_capture_state070_enabled",TURN="public070_turn";
 final SharedPreferences prefs;
 final PublicCaptureBridge070.Goal goal;
 final NativePublicState070.Binding binding;
 final NativePublicState070 pilot;
 final BooleanSupplier hostCurrent;
 private AndroidPublicState070(SharedPreferences p,PublicCaptureBridge070.Goal g,NativePublicState070.Binding b,BooleanSupplier hostCurrent,LongSupplier clock,Portable070.MacProvider key){
  prefs=p;goal=g;binding=b;this.hostCurrent=hostCurrent;
  NativePublicState070.Storage store=new NativePublicState070.Storage(){
   public String load(){synchronized(prefs){return prefs.getString(NativePublicState070.CHECKPOINT,null);}}
   public boolean cas(String old,String next)throws Exception{synchronized(prefs){
    if(!current(binding,goal.question)||!Objects.equals(old,load()))return false;
    if(!prefs.edit().putString(NativePublicState070.CHECKPOINT,next).commit())throw new IOException("Nie potwierdzono trwałego zapisu publicznego odczytu.");
    return true;
   }}
  };
  pilot=new NativePublicState070(true,store,key,this::current,url->{
    List<PublicCaptureBridge070.Observation> observed=new ArrayList<>(1);
    PublicWeb.Page page=PublicWeb.readPage(url,(actual,raw,type,parsed)->{
     PublicCaptureBridge070.require(url.equals(actual)&&url.equals(parsed.url)&&observed.isEmpty());
     observed.add(new PublicCaptureBridge070.Observation(actual,type,raw,parsed.documentRows));
    });
    PublicCaptureBridge070.require(url.equals(page.url)&&observed.size()==1);return observed.get(0);
  },clock);
 }
 static boolean enabled(SharedPreferences p){return p.getBoolean(ENABLED,false);}
 static void enable(SharedPreferences p,boolean explicitAccepted)throws Exception{synchronized(p){
  if(!explicitAccepted||p.contains(NativePublicState070.CHECKPOINT))throw new IOException("Explicit initial opt-in required");
  PublicPilotKeys070.open(true);
  if(!p.edit().putBoolean(ENABLED,true).commit())throw new IOException("Public capture opt-in not persisted");
 }}
 static boolean revoke(SharedPreferences p){synchronized(p){return p.edit().remove(NativePublicState070.CHECKPOINT).commit();}}
 static boolean disable(SharedPreferences p){synchronized(p){return p.edit().remove(ENABLED).remove(NativePublicState070.CHECKPOINT).commit();}}
 static AndroidPublicState070 open(SharedPreferences p,PublicCaptureBridge070.Goal g,NativePublicState070.Binding b,BooleanSupplier hostCurrent,LongSupplier clock)throws Exception{
  if(!enabled(p))return null;
  AndroidPublicState070 x=new AndroidPublicState070(p,g,b,hostCurrent,clock,PublicPilotKeys070.open(false));
  if(!x.current(b,g.question))throw new IOException("Current public goal required");
  return x;
 }
 boolean current(NativePublicState070.Binding b,String question)throws Exception{synchronized(prefs){
  if(!enabled(prefs)||b==null||!binding.same(b)||hostCurrent==null||!hostCurrent.getAsBoolean()||!goal.question.equals(question))return false;
  JSONArray history=new JSONArray(prefs.getString("chat_history","[]"));JSONObject latest=history.optJSONObject(history.length()-1);
  return latest!=null&&"user".equals(latest.optString("role"))&&b.turn.equals(latest.optString(TURN))&&question.equals(latest.optString("content"));
 }}
 JSONObject prepare(boolean explicitEvent,boolean retry)throws Exception{return pilot.prepare(goal,binding,explicitEvent,retry);}
 JSONObject select(String token,boolean explicitNetwork,NativePublicState070.Progress progress)throws Exception{return pilot.select(goal,binding,token,explicitNetwork,progress);}
 JSONObject recover(boolean explicitEvent)throws Exception{return pilot.recover(goal,binding,explicitEvent);}
 void cancel(){pilot.cancel();}
 // UI host must recheck current() before any visible final publication and
 // mask the public_capture070_HOLD anchor in ordinary model history.
}
