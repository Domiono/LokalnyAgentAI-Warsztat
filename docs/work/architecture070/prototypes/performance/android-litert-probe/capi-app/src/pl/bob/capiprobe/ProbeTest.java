package pl.bob.capiprobe;
import android.app.Instrumentation;
import android.content.*;
import android.os.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
/** Actual instrumentation test; separate worker native load/reap/reload, no model initialization. */
public final class ProbeTest extends Instrumentation {
    @Override public void onCreate(Bundle args) { super.onCreate(args); start(); }
    static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
    private Bundle cycle(Context context,int prior) throws Exception {
        CountDownLatch connected=new CountDownLatch(1),dead=new CountDownLatch(1),done=new CountDownLatch(1);
        AtomicReference<IBinder> binder=new AtomicReference<>();
        AtomicReference<Bundle> result=new AtomicReference<>();
        HandlerThread receiverThread=new HandlerThread("probe-test-receiver");
        receiverThread.start();
        ServiceConnection link=new ServiceConnection(){
            @Override public void onServiceConnected(ComponentName n,IBinder b){binder.set(b);connected.countDown();}
            @Override public void onServiceDisconnected(ComponentName n){dead.countDown();}
        };
        boolean bound=false;
        try {
            bound=context.bindService(new Intent(context,ProbeService.class),link,Context.BIND_AUTO_CREATE);
            require(bound && connected.await(15,TimeUnit.SECONDS),"worker connect timeout");
            IBinder raw=binder.get();require(raw!=null,"missing binder");
            raw.linkToDeath(dead::countDown,0);
            Messenger out=new Messenger(raw);
            Messenger in=new Messenger(new Handler(receiverThread.getLooper(),m->{if(m.what!=ProbeService.RESULT)return false;result.set(m.getData());done.countDown();return true;}));
            Message run=Message.obtain(null,ProbeService.RUN);run.replyTo=in;out.send(run);
            require(done.await(20,TimeUnit.SECONDS),"native response timeout");
            Bundle r=result.get();require(r!=null && r.getBoolean("native_returned"),"native failure:"+(r==null?"null":r.getString("error_type")));
            int pid=r.getInt("pid");
            require(pid>0 && pid!=android.os.Process.myPid() && pid!=prior,"worker pid not separate/fresh");
            require(r.getBoolean("vendor") && r.getBoolean("shim"),"actual app namespace maps missing");
            require(r.getString("abi")!=null,"ABI missing");
            out.send(Message.obtain(null,ProbeService.STOP));
            require(dead.await(10,TimeUnit.SECONDS),"worker death not observed");
            r.putBoolean("binder_death",true);
            return r;
        } finally {
            if(bound)context.unbindService(link);
            receiverThread.quitSafely();
            receiverThread.join(2000);
        }
    }
    @Override public void onStart(){
        Bundle out=new Bundle();
        try {
            Context c=getTargetContext();
            Bundle first=cycle(c,-1);
            Bundle second=cycle(c,first.getInt("pid"));
            out.putString("result","CAPI_APP_NAMESPACE_PASS");
            out.putString("abi",second.getString("abi"));
            out.putInt("host_pid",android.os.Process.myPid());
            out.putInt("worker1_pid",first.getInt("pid"));
            out.putInt("worker2_pid",second.getInt("pid"));
            out.putBoolean("two_actual_native_calls",first.getBoolean("native_returned")&&second.getBoolean("native_returned"));
            out.putBoolean("two_binder_deaths",first.getBoolean("binder_death")&&second.getBoolean("binder_death"));
            out.putBoolean("model_loaded",false);
            out.putString("capi_version","1.2.0");
            for (String key : new String[]{"rss_before_kb","rss_after_kb","rss_hwm_kb","pss_before_kb","pss_after_kb"}) {
                out.putLong("worker1_"+key,first.getLong(key));
                out.putLong("worker2_"+key,second.getLong(key));
            }
            finish(android.app.Activity.RESULT_OK,out);
        } catch(Throwable t) {
            out.putString("result","CAPI_APP_NAMESPACE_FAIL");
            out.putString("error",t.getClass().getName()+": "+t.getMessage());
            finish(android.app.Activity.RESULT_CANCELED,out);
        }
    }
}
