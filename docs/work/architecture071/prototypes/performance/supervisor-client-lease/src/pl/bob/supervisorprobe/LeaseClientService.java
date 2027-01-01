package pl.bob.supervisorprobe;
import android.app.Service;
import android.content.Intent;
import android.os.*;
/** QA-only separate client. Self death only, no worker or PID authority. */
public final class LeaseClientService extends Service {
 static final String DESCRIPTOR="pl.bob.supervisorprobe.leaseclient071";
 static final int START=IBinder.FIRST_CALL_TRANSACTION,DIE=START+1;
 private final Binder lease=new Binder();private boolean started;
 static String owner(IBinder b,int code,IBinder token)throws Exception{Parcel d=Parcel.obtain(),r=Parcel.obtain();try{d.writeInterfaceToken(LeaseOwnerService.DESCRIPTOR);if(code==LeaseOwnerService.START)d.writeStrongBinder(token);Owned.need(b.transact(code,d,r,0),"owner IPC");r.readException();return r.readString();}finally{d.recycle();r.recycle();}}
 private final Binder b=new Binder(){
  @Override protected boolean onTransact(int code,Parcel data,Parcel reply,int flags)throws RemoteException{
   if(code!=START&&code!=DIE)return super.onTransact(code,data,reply,flags);data.enforceInterface(DESCRIPTOR);if(Binder.getCallingUid()!=android.os.Process.myUid())throw new SecurityException("private test client");
   try{synchronized(LeaseClientService.this){
    if(code==START){IBinder owner=data.readStrongBinder();Owned.need(owner!=null&&data.dataAvail()==0&&!started,"one client lease");started=true;String result=owner(owner,LeaseOwnerService.START,lease);reply.writeNoException();reply.writeString(result);}
    else{Owned.need(started&&data.dataAvail()==0,"no arbitrary death argument");reply.writeNoException();reply.writeString("client self-death armed");new Handler(Looper.getMainLooper()).postDelayed(()->android.os.Process.killProcess(android.os.Process.myPid()),100);}
   }return true;}catch(Exception e){throw new RemoteException(e.toString());}
  }
 };
 @Override public IBinder onBind(Intent intent){return b;}
}
