package pl.bob.supervisorprobe;
import android.app.Activity;import android.content.*;import android.os.*;import android.widget.TextView;
/** Sole disposable foreground client (no extra observer process or binding). */
public final class LastClientActivity extends Activity {
 private boolean launched,bound;private final Binder lease=new Binder();
 private final ServiceConnection connection=new ServiceConnection(){
  public void onServiceConnected(ComponentName n,IBinder owner){
   new Thread(()->{
    Parcel d=Parcel.obtain(),r=Parcel.obtain();
    try{d.writeInterfaceToken(LastOwnerService.DESCRIPTOR);d.writeStrongBinder(lease);Owned.need(owner.transact(LastOwnerService.START,d,r,0),"owner IPC");r.readException();Owned.need("ready".equals(r.readString()),"owner not ready");
      // Keep the sole binding alive until real process death; no unbind() first.
      runOnUiThread(()->new Handler(Looper.getMainLooper()).postDelayed(()->android.os.Process.killProcess(android.os.Process.myPid()),4000));
    }catch(Exception e){runOnUiThread(()->{TextView v=new TextView(LastClientActivity.this);v.setText("HOLD");setContentView(v);});}finally{d.recycle();r.recycle();}
   },"synthetic-last-client").start();
  }
  public void onServiceDisconnected(ComponentName n){}
 };
 @Override protected void onCreate(Bundle b){super.onCreate(b);TextView v=new TextView(this);v.setText("Disposable supervisor last client probe");setContentView(v);}
 @Override protected void onPostResume(){super.onPostResume();if(launched)return;launched=true;
  // Only fixed launcher and no external command path, arguments or payload.
  Intent source=getIntent();if(source.getData()!=null||source.getExtras()!=null)return;
  Intent fixed=new Intent(this,LastOwnerService.class);
  if(startService(fixed)!=null)bound=bindService(fixed,connection,Context.BIND_AUTO_CREATE);
 }
 @Override protected void onDestroy(){if(bound){bound=false;unbindService(connection);}super.onDestroy();}
}
