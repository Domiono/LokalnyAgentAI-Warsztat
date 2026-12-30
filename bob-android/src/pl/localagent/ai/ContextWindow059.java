package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/** Keep whole turns and reserve output tokens. Never silently shorten the latest user request. */
final class ContextWindow059 {
    static final String LIMIT_MESSAGE="Ta wiadomość z instrukcjami przekracza okno lokalnego modelu. Podziel tekst na części. Nie wysłałem uciętego polecenia.";
    static final String COUNT_MESSAGE="Nie udało mi się sprawdzić długości rozmowy w lokalnym silniku. Skróć tekst albo ponownie uruchom model. Nie wysłałem uciętego polecenia.";
    interface Counter {int tokens(JSONObject request)throws Exception;}
    interface Local {JSONObject post(String path,JSONObject request)throws Exception;}

    static int tokens(JSONObject body,Local local)throws Exception {
        JSONObject template=local.post("/apply-template",body);
        Object prompt=template.opt("prompt");
        if(!(prompt instanceof String)||((String)prompt).isEmpty())throw new IOException(COUNT_MESSAGE);
        JSONObject request=new JSONObject().put("content",prompt).put("parse_special",true).put("add_special",true);
        JSONArray result=local.post("/tokenize",request).optJSONArray("tokens");
        if(result==null||result.length()<1)throw new IOException(COUNT_MESSAGE);
        for(int i=0;i<result.length();i++)if(!(result.opt(i) instanceof Integer||result.opt(i) instanceof Long))throw new IOException(COUNT_MESSAGE);
        return result.length();
    }

    static JSONObject fit(JSONObject body,int capacity,Counter counter)throws Exception {
        JSONArray rows=body.getJSONArray("messages");
        if(rows.length()==0||capacity<1024||capacity>32768)throw new IOException(LIMIT_MESSAGE);
        JSONObject last=rows.getJSONObject(rows.length()-1);
        if(!"user".equals(last.optString("role"))||last.optString("content").isEmpty())throw new IOException(LIMIT_MESSAGE);
        boolean system="system".equals(rows.getJSONObject(0).optString("role"));
        int desired=Math.min(body.getInt("max_tokens"),capacity-160);
        final int reserve=48;
        boolean failed=false;
        for(int start=0;start<rows.length();start++){
            if(!"user".equals(rows.getJSONObject(start).optString("role")))continue;
            JSONArray chosen=new JSONArray();
            if(system)chosen.put(rows.getJSONObject(0));
            for(int i=start;i<rows.length();i++)chosen.put(rows.getJSONObject(i));
            int bound=160;
            for(int i=0;i<chosen.length();i++)
                bound+=chosen.getJSONObject(i).getString("content").getBytes(StandardCharsets.UTF_8).length+48;
            JSONObject request=new JSONObject(body.toString()).put("messages",chosen);
            if(bound+desired+reserve<=capacity)return request;
            int n=bound;
            if(!failed){
                try{
                    n=counter.tokens(request);
                    if(n<1||n>1_000_000)throw new IOException(COUNT_MESSAGE);
                }catch(InterruptedException interrupted){
                    Thread.currentThread().interrupt();
                    throw interrupted;
                }catch(Exception e){
                    failed=true;
                    n=bound;
                }
            }
            int room=capacity-n-reserve;
            if(room>=desired)return request;
            if(room>=Math.min(desired,256)||(start==rows.length()-1&&room>=Math.min(desired,96)))
                return request.put("max_tokens",room);
        }
        throw new IOException(failed?COUNT_MESSAGE:LIMIT_MESSAGE);
    }
}
