package pl.localagent.ai;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import java.io.IOException;
import java.util.Objects;
/** Compile-only Android adapter. Host must supply app-private database and native key handles. */
final class AndroidExperienceStore070 implements ExperienceBank070.AtomicText{
 interface Guard{void check()throws Exception;}
 private final SQLiteDatabase db;private final Guard guard;
 AndroidExperienceStore070(SQLiteDatabase db){this(db,()->{});}
 AndroidExperienceStore070(SQLiteDatabase db,Guard guard){this.db=Objects.requireNonNull(db);this.guard=Objects.requireNonNull(guard);db.execSQL("CREATE TABLE IF NOT EXISTS bob_experience_bank070 (id INTEGER PRIMARY KEY CHECK(id=1), sealed TEXT NOT NULL)");}
 public String load()throws Exception{
  guard.check();try(Cursor c=db.rawQuery("SELECT sealed FROM bob_experience_bank070 WHERE id=1",null)){
   if(!c.moveToFirst())return null;String raw=c.getString(0);if(raw==null||Portable070.utf8(raw).length>Portable070.CAP||c.moveToNext())throw new IOException("bank storage bound");return raw;
  }
 }
 public boolean cas(String old,String next)throws Exception{
  if(next==null||Portable070.utf8(next).length>Portable070.CAP)throw new IOException("bank storage bound");
  db.beginTransaction();try{
   guard.check();if(!Objects.equals(load(),old))return false;
   ContentValues row=new ContentValues();row.put("sealed",next);
   boolean saved;
   if(old==null){row.put("id",1);saved=db.insertOrThrow("bob_experience_bank070",null,row)!=-1;}
   else saved=db.update("bob_experience_bank070",row,"id=1 AND sealed=?",new String[]{old})==1;
   if(saved)db.setTransactionSuccessful();return saved;
  }finally{db.endTransaction();}
 }
}
