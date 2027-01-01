package pl.bob.supervisorprobe;
import android.app.Service;
import android.content.Intent;
import android.os.*;
import java.util.concurrent.*;
import org.json.*;
/** QA-only surviving owner. Private fixed worker, no caller-supplied PID or path. */
public final class LeaseOwnerService extends Service {
 static final String DESCRIPTOR="pl.bob.supervisorprobe.leaseowner071";
 static final int START=IBinder.FIRST_CALL_TRANSACTION,STATUS=START+1;
 private final Object lock=new Object();private final ExecutorService cleanup=Executors.newSingleThreadExecutor();
 private Owned owned;private IBinder clientToken;private int caller;private String phase="idle",receipt="",error="";private boolean destroyed,clientDead;
 private void finishIfDestroyed(){if(destroyed&&("hold".equals(phase)||"reaped".equals(phase)||"idle".equals(phase)))cleanup.shutdown();}
 private void queuedDeath(final IBinder exact){
  synchronized(lock){if(exact!=clientToken)return;clientDead=true;if(!"running".equals(phase))return;phase="stopping";final Owned captured=owned;
   try{cleanup.execute(()->{String proof=null,failure="";try{proof=captured.stop(true,true);}catch(Exception e){failure=e.toString();}
    synchronized(lock){if(exact!=clientToken||owned!=captured)return;if(proof!=null){receipt=proof;phase="reaped";}else{error=failure;phase="hold";}finishIfDestroyed();}
   });}catch(RejectedExecutionException e){phase="hold";error="cleanup worker unavailable";finishIfDestroyed();}
  }
 }
 private JSONObject startLease(IBinder lease,int pid)throws Exception{
  final Future<JSONObject> f;
  synchronized(lock){Owned.need(!destroyed&&owned==null&&clientToken==null&&"idle".equals(phase),"one lease only");clientToken=lease;caller=pid;phase="starting";
   try{lease.linkToDeath(()->queuedDeath(lease),0);
    // Same surviving dedicated worker creates and reaps. The native parent-death
    // signal is thread-sensitive; do not spawn on a transient Binder pool thread.
    f=cleanup.submit(()->{
     synchronized(lock){if(clientDead||destroyed||!lease.isBinderAlive()){phase="hold";error="client gone before worker creation";finishIfDestroyed();return view();}}
     try{Owned created=new Owned(LeaseOwnerService.this,"stubborn");synchronized(lock){owned=created;phase="running";if(destroyed||clientDead||!lease.isBinderAlive())queuedDeath(lease);return view();}}
     catch(Exception e){synchronized(lock){phase="hold";error=e.toString();finishIfDestroyed();}throw e;}
    });
   }catch(Exception e){phase="hold";error=e.toString();finishIfDestroyed();throw e;}
  }
  try{return f.get(12,TimeUnit.SECONDS);}catch(Exception e){queuedDeath(lease);throw e;}
 }
 private JSONObject view()throws Exception{synchronized(lock){JSONObject r=new JSONObject().put("phase",phase).put("caller",caller).put("receipt",receipt).put("error",error);if(owned!=null)r.put("ownership",owned.proof());return r;}}
 private final Binder b=new Binder(){
  @Override protected boolean onTransact(int code,Parcel data,Parcel reply,int flags)throws RemoteException{
   if(code!=START&&code!=STATUS)return super.onTransact(code,data,reply,flags);
   data.enforceInterface(DESCRIPTOR);if(Binder.getCallingUid()!=android.os.Process.myUid())throw new SecurityException("private lease");
   try{
    if(code==START){IBinder lease=data.readStrongBinder();Owned.need(lease!=null&&data.dataAvail()==0&&Binder.getCallingPid()!=android.os.Process.myPid(),"nonlocal client token");
     JSONObject started=startLease(lease,Binder.getCallingPid());reply.writeNoException();reply.writeString(started.toString());return true;
    }else Owned.need(data.dataAvail()==0,"no status arguments");
    reply.writeNoException();reply.writeString(view().toString());return true;
   }catch(Exception e){throw new RemoteException(e.toString());}
  }
 };
 @Override public IBinder onBind(Intent intent){return b;}
 @Override public void onDestroy(){synchronized(lock){destroyed=true;if(clientToken!=null)queuedDeath(clientToken);finishIfDestroyed();}super.onDestroy();}
}
