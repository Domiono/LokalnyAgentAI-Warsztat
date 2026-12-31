package pl.localagent.ai;
import android.content.Context;import android.database.Cursor;import android.database.sqlite.SQLiteDatabase;
import java.io.*;import java.util.*;import java.util.function.*;
/** HOLD dedicated no-backup, app-private SQLite; no default creation or route.
 * Single host owner worker only. No project/provider-visible DB or key handle.
 */
final class PrivateExperience070 implements AutoCloseable{
 final SQLiteDatabase db;boolean closed;
 PrivateExperience070(Context context,boolean enabled)throws Exception{
  if(!enabled){db=null;return;}
  File dir=context.getNoBackupFilesDir().getCanonicalFile(),f=new File(dir,"bob-experience070.sqlite");
  if(!f.equals(f.getCanonicalFile()))throw new IOException("private storage path");
  db=SQLiteDatabase.openDatabase(f.getPath(),null,SQLiteDatabase.CREATE_IF_NECESSARY|SQLiteDatabase.NO_LOCALIZED_COLLATORS);
  try{
   db.disableWriteAheadLogging();
   // This PRAGMA returns a row. Android execSQL rejects result-returning
   // statements; read the actual enabled setting before opening the bank.
   try(Cursor setting=db.rawQuery("PRAGMA secure_delete=ON",null)){
    if(!setting.moveToFirst()||setting.getInt(0)!=1)throw new IOException("private secure delete unavailable");
   }
   db.execSQL("CREATE TABLE IF NOT EXISTS experience_device070(id INTEGER PRIMARY KEY CHECK(id=1), phase TEXT NOT NULL, epoch TEXT)");
   new AndroidExperienceStore070(db);
  }catch(Exception e){db.close();throw e;}
 }
 String[] row()throws Exception{
  if(closed||db==null)throw new IOException("disabled");
  try(Cursor c=db.rawQuery("SELECT phase,epoch FROM experience_device070 WHERE id=1",null)){
   return c.moveToFirst()?new String[]{c.getString(0),c.getString(1)}:new String[]{"disabled",null};
  }
 }
 boolean anyBankRows()throws Exception{try(Cursor c=db.rawQuery("SELECT COUNT(*) FROM bob_experience_bank070",null)){return !c.moveToFirst()||c.getLong(0)!=0;}}
 void set(String phase,String epoch){db.execSQL("INSERT OR REPLACE INTO experience_device070(id,phase,epoch) VALUES(1,?,?)",new Object[]{phase,epoch});}
 void transition(String from,String to,String epoch)throws Exception{
  db.beginTransaction();try{if(!from.equals(row()[0]))throw new IOException("state changed");set(to,epoch);db.setTransactionSuccessful();}finally{db.endTransaction();}
 }
 String status(){
  if(db==null||closed)return "disabled";
  try{
   String[] r=row();boolean exists=PilotKeys070.exists(PilotKeys070.BANK);
   if("disabled".equals(r[0])&&r[1]==null&&!exists&&!anyBankRows())return "disabled";
   if("enabled".equals(r[0])&&r[1]!=null&&r[1].matches("[a-f0-9]{32}")&&exists){byte[] proof=PilotKeys070.bank().sign(new byte[]{1,2,3});if(proof!=null&&proof.length==32)return "enabled";}
  }catch(Exception e){}
  return "unavailable";
 }
 synchronized boolean optIn(boolean explicit)throws Exception{
  if(!explicit||closed||db==null)return false;
  if("enabled".equals(status()))return true;
  if(!"disabled".equals(status()))return false;
  String epoch=UUID.randomUUID().toString().replace("-","");
  db.beginTransaction();try{
   if(!"disabled".equals(row()[0])||anyBankRows()||PilotKeys070.exists(PilotKeys070.BANK))return false;
   set("creating",epoch);db.setTransactionSuccessful();
  }finally{db.endTransaction();}
  // Crash leaves creating unavailable; no implicit cleanup/recreate.
  PilotKeys070.createBank();transition("creating","enabled",epoch);return "enabled".equals(status());
 }
 synchronized boolean erase(boolean explicit)throws Exception{
  if(!explicit||closed||db==null)return false;
  // Explicit device-wide method erasure. Never touch shared pilot alias/data.
  db.beginTransaction();try{set("erasing",null);db.execSQL("DELETE FROM bob_experience_bank070");db.setTransactionSuccessful();}finally{db.endTransaction();}
  PilotKeys070.eraseBank();transition("erasing","disabled",null);return "disabled".equals(status());
 }
 void check(String epoch)throws Exception{
  String[] r=row();if(!"enabled".equals(r[0])||!Objects.equals(epoch,r[1])||!PilotKeys070.exists(PilotKeys070.BANK))throw new IOException("device storage state changed");
 }
 ExperienceBank070 bank(Portable070.Auth run,LongSupplier clock,ExperienceBank070.Fresh fresh,ExperienceBank070.CurrentProject scope)throws Exception{
  if(!"enabled".equals(status()))throw new IOException("private experience unavailable");
  String epoch=row()[1];Portable070.MacProvider handle=PilotKeys070.bank();
  Portable070.MacProvider guarded=data->{check(epoch);byte[] mac=handle.sign(data);check(epoch);return mac;};
  return new ExperienceBank070(new AndroidExperienceStore070(db,()->check(epoch)),run,guarded,clock,fresh,scope);
 }
 public synchronized void close(){closed=true;if(db!=null)db.close();}
}
