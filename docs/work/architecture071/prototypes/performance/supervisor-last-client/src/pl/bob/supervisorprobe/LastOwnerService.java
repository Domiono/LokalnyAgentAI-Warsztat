package pl.bob.supervisorprobe;
import android.app.Service;import android.content.Intent;import android.os.*;import java.io.File;
import java.util.concurrent.*;import org.json.*;
/** Private started owner; all process creation/reaping on one surviving worker. */
public final class LastOwnerService extends Service {
 static final String DESCRIPTOR="pl.bob.supervisorprobe.lastowner071";static final int START=IBinder.FIRST_CALL_TRANSACTION;
 private final Object lock=new Object();private final ScheduledExecutorService lane=Executors.newSingleThreadScheduledExecutor();
 private IBinder token;private Owned owned;private Receipt071 signer;private Owned.Id client;
 private String phase="idle",cause="";private int startId,bindCalls;private boolean started;private volatile boolean destroyed,dead;
 private long initial,minFree=Long.MAX_VALUE,peak,readyAt;private JSONObject ready;
 private void sample()throws Exception{
  long f=Owned.available(this);minFree=Math.min(minFree,f);Owned.need(f>=524288,"guest reserve");
  Owned.Id me=Owned.identity(android.os.Process.myPid());Owned.need(me!=null,"owner identity");long total=me.hwm;
  for(Owned.Id i:new Owned.Id[]{client,owned==null?null:owned.supervisor,owned==null?null:owned.child})if(i!=null){Owned.Id x=Owned.identity(i.pid);if(Owned.same(i,x))total+=x.hwm;}
  peak=Math.max(peak,total);Owned.need(total<=393216,"aggregate sampled HWM cap");
 }
 @Override public int onStartCommand(Intent intent,int flags,int id){synchronized(lock){if(intent!=null&&intent.getData()==null&&intent.getExtras()==null&&!started){started=true;startId=id;}}return START_NOT_STICKY;}
 @Override public IBinder onBind(Intent intent){synchronized(lock){bindCalls++;}return binder;}
 @Override public boolean onUnbind(Intent intent){return false;}
 private void cleanup(String why){
  synchronized(lock){if(!"running".equals(phase))return;phase="stopping";cause=why;lane.execute(this::finishOwned);}
 }
 private void death(IBinder exact){synchronized(lock){if(token!=exact)return;dead=true;cleanup("binder_death");}}
 private void finishOwned(){
  boolean ok=false;String failure="",proof="";
  try{
   try{sample();}catch(Exception e){failure=e.getClass().getSimpleName();}
   proof=owned.stop(true,true); // always reap on pressure or lifecycle failure
   sample();Owned.gone(client,4000);Owned.need(failure.isEmpty(),"resource gate failed");
   Owned.need(dead&&"binder_death".equals(cause)&&!destroyed&&!token.isBinderAlive(),"owner/client lifecycle mismatch");
   Owned.need(Owned.live(owned.self)&&!Owned.live(owned.supervisor)&&!Owned.live(owned.child)&&!Owned.live(client),"identity absence/owner survival");
   ok=true;
  }catch(Exception e){failure=e.getClass().getSimpleName();}
  try{
   JSONObject r=new JSONObject().put("kind","final").put("nonce",signer.nonce).put("ready",ready).put("status",ok?"PASS":"HOLD").put("cause",cause).put("error",failure).put("receipt",proof).put("client_binder_dead",dead&&!token.isBinderAlive())
    .put("client_identity_gone",!Owned.live(client)).put("child_identity_gone",!Owned.live(owned.child)).put("supervisor_identity_gone",!Owned.live(owned.supervisor)).put("owner_alive",Owned.live(owned.self)).put("started_service",started).put("bind_calls",bindCalls).put("destroyed_before_receipt",destroyed).put("minimum_sampled_available_kb",minFree).put("sampled_peak_kb",peak).put("elapsed_ms",SystemClock.elapsedRealtime()-readyAt);
   Receipt071.write(this,"last-final071.json",signer.seal(r));
  }catch(Exception ignored){/* no durable receipt means HOLD, never restart */}
  synchronized(lock){phase=ok?"reaped":"hold";}
  // Keep the started owner in HOLD if reap is not proven. Never launch a replacement.
  // Only release its independent started lifetime after actual owned cleanup.
  if(!proof.isEmpty())stopSelf(startId);
 }
 private String begin(IBinder lease,int caller)throws Exception{
  final Future<String> f;
  synchronized(lock){
   Owned.need(started&&!destroyed&&bindCalls==1&&"idle".equals(phase)&&token==null&&caller!=android.os.Process.myPid(),"only one started foreground client");
   token=lease;phase="starting";lease.linkToDeath(()->death(lease),0);
   f=lane.submit(()->{
    try{
     initial=Owned.available(this);minFree=initial;Owned.need(initial>=1048576,"initial guest gate");client=Owned.identity(caller);Owned.need(client!=null&&client.uid==android.os.Process.myUid()&&!dead&&token.isBinderAlive(),"client identity");
     File readyPath=new File(getFilesDir(),"last-ready071.json"),finalPath=new File(getFilesDir(),"last-final071.json");Owned.need(!readyPath.exists()&&!finalPath.exists(),"one fresh disposable attempt");
     signer=new Receipt071();owned=new Owned(this,"stubborn");sample();
     synchronized(lock){phase="running";readyAt=SystemClock.elapsedRealtime();ready=new JSONObject().put("kind","ready").put("nonce",signer.nonce).put("client",client.json()).put("ownership",owned.proof()).put("started_service",started).put("bind_calls",bindCalls).put("initial_available_kb",initial).put("minimum_sampled_available_kb",minFree).put("sampled_peak_kb",peak);
      Receipt071.write(this,"last-ready071.json",signer.seal(ready));
      if(dead||!token.isBinderAlive())cleanup("binder_death");
      else lane.scheduleWithFixedDelay(()->{synchronized(lock){if(!"running".equals(phase))return;}try{sample();if(SystemClock.elapsedRealtime()-readyAt>15000)cleanup("deadline");}catch(Exception e){cleanup("pressure");}},50,50,TimeUnit.MILLISECONDS);
     }
     return "ready";
    }catch(Exception e){synchronized(lock){phase="hold";}if(owned!=null)owned.cleanup();stopSelf(startId);throw e;}
   });
  }
  try{return f.get(12,TimeUnit.SECONDS);}catch(Exception e){cleanup("start_timeout");throw e;}
 }
 private final Binder binder=new Binder(){
  @Override protected boolean onTransact(int code,Parcel data,Parcel reply,int flags)throws RemoteException{
   if(code!=START)return super.onTransact(code,data,reply,flags);
   data.enforceInterface(DESCRIPTOR);if(Binder.getCallingUid()!=android.os.Process.myUid())throw new SecurityException("private owner");
   try{IBinder lease=data.readStrongBinder();Owned.need(lease!=null&&data.dataAvail()==0,"no additional data");String result=begin(lease,Binder.getCallingPid());reply.writeNoException();reply.writeString(result);return true;}
   catch(Exception e){throw new RemoteException("HOLD");}
  }
 };
 @Override public void onDestroy(){synchronized(lock){destroyed=true;cleanup("owner_destroyed");if(!"starting".equals(phase)&&!"stopping".equals(phase))lane.shutdown();}super.onDestroy();}
}
