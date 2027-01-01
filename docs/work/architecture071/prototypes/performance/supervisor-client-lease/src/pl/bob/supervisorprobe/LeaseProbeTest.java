package pl.bob.supervisorprobe;
import android.app.*;import android.content.*;import android.os.*;
import java.util.concurrent.*;import org.json.*;import java.io.*;
/** Distinct gate: client process dies, surviving owner must prove exact waitpid. Does not replace old owner-death HOLD. */
public final class LeaseProbeTest extends Instrumentation {
 static final class Bound implements AutoCloseable,ServiceConnection{
  final Context c;final CountDownLatch ready=new CountDownLatch(1);IBinder binder;boolean bound;
  Bound(Context c,Class<?> k)throws Exception{this.c=c;bound=c.bindService(new Intent(c,k),this,Context.BIND_AUTO_CREATE);Owned.need(bound,"bind private synthetic service");}
  public void onServiceConnected(ComponentName n,IBinder b){binder=b;ready.countDown();}
  public void onServiceDisconnected(ComponentName n){}
  IBinder get()throws Exception{Owned.need(ready.await(8,TimeUnit.SECONDS)&&binder!=null,"private service not ready");return binder;}
  public void close(){if(bound){bound=false;c.unbindService(this);}}
 }
 static String client(IBinder b,int code,IBinder owner)throws Exception{Parcel d=Parcel.obtain(),r=Parcel.obtain();try{d.writeInterfaceToken(LeaseClientService.DESCRIPTOR);if(code==LeaseClientService.START)d.writeStrongBinder(owner);Owned.need(b.transact(code,d,r,0),"client IPC");r.readException();return r.readString();}finally{d.recycle();r.recycle();}}
 static final long AGGREGATE_CAP_KB=393216,FREE_FLOOR_KB=524288,INITIAL_KB=1048576;
 static long minFree=Long.MAX_VALUE;
 static long aggregate(Context c,Owned.Id... ids)throws Exception{long free=Owned.available(c);minFree=Math.min(minFree,free);Owned.need(free>=FREE_FLOOR_KB,"guest reserve");long total=Owned.identity(android.os.Process.myPid()).hwm;for(Owned.Id i:ids){Owned.Id x=Owned.identity(i.pid);if(Owned.same(i,x))total+=x.hwm;}Owned.need(total<=AGGREGATE_CAP_KB,"aggregate cap");return total;}
 @Override public void onCreate(Bundle b){super.onCreate(b);start();}
 @Override public void onStart(){Bundle status=new Bundle();int ret=Activity.RESULT_CANCELED;JSONObject diagnostic=new JSONObject();
  try{Context c=getTargetContext();long initial=Owned.available(c);Owned.need(initial>=INITIAL_KB,"initial guest RAM gate");diagnostic.put("initial_available_kb",initial).put("observer",Owned.identity(android.os.Process.myPid()).json());
   try(Bound owner=new Bound(c,LeaseOwnerService.class);Bound client=new Bound(c,LeaseClientService.class)){
    IBinder ob=owner.get(),cb=client.get();CountDownLatch dead=new CountDownLatch(1);cb.linkToDeath(()->dead.countDown(),0);
    JSONObject r=new JSONObject(client(cb,LeaseClientService.START,ob));Owned.need("running".equals(r.getString("phase")),"owner not running");JSONObject proof=r.getJSONObject("ownership");Owned.Id op=Owned.Id.json(proof.getJSONArray("self")),sup=Owned.Id.json(proof.getJSONArray("supervisor")),child=Owned.Id.json(proof.getJSONArray("child")),clientId=Owned.identity(r.getInt("caller"));
    Owned.need(clientId!=null&&clientId.pid!=op.pid&&clientId.pid!=android.os.Process.myPid()&&clientId.uid==op.uid&&op.uid==android.os.Process.myUid()&&Owned.live(op)&&Owned.live(sup)&&Owned.live(child)&&sup.ppid==op.pid&&child.ppid==sup.pid,"actual distinct client/owner/child identity");
    long peak=aggregate(c,op,sup,child,clientId);diagnostic.put("before",r).put("client",clientId.json()).put("sampled_peak_kb",peak);
    // Duplicate start is rejected at client boundary, no replacement starts.
    boolean denied=false;try{client(cb,LeaseClientService.START,ob);}catch(Exception expected){denied=true;}Owned.need(denied,"duplicate client accepted");diagnostic.put("duplicate_client_held",true);
    denied=false;try{LeaseClientService.owner(ob,LeaseOwnerService.START,new Binder());}catch(Exception expected){denied=true;}Owned.need(denied,"foreign lease replacement accepted");diagnostic.put("foreign_lease_held",true);Owned.need("running".equals(new JSONObject(LeaseClientService.owner(ob,LeaseOwnerService.STATUS,null)).getString("phase")),"owner replaced after stale request");
    long t=SystemClock.elapsedRealtime();Owned.need("client self-death armed".equals(client(cb,LeaseClientService.DIE,null)),"client death not armed");Owned.need(dead.await(8,TimeUnit.SECONDS),"no client binder death");client.close();
    Owned.gone(clientId,4000);diagnostic.put("client_identity_gone",true);JSONObject after=null;long until=SystemClock.elapsedRealtime()+8000;
    while(SystemClock.elapsedRealtime()<until){Owned.need(Owned.live(op)&&ob.isBinderAlive(),"owner died, no receipt claim");after=new JSONObject(LeaseClientService.owner(ob,LeaseOwnerService.STATUS,null));diagnostic.put("after",after);peak=Math.max(peak,aggregate(c,op,sup,child));if("reaped".equals(after.getString("phase"))||"hold".equals(after.getString("phase")))break;SystemClock.sleep(40);}
    Owned.need(after!=null&&"reaped".equals(after.getString("phase")),"owner did not prove reap");Owned.need(proof.toString().equals(after.getJSONObject("ownership").toString()),"ownership changed");String log=after.getString("receipt");Owned.need(log.contains("TERM_OWNED child="+child.pid+"\n")&&log.contains("KILL_OWNED child="+child.pid+"\n")&&log.contains("REAPED child="+child.pid+" phase=2 exit=-1 signal=9\n")&&!log.contains("UNCERTAIN"),"missing exact waitpid receipt");Owned.gone(child,3000);Owned.gone(sup,3000);diagnostic.put("child_identity_gone",true).put("supervisor_identity_gone",true);
    diagnostic.put("client_binder_dead",true).put("owner_alive",Owned.live(op)).put("sampled_peak_kb",peak).put("minimum_sampled_available_kb",minFree).put("elapsed_ms",SystemClock.elapsedRealtime()-t);Owned.need(Owned.live(op),"owner gone");status.putString("result","CLIENT_DEATH_OWNER_REAP_PASS");ret=Activity.RESULT_OK;
   }
  }catch(Exception|AssertionError e){status.putString("result","HOLD");status.putString("error",e.toString());}finally{status.putString("diagnostic",diagnostic.toString());finish(ret,status);}
 }
}
