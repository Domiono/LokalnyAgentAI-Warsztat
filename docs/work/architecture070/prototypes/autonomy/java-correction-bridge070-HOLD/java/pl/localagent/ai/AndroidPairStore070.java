package pl.localagent.ai;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import java.io.*;
/** HOLD Android-compatible atomic current ingress + active-goal store.
 * Host supplies existing private SQLite database/table, no production hook.
 */
final class AndroidPairStore070 implements Challenge070.AtomicHost{
 private static final String LIVE="live_goal_rebuilt070_HOLD",CH="live_cancel_challenge070_HOLD";
 final SQLiteDatabase db;
 AndroidPairStore070(SQLiteDatabase db){if(db==null)throw new IllegalArgumentException("db");this.db=db;}
 String read(String key)throws Exception{try(Cursor c=db.rawQuery("SELECT value FROM chat_options WHERE name=?",new String[]{key})){return c.moveToFirst()?c.getString(0):null;}}
 void write(String key,String raw)throws Exception{if(raw==null)throw new IOException("no silent deletion");ContentValues v=new ContentValues();v.put("name",key);v.put("value",raw);if(db.insertWithOnConflict("chat_options",null,v,SQLiteDatabase.CONFLICT_REPLACE)<0)throw new IOException("state write");}
 public <T>T transaction(Challenge070.Work<T> work)throws Exception{
  if(db.inTransaction())throw new IOException("nested worker transaction");
  db.beginTransaction();try{
   Challenge070.Pair p=new Challenge070.Pair(){public String live()throws Exception{return read(LIVE);}public String challenge()throws Exception{return read(CH);}public void live(String raw)throws Exception{write(LIVE,raw);}public void challenge(String raw)throws Exception{write(CH,raw);}};
   T out=work.run(p);db.setTransactionSuccessful();return out;
  }finally{db.endTransaction();}
 }
}
