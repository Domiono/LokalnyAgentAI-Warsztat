package pl.localagent.ai;
import android.app.Activity;
import android.content.*;
import android.content.pm.*;
import android.database.Cursor;
import android.net.Uri;
import android.os.*;
import android.provider.DocumentsContract;
import android.system.*;
import java.io.*;
import java.util.*;

/** Android-only adapter for exact local system external-storage document result.
 * Deliberately rejects cloud/downloads/unknown authorities, trees, virtual docs,
 * unknown size and non-regular descriptor. No persisted grant or path reopening. */
final class AndroidDocxSaf076 {
 static final String AUTHORITY="com.android.externalstorage.documents",PACKAGE="com.android.externalstorage";
 static final String MIME="application/vnd.openxmlformats-officedocument.wordprocessingml.document";
 static Intent pickerIntent(){
  Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType(MIME);i.addCategory(Intent.CATEGORY_OPENABLE);
  i.putExtra(Intent.EXTRA_LOCAL_ONLY,true);i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,false);
  i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);return i;
 }
 static void need(boolean x)throws IOException{DocxAttachment076.need(x);}
 static boolean exactUri(Uri u){
  if(u==null||!"content".equals(u.getScheme())||!AUTHORITY.equals(u.getAuthority())||u.getQuery()!=null||u.getFragment()!=null)return false;
  List<String> p=u.getPathSegments();
  if(p.size()!=2||!"document".equals(p.get(0)))return false;
  String id=p.get(1);if(!id.startsWith("primary:")||id.length()<=8||id.length()>1024)return false;
  for(String part:id.substring(8).split("/",-1)){
   if(part.isEmpty()||part.equals(".")||part.equals("..")||part.contains("\\")||part.contains(":"))return false;
   for(int k=0;k<part.length();k++)if(Character.isISOControl(part.charAt(k))||Character.getType(part.charAt(k))==Character.FORMAT)return false;
  }return true;
 }
 static boolean provider(Context c){
  ProviderInfo p=c.getPackageManager().resolveContentProvider(AUTHORITY,PackageManager.MATCH_SYSTEM_ONLY);
  return p!=null&&PACKAGE.equals(p.packageName)&&AUTHORITY.equals(p.authority)&&p.applicationInfo!=null&&(p.applicationInfo.flags&(ApplicationInfo.FLAG_SYSTEM|ApplicationInfo.FLAG_UPDATED_SYSTEM_APP))!=0;
 }
 static boolean granted(Context c,Uri uri){return exactUri(uri)&&provider(c)&&c.checkUriPermission(uri,android.os.Process.myPid(),android.os.Process.myUid(),Intent.FLAG_GRANT_READ_URI_PERMISSION)==PackageManager.PERMISSION_GRANTED;}
 static org.json.JSONObject acceptResult(DocxAttachment076 session,DocxAttachment076.Picker ticket,Context c,int resultCode,Intent data,CancellationSignal cancellation)throws Exception{
  session.checkPicker(ticket);
  if(resultCode!=Activity.RESULT_OK){session.cancelPicker(ticket);return new org.json.JSONObject().put("phase","picker_cancelled").put("did_read",false).put("persisted",false);}
  try{DocxAttachment076.Source selected=returned(c,data,cancellation);session.checkPicker(ticket);return session.selected(ticket,selected);}
  catch(Exception e){session.cancelPicker(ticket);throw e;}
 }
 private static DocxAttachment076.Source returned(Context c,Intent data,CancellationSignal cancellation)throws Exception{
  need(c!=null&&data!=null&&cancellation!=null&&!cancellation.isCanceled()&&(data.getFlags()&Intent.FLAG_GRANT_READ_URI_PERMISSION)!=0);
  Uri u=data.getData();need(exactUri(u)&&DocumentsContract.isDocumentUri(c,u)&&granted(c,u));
  ClipData clips=data.getClipData();
  if(clips!=null){need(clips.getItemCount()==1&&u.equals(clips.getItemAt(0).getUri())&&clips.getItemAt(0).getIntent()==null&&clips.getItemAt(0).getText()==null);}
  Stamp s=stamp(c,u,cancellation);need(!cancellation.isCanceled()&&granted(c,u));return new Selected(c,u,s);
 }
 static final class Stamp {
  final String id,name,mime;final long size,last,flags;
  Stamp(String i,String n,String m,long s,long l,long f){id=i;name=n;mime=m;size=s;last=l;flags=f;}
  boolean same(Stamp x){return x!=null&&id.equals(x.id)&&name.equals(x.name)&&mime.equals(x.mime)&&size==x.size&&last==x.last&&flags==x.flags;}
 }
 static Stamp stamp(Context c,Uri u,CancellationSignal cancel)throws Exception{
  need(granted(c,u));String[] fields={DocumentsContract.Document.COLUMN_DOCUMENT_ID,DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_MIME_TYPE,DocumentsContract.Document.COLUMN_SIZE,DocumentsContract.Document.COLUMN_LAST_MODIFIED,DocumentsContract.Document.COLUMN_FLAGS};
  try(Cursor cur=c.getContentResolver().query(u,fields,null,null,null,cancel)){
   need(cur!=null&&cur.moveToFirst());
   int[] idx=new int[fields.length];for(int i=0;i<fields.length;i++){idx[i]=cur.getColumnIndex(fields[i]);need(idx[i]>=0);}
   for(int i=0;i<4;i++)need(!cur.isNull(idx[i]));need(!cur.isNull(idx[5]));
   Stamp s=new Stamp(cur.getString(idx[0]),cur.getString(idx[1]),cur.getString(idx[2]),cur.getLong(idx[3]),cur.isNull(idx[4])?-1:cur.getLong(idx[4]),cur.getLong(idx[5]));
   need(!cur.moveToNext()&&DocumentsContract.getDocumentId(u).equals(s.id)&&s.name.equals(s.id.substring(Math.max(s.id.lastIndexOf('/'),7)+1))&&DocxAttachment076.name(s.name)&&MIME.equals(s.mime)&&s.size>0&&s.size<=DocxAttachment076.CAP&&(s.flags&DocumentsContract.Document.FLAG_VIRTUAL_DOCUMENT)==0);
   return s;
  }
 }
 static boolean same(StructStat a,StructStat b){return a.st_dev==b.st_dev&&a.st_ino==b.st_ino&&a.st_size==b.st_size&&a.st_mtime==b.st_mtime&&a.st_ctime==b.st_ctime&&a.st_mode==b.st_mode;}
 static final class Selected implements DocxAttachment076.Source {
  final Context context;final Uri uri;final Stamp expected;
  private Selected(Context c,Uri u,Stamp s){context=c;uri=u;expected=s;}
  public String identity(){return uri.toString();}
  public String name(){return expected.name;}
  public long size(){return expected.size;}
  public boolean granted(){return AndroidDocxSaf076.granted(context,uri);}
  public byte[] read(DocxAttachment076.Cancellation stopped)throws Exception{
   need(!stopped.getAsBoolean()&&granted());CancellationSignal signal=new CancellationSignal();
   ParcelFileDescriptor fd;
   try(AutoCloseable hook=stopped.onCancel(signal::cancel)){
    need(expected.same(stamp(context,uri,signal))&&!stopped.getAsBoolean());
    fd=context.getContentResolver().openFileDescriptor(uri,"r",signal);need(fd!=null);
   }
   try(ParcelFileDescriptor.AutoCloseInputStream in=new ParcelFileDescriptor.AutoCloseInputStream(fd);
       AutoCloseable hook=stopped.onCancel(()->{try{signal.cancel();}finally{try{fd.close();}catch(IOException ignored){}}})){
    StructStat before=Os.fstat(fd.getFileDescriptor());need(OsConstants.S_ISREG(before.st_mode)&&before.st_size==expected.size);
    byte[] raw=new byte[(int)expected.size];int pos=0;
    try{
     while(pos<raw.length){need(!stopped.getAsBoolean()&&granted());int n=in.read(raw,pos,Math.min(8192,raw.length-pos));need(n>0);pos+=n;}
     need(!stopped.getAsBoolean()&&in.read()==-1&&same(before,Os.fstat(fd.getFileDescriptor()))&&granted()&&expected.same(stamp(context,uri,signal))&&!stopped.getAsBoolean());
     return raw;
    }catch(Exception e){Arrays.fill(raw,(byte)0);throw e;}
   }
  }
 }
}
