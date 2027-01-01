package pl.bob.supervisorprobe;
import android.app.Instrumentation;
import android.app.Activity;
import android.content.*;
import android.os.*;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicReference;
import java.io.File;
import org.json.*;
public final class ProbeTest extends Instrumentation {
 WorkContext w;
 static final class WorkContext {
  final Context c;final java.util.ArrayList<Owned> all=new java.util.ArrayList<>();final JSONArray events=new JSONArray();
  WorkContext(Context ctx){c=ctx;}
  Owned start(String mode)throws Exception{Owned x=new Owned(c,mode);all.add(x);return x;}
  void event(String name,Owned x,String log)throws Exception{events.put(new JSONObject().put("case",name).put("ownership",x.proof()).put("receipt",log));}
  void cleanup(){for(Owned a:all)a.cleanup();}
 }
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 static String transact(IBinder b,int code)throws Exception{
  Parcel d=Parcel.obtain(),r=Parcel.obtain();try{d.writeInterfaceToken(OwnerService.DESCRIPTOR);Owned.need(b.transact(code,d,r,0),"binder transaction failed");r.readException();return r.readString();}finally{d.recycle();r.recycle();}
 }
 void parentDeath(WorkContext w)throws Exception{
  AtomicReference<IBinder> binder=new AtomicReference<>();CountDownLatch connected=new CountDownLatch(1),dead=new CountDownLatch(1);
  ServiceConnection sc=new ServiceConnection(){
   @Override public void onServiceConnected(ComponentName name,IBinder service){binder.set(service);connected.countDown();}
   @Override public void onServiceDisconnected(ComponentName name){}
  };
  boolean bound=w.c.bindService(new Intent(w.c,OwnerService.class),sc,Context.BIND_AUTO_CREATE);
  Owned.need(bound,"bind private owner service");
  try{
   Owned.need(connected.await(8,TimeUnit.SECONDS),"owner bind timeout");IBinder b=binder.get();Owned.need(b!=null,"owner binder missing");b.linkToDeath(()->dead.countDown(),0);
   JSONObject r=new JSONObject(transact(b,OwnerService.START));
   Owned.Id parent=Owned.Id.json(r.getJSONArray("self")),sup=Owned.Id.json(r.getJSONArray("supervisor")),child=Owned.Id.json(r.getJSONArray("child"));
   Owned.need(parent.pid!=android.os.Process.myPid()&&parent.uid==android.os.Process.myUid()&&Owned.live(parent)&&Owned.live(sup)&&Owned.live(child)&&sup.ppid==parent.pid&&child.ppid==sup.pid,"private owner ancestry");
   Owned.memory(w.c,parent,sup,child);
   String name=r.getString("log");Owned.need(name.matches("supervisor-071-[0-9]+\\.txt"),"fixed receipt basename");
   File f=new File(w.c.getCacheDir(),name);Owned.need(f.getCanonicalFile().getParentFile().equals(w.c.getCacheDir().getCanonicalFile()),"receipt outside private cache");
   Owned.need("self-death armed".equals(transact(b,OwnerService.DIE)),"owner self-death not armed");
   Owned.need(dead.await(8,TimeUnit.SECONDS),"missing actual binder death");
   w.c.unbindService(sc);bound=false; // prevent automatic rebind of explicitly dead owner
   Owned.gone(parent,4000);Owned.gone(child,5000);Owned.gone(sup,5000);
   String log=Owned.checkReaped(f,child,true);
   w.events.put(new JSONObject().put("case","parent_death").put("ownership",r).put("binder_death",true).put("receipt",log));
  }finally{if(bound)w.c.unbindService(sc);}
 }
 @Override public void onStart(){
  Bundle status=new Bundle();w=new WorkContext(getTargetContext());int result=Activity.RESULT_CANCELED;
  try{
   Owned.need("pl.bob.supervisorprobe".equals(w.c.getPackageName()),"wrong synthetic package");
   long initial=Owned.available(w.c);Owned.need(initial>=Owned.INITIAL_KB,"initial memory gate");
   Owned a=w.start("stubborn"),peer=w.start("normal");
   Owned.memory(w.c,a.supervisor,a.child,peer.supervisor,peer.child);
   long t=SystemClock.elapsedRealtime();String first=a.stop(false,true);long forceMs=SystemClock.elapsedRealtime()-t;
   Owned.need(Owned.live(peer.child)&&Owned.live(peer.supervisor)&&peer.owner.isAlive(),"unrelated live peer lost");
   a.owner.destroy(); // stale Java handle after verified reap must not hit peer
   Owned.need(Owned.live(peer.child)&&peer.owner.isAlive(),"stale cleanup touched peer");
   w.event("java_term_stubborn",a,first);
   t=SystemClock.elapsedRealtime();String normal=peer.stop(true,false);long normalMs=SystemClock.elapsedRealtime()-t;
   w.event("eof_normal",peer,normal);
   Owned eof=w.start("stubborn");w.event("eof_stubborn",eof,eof.stop(true,true));
   parentDeath(w);
   Owned crash=w.start("qa-self-crash");
   Owned.need(crash.owner.waitFor(6,TimeUnit.SECONDS)&&crash.owner.exitValue()!=0,"expected synthetic supervisor self-death");
   Owned.gone(crash.child,5000);Owned.gone(crash.supervisor,5000);
   String log=Owned.read(crash.log,16384);
   Owned.need(log.contains("QA_SELF_CRASH self="+crash.supervisor.pid+"\n")&&!log.contains("REAPED child="),"hard-death proof must not claim waitpid");
   w.event("supervisor_hard_death",crash,log);
   Owned.memory(w.c);
   status.putString("result","SUPERVISOR071_NATIVE_PASS");
   status.putString("proof",new JSONObject().put("initial_available_kb",initial).put("sampled_peak_aggregate_vmhwm_kb",Owned.peak).put("minimum_sampled_available_kb",Owned.minFree).put("force_elapsed_ms",forceMs).put("normal_elapsed_ms",normalMs).put("events",w.events).toString());
   result=Activity.RESULT_OK;
  }catch(Exception|AssertionError e){
   status.putString("result","HOLD");status.putString("error",e.toString());status.putString("partial",w.events.toString());

  }finally{w.cleanup();}
  finish(result,status);
 }
}
