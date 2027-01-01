package pl.bob.supervisorprobe;
import android.app.Service;
import android.content.Intent;
import android.os.*;
/** Private synthetic service. Only self process may be terminated. No PID input. */
public final class OwnerService extends Service {
 static final int START=IBinder.FIRST_CALL_TRANSACTION, DIE=START+1;
 static final String DESCRIPTOR="pl.bob.supervisorprobe.owner071";
 private Owned owned;
 private final Binder b=new Binder(){
  @Override protected boolean onTransact(int code,Parcel data,Parcel reply,int flags)throws RemoteException{
   if(code!=START&&code!=DIE)return super.onTransact(code,data,reply,flags);
   data.enforceInterface(DESCRIPTOR);
   if(Binder.getCallingUid()!=android.os.Process.myUid()||data.dataAvail()!=0)throw new SecurityException("synthetic private service");
   try{
    if(code==START){
     Owned.need(owned==null,"already owns worker");
     owned=new Owned(OwnerService.this,"stubborn");
     reply.writeNoException();reply.writeString(owned.proof().toString());
    }else{
     Owned.need(owned!=null&&owned.owner.isAlive(),"no owned worker");
     reply.writeNoException();reply.writeString("self-death armed");
     new Handler(Looper.getMainLooper()).postDelayed(()->android.os.Process.killProcess(android.os.Process.myPid()),100);
    }
   }catch(Exception e){throw new RemoteException(e.toString());}
   return true;
  }
 };
 @Override public IBinder onBind(Intent intent){return b;}
 @Override public void onDestroy(){if(owned!=null)owned.cleanup();super.onDestroy();}
}
