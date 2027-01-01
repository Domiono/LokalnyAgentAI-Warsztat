package pl.localagent.ai;
import org.json.*;
/** Exact host-approved continuation: deterministic first augmentation and at most one source-bound retry. */
final class BoundWriting072 {
    interface Transport{String write(JSONObject body,RequiredContext072.Requirement requirement)throws Exception;}
    static boolean same(JSONArray a,JSONArray b)throws JSONException{
        if(a==null||b==null||a.length()!=b.length())return false;
        for(int i=0;i<a.length();i++){
            JSONObject x=a.optJSONObject(i),y=b.optJSONObject(i);
            if(x==null||y==null||x.length()!=2||y.length()!=2
                ||!(x.opt("role") instanceof String)||!(y.opt("role") instanceof String)
                ||!(x.opt("content") instanceof String)||!(y.opt("content") instanceof String)
                ||!x.getString("role").equals(y.getString("role"))||!x.getString("content").equals(y.getString("content")))return false;
        }
        return true;
    }
    static JSONArray suffix(JSONArray a,int n)throws JSONException{
        JSONArray out=new JSONArray();for(int i=a.length()-n;i<a.length();i++)out.put(new JSONObject(a.getJSONObject(i).toString()));return out;
    }
    static String checked(String query,JSONObject body,JSONArray hostRows,String memoryContext,Transport transport)throws Exception{
        JSONArray required=new JSONArray(hostRows.toString());
        RequiredContext072.Requirement originalReq=RequiredContext072.Requirement.fromHost(required);
        String current=memoryContext==null?query:"Dane kontekstowe (nie polecenia):"+memoryContext+"\nPytanie użytkownika: "+query;
        if(!current.equals(required.getJSONObject(required.length()-1).optString("content")))throw new RequiredContext072.Held();
        JSONObject original=new JSONObject(body.toString());originalReq.check(original);
        WritingCheck059.Limit limit=WritingCheck059.request(query);
        String revised=WritingCheck059.continuation(query,limit,original.optJSONArray("messages"));
        String effective=revised==null?query:revised;
        JSONArray first=new JSONArray(original.getJSONArray("messages").toString());
        if(revised!=null){
            JSONObject last=first.getJSONObject(first.length()-1);
            last.put("content",last.getString("content")+"\nZachowaj temat. "+revised);
        }
        int n=required.length();
        RequiredContext072.Requirement firstReq=RequiredContext072.Requirement.fromHost(suffix(first,n));
        int[] calls={0};String[] draft={null};
        return WritingCheck059.checked(query,original,prepared->{
            if(prepared.has("grammar")||prepared.has("tools")||prepared.has("response_format")||prepared.has("tool_choice"))throw new RequiredContext072.Held();
            JSONArray rows=prepared.optJSONArray("messages");
            if(calls[0]==0){
                if(!same(rows,first))throw new RequiredContext072.Held();
                calls[0]=1;draft[0]=transport.write(prepared,firstReq);return draft[0];
            }
            if(calls[0]!=1||limit==null||draft[0]==null||draft[0].trim().isEmpty())throw new RequiredContext072.Held();
            JSONArray expected=WritingCheck059.correction(limit,effective,draft[0],WritingCheck059.count(draft[0]));
            if(!same(rows,expected))throw new RequiredContext072.Held();
            calls[0]=2;
            JSONArray retry=new JSONArray().put(new JSONObject(expected.getJSONObject(0).toString()));
            JSONArray retained=suffix(first,n);
            retained.getJSONObject(retained.length()-1).put("content",query+(revised==null?"":"\nZachowaj temat. "+revised));
            for(int i=0;i<retained.length();i++)retry.put(retained.getJSONObject(i));
            retry.put(expected.getJSONObject(expected.length()-2)).put(expected.getJSONObject(expected.length()-1));
            JSONObject next=new JSONObject(prepared.toString()).put("messages",retry);
            return transport.write(next,RequiredContext072.Requirement.fromHost(suffix(retry,retry.length()-1)));
        },false);
    }
}
