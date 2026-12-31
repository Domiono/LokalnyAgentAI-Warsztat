package pl.bob.probe;
import android.app.Service;
import android.content.Intent;
import android.os.*;
import com.google.ai.edge.litertlm.LiteRtLmJni;
import java.io.*;
/** Separate app worker; no model, files, network or tool authority. */
public final class ProbeService extends Service {
    static final int RUN=1, STOP=2, RESULT=3;
    private HandlerThread thread;
    private Messenger endpoint;
    @Override public void onCreate() {
        super.onCreate();
        thread=new HandlerThread("native-abi-probe");
        thread.start();
        endpoint=new Messenger(new Handler(thread.getLooper(), msg -> {
            if (msg.what==STOP) {
                // Own disposable worker process only; never the host/test process.
                android.os.Process.killProcess(android.os.Process.myPid());
                return true;
            }
            if (msg.what!=RUN || msg.replyTo==null) return false;
            Bundle b=new Bundle();
            b.putInt("pid",android.os.Process.myPid());
            try {
                LiteRtLmJni jni=new LiteRtLmJni();
                // Exact native method from vendor Engine.Companion; ERROR and WARNING.
                jni.nativeSetMinLogSeverity(4);
                jni.nativeSetMinLogSeverity(3);
                boolean lm=false,core=false;
                try (BufferedReader r=new BufferedReader(new FileReader("/proc/self/maps"))) {
                    String line;
                    while ((line=r.readLine())!=null) {
                        lm|=line.contains("/liblitertlm_jni.so");
                        core|=line.contains("/libLiteRt.so");
                    }
                }
                if (!lm || !core) throw new IllegalStateException("Vendor native library maps missing");
                b.putBoolean("native_returned",true);
                b.putBoolean("lm_mapped",lm);
                b.putBoolean("core_mapped",core);
                b.putString("abi",Build.SUPPORTED_ABIS[0]);
            } catch (Throwable failure) {
                b.putBoolean("native_returned",false);
                b.putString("error_type",failure.getClass().getName());
            }
            Message reply=Message.obtain(null,RESULT);reply.setData(b);
            try { msg.replyTo.send(reply); } catch (RemoteException ignored) {}
            return true;
        }));
    }
    @Override public IBinder onBind(Intent intent) { return endpoint.getBinder(); }
    @Override public void onDestroy() { if(thread!=null)thread.quitSafely();super.onDestroy(); }
}
