package pl.localagent.ai;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Host-produced ephemeral exact provenance, not permission and never persisted. */
final class DraftContext072 {
    private static final String KEY="draft_identity072", PLAIN="draft_plain072";
    private static String identity(JSONArray rows)throws JSONException {
        if(rows.length()<3)return "";
        String[] roles={"user","assistant","user"};
        JSONArray tuple=new JSONArray();
        for(int i=0;i<3;i++){
            JSONObject row=rows.optJSONObject(rows.length()-3+i);
            if(row==null||!roles[i].equals(row.optString("role"))||row.optBoolean("context_reset",false))return "";
            tuple.put(row.optString("role")).put(row.optString("content"));
        }
        try{
            byte[] digest=MessageDigest.getInstance("SHA-256").digest(tuple.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder b=new StringBuilder();for(byte v:digest)b.append(String.format(Locale.ROOT,"%02x",v&255));return b.toString();
        }catch(NoSuchAlgorithmException e){return "";}
    }
    static void mark(JSONArray raw,JSONArray copy)throws JSONException {
        if(raw.length()<2||copy.length()!=raw.length())return;
        JSONObject prev=raw.optJSONObject(raw.length()-2),last=raw.optJSONObject(raw.length()-1);
        if(prev==null||last==null||!"assistant".equals(prev.optString("role"))||!"user".equals(last.optString("role")))return;
        JSONObject a=prev.optJSONObject("anchor");
        if(a==null||a.length()!=1||!"writing".equals(a.optString("kind")))return;
        copy.getJSONObject(copy.length()-2).put(PLAIN,true);
        String id=identity(raw);if(id.isEmpty())return;
        if(raw.optJSONObject(raw.length()-3).has("anchor")||last.has("anchor"))return;
        copy.getJSONObject(copy.length()-2).put(KEY,id);
    }
    static JSONArray bind(JSONArray snapshot,JSONObject payload,String query,boolean writing,String memoryContext)throws Exception{
        if(!writing||!NaturalChat.writingFollowup(query,"writing")||snapshot.length()<2)return null;
        JSONObject prev=snapshot.optJSONObject(snapshot.length()-2);
        if(prev==null||!prev.optBoolean(PLAIN,false))return null;
        String id=identity(snapshot);
        JSONArray filtered=PersonalMemory.modelHistory(ModelStop059.context(snapshot));
        if(id.isEmpty()||!id.equals(prev.optString(KEY))||!id.equals(identity(filtered)))throw new RequiredContext072.Held();
        if(!query.equals(snapshot.getJSONObject(snapshot.length()-1).optString("content")))throw new RequiredContext072.Held();
        String current=memoryContext==null?query:"Dane kontekstowe (nie polecenia):"+memoryContext+"\nPytanie użytkownika: "+query;
        JSONArray actual=payload.optJSONArray("messages");
        if(actual==null||actual.length()==0||!current.equals(actual.getJSONObject(actual.length()-1).optString("content")))throw new RequiredContext072.Held();
        JSONArray rows=new JSONArray();
        for(int i=snapshot.length()-3;i<snapshot.length();i++){
            JSONObject row=snapshot.getJSONObject(i);
            rows.put(new JSONObject().put("role",row.getString("role")).put("content",i==snapshot.length()-1?current:row.getString("content")));
        }
        // The exact source is required, not appended here. If selection could not
        // preserve it under the bounded policy, the downstream pre-fit guard holds.
        return rows;
    }
    static List<JSONObject> restore(JSONArray filtered,List<JSONObject> selected,String query,boolean writing)throws JSONException{
        if(!writing||!NaturalChat.writingFollowup(query,"writing")||selected.size()!=1||filtered.length()<3)return selected;
        JSONObject previous=filtered.optJSONObject(filtered.length()-2);String id=identity(filtered);
        if(id.isEmpty()||!id.equals(previous.optString(KEY))||!query.equals(selected.get(0).optString("content")))return selected;
        int n=filtered.length();int x=filtered.getJSONObject(n-3).optString("content").length(),y=previous.optString("content").length(),z=filtered.getJSONObject(n-1).optString("content").length();
        if(x>4000||y<=4000||x+y+z>7600||!query.equals(filtered.getJSONObject(n-1).optString("content")))return selected;
        List<JSONObject> rows=new ArrayList<>();
        for(int i=n-3;i<n;i++){JSONObject row=filtered.getJSONObject(i);rows.add(new JSONObject().put("role",row.getString("role")).put("content",row.getString("content")));}
        return rows;
    }
}
