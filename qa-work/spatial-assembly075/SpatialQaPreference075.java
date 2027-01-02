package pl.localagent.ai;
import android.content.SharedPreferences;
import java.io.IOException;
import org.json.JSONArray;
/** QA-only read of exact two public SharedPreferences getters/defaults used by Bob MainActivity. */
final class SpatialQaPreference075 {
 static final String NAME="private_agent",OPT="local_geometry_pilot_opt_in070",HISTORY="chat_history";
 static final class Snapshot {final boolean enabled;final int historyCount;private Snapshot(boolean e,int n){enabled=e;historyCount=n;}boolean same(Snapshot other){return other!=null&&enabled==other.enabled&&historyCount==other.historyCount;}}
 static Snapshot checked(SharedPreferences p)throws Exception{
  if(p==null)throw new IOException("QA preferences unavailable");boolean enabled=p.getBoolean(OPT,false);String text=p.getString(HISTORY,"[]");
  if(text==null||text.length()>4096)throw new IOException("QA history bound");JSONArray rows=new JSONArray(text);if(enabled||rows.length()!=0)throw new IOException("QA expected original default off and empty synthetic history");return new Snapshot(false,0);
 }
}
