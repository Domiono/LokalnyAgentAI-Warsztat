package pl.bob.capiprobe;
import android.app.Service;
import android.content.Intent;
import android.os.*;
import java.io.*;
/** Private application worker process, separate from instrumentation host. */
public final class ProbeService extends Service {
    static final int RUN=1, STOP=2, RESULT=3;
    private HandlerThread thread;
    private Messenger endpoint;
    static long statusKb(String field) throws IOException {
        try(BufferedReader r=new BufferedReader(new FileReader("/proc/self/status"))) {
            String line;while((line=r.readLine())!=null)if(line.startsWith(field+":")) {
                String[] words=line.trim().split("\\s+");return Long.parseLong(words[1]);
            }
        }
        throw new IOException("Memory field absent: "+field);
    }
    static boolean mapped(String so) throws IOException {
        try(BufferedReader r=new BufferedReader(new FileReader("/proc/self/maps"))) {
            String line;while((line=r.readLine())!=null)if(line.contains("/"+so))return true;
        }
        return false;
    }
    @Override public void onCreate() {
        super.onCreate();
        thread=new HandlerThread("capi-app-probe");
        thread.start();
        endpoint=new Messenger(new Handler(thread.getLooper(),msg->{
            if(msg.what==STOP){android.os.Process.killProcess(android.os.Process.myPid());return true;}
            if(msg.what!=RUN||msg.replyTo==null)return false;
            Bundle b=new Bundle();b.putInt("pid",android.os.Process.myPid());
            try {
                long before=statusKb("VmRSS"), pssBefore=Debug.getPss();
                int rc=NativeCapi.nativeNoModelGuard();
                long after=statusKb("VmRSS"), hwm=statusKb("VmHWM"), pssAfter=Debug.getPss();
                boolean vendor=mapped("liblitert-lm.so"),shim=mapped("libbob_capi_probe.so");
                b.putInt("native_rc",rc);b.putBoolean("vendor",vendor);b.putBoolean("shim",shim);
                b.putLong("rss_before_kb",before);b.putLong("rss_after_kb",after);
                b.putLong("pss_before_kb",pssBefore);b.putLong("pss_after_kb",pssAfter);b.putLong("rss_hwm_kb",hwm);
                b.putString("abi",Build.SUPPORTED_ABIS[0]);
                b.putBoolean("native_returned",rc==0&&vendor&&shim&&before>0&&after>0&&pssBefore>0&&pssAfter>0&&hwm>=after&&hwm<262144);
            } catch(Throwable failure) {b.putBoolean("native_returned",false);b.putString("error_type",failure.getClass().getName());}
            Message reply=Message.obtain(null,RESULT);reply.setData(b);
            try{msg.replyTo.send(reply);}catch(RemoteException ignored){}
            return true;
        }));
    }
    @Override public IBinder onBind(Intent intent){return endpoint.getBinder();}
    @Override public void onDestroy(){if(thread!=null)thread.quitSafely();super.onDestroy();}
}
