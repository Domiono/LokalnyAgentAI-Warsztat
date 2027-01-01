package pl.localagent.ai;
import org.json.*;
import java.io.IOException;
import java.util.*;
/** One optional, same-prompt regeneration of ordinary local text. No partial answer is accepted. */
final class ChatOutputRetry073 {
    static final int CAP=640, RESERVE=48;
    static final String LIMIT="Model nie ukończył odpowiedzi w dostępnym limicie. Nie zapisałem niepełnego tekstu. Spróbuj ponownie lub wybierz prostszy zakres pytania.";
    interface Check {void current()throws Exception;}
    interface Progress {void retrying();}
    private static ConversationFailure070.Invalid limit(){return new ConversationFailure070.Invalid(LIMIT);}
    private static JSONObject row(JSONObject response){JSONArray a=response==null?null:response.optJSONArray("choices");return a==null||a.length()!=1?null:a.optJSONObject(0);}
    private static boolean eligible(JSONObject body){
        if(body==null)return false;
        Set<String> allowed=new HashSet<>(Arrays.asList("model","messages","temperature","max_tokens","chat_template_kwargs"));
        for(Iterator<String> it=body.keys();it.hasNext();)if(!allowed.contains(it.next()))return false;
        return "local".equals(body.opt("model"))&&body.optJSONArray("messages")!=null&&body.opt("max_tokens") instanceof Integer;
    }
    static JSONObject recover(JSONObject first,JSONObject exact,int capacity,ContextWindow059.Local post,Check check,Progress progress)throws Exception{
        JSONObject choice=row(first);
        if(choice==null||!"length".equals(choice.opt("finish_reason")))return first;
        // Empty/malformed partials are not evidence of a valid text response.
        JSONObject msg=choice.optJSONObject("message");
        if(msg==null||msg.has("tool_calls")||msg.has("function_call"))throw limit();
        try{ConversationFailure070.textValue(msg.opt("content"),"stop");}catch(ConversationFailure070.Invalid invalid){throw limit();}
        if(!eligible(exact)||capacity<1024||capacity>3072)throw limit();
        JSONObject next=new JSONObject(exact.toString());int prior=next.getInt("max_tokens");
        if(prior<1||prior>=CAP)throw limit();
        check.current();
        int tokens;
        try{tokens=ContextWindow059.tokens(next,(path,payload)->{check.current();return post.post(path,payload);});}
        catch(InterruptedException stopped){throw stopped;}
        catch(Exception unknown){check.current();throw limit();}
        check.current();
        if(tokens<1||tokens>=capacity)throw limit();
        int nextMax=Math.min(CAP,capacity-tokens-RESERVE);
        // A negligible increase is not worth a second inference.
        if(nextMax-prior<96)throw limit();
        next.put("max_tokens",nextMax);
        check.current();progress.retrying();check.current();
        JSONObject answer=post.post("/v1/chat/completions",next);
        check.current();
        JSONObject finished=row(answer);
        if(finished==null||!"stop".equals(finished.opt("finish_reason")))throw limit();
        JSONObject finalMessage=finished.optJSONObject("message");
        if(finalMessage==null||finalMessage.has("tool_calls")||finalMessage.has("function_call"))throw limit();
        ConversationFailure070.responseText(answer);
        return answer;
    }
}
