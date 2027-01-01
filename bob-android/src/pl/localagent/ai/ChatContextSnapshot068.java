package pl.localagent.ai;
import org.json.*;
/** Worker context snapshot, immutable strings and only fields actually read by
 * ModelStop059.context / PersonalMemory.modelHistory / ChatProtocol.conversation.
 * Full visible and persisted rows remain untouched. */
final class ChatContextSnapshot068 {
 static JSONArray take(JSONArray history)throws JSONException{
  JSONArray copy=new JSONArray();
  for(int i=0;i<history.length();i++){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;
   JSONObject next=new JSONObject().put("role",row.optString("role")).put("content",row.optString("content"));
   if(row.optBoolean("context_reset",false))next.put("context_reset",true);
   JSONObject anchor=row.optJSONObject("anchor");
   if(anchor!=null)next.put("anchor",new JSONObject().put("kind",anchor.optString("kind")));
   copy.put(next);
  }
  DraftContext072.mark(history,copy);
  return copy;
 }
}
