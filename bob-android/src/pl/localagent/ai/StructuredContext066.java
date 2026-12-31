package pl.localagent.ai;
import java.io.IOException;
import org.json.JSONObject;
import org.json.JSONArray;

/** Do not crop structured code/data to make a local slot fit. */
final class StructuredContext066{
    static final String LIMIT="Pełne dane zadania i miejsce na odpowiedź nie mieszczą się w oknie modelu. Podziel pracę na mniejsze pliki lub etapy. Nie wysłałem uciętego kodu.";
    static final String COUNT="Nie potwierdziłem długości danych w lokalnym silniku. Spróbuj ponownie lub wybierz mniejszy zakres. Nie wysłałem uciętego kodu.";
    static final String INCOMPLETE="Lokalny model nie potwierdził zakończenia pełnej odpowiedzi. Nie przyjmuję niepełnego wyniku. Spróbuj mniejszego zakresu.";
    static final int RESERVE=48;
    static boolean requested(JSONObject body){return body!=null&&(body.has("response_format")||body.has("tools")||body.has("tool_choice"));}
    static void prepare(JSONObject body,int capacity,ContextWindow059.Counter counter)throws Exception{
        Object out=body.opt("max_tokens");if(!(out instanceof Integer)||((Integer)out)<=0||((long)(Integer)out)+RESERVE>=capacity)throw new IOException(LIMIT);
        int n;
        try{n=counter.tokens(body);}
        catch(InterruptedException e){Thread.currentThread().interrupt();throw e;}
        catch(Exception e){throw new IOException(COUNT,e);}
        if(n<1||n>1000000)throw new IOException(COUNT);
        if((long)n+(Integer)out+RESERVE>capacity)throw new IOException(LIMIT);
    }
    static JSONObject verify(JSONObject response)throws IOException{
        JSONArray choices=response.optJSONArray("choices");
        JSONObject choice=choices==null||choices.length()!=1?null:choices.optJSONObject(0);
        String finish=choice==null?"":choice.optString("finish_reason");
        if(!"stop".equals(finish)&&!"tool_calls".equals(finish))throw new IOException(INCOMPLETE);
        return response;
    }
}
