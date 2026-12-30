package pl.localagent.ai;
import org.json.*;

public final class TestRecallDraft059 {
    private static int checked;
    private static JSONArray pair(String question)throws Exception{
        return new JSONArray().put(new JSONObject().put("role","user").put("content",question))
                .put(new JSONObject().put("role","assistant").put("content","Odpowiedź próbna."));
    }
    private static void test(JSONArray history,String expected){
        String original=history.toString();
        String actual=RecallDraft059.last(history);
        if(!original.equals(history.toString())||!(expected==null?actual==null:expected.equals(actual)))throw new AssertionError(checked);
        checked++;
    }
    public static void main(String[] args)throws Exception{
        test(new JSONArray(),null);
        for(String q:new String[]{"   ","","moje hasło do próby","a\u0000b","zapisz token API"})test(pair(q),null);
        for(String q:new String[]{"Co teraz?","Tekst 🐟\nDrugi wiersz!","Przelicz 540 l/h na l/min","A 240?"})test(pair(q),q);
        for(int i=0;i<2;++i){
            for(String k:new String[]{"content","role","context_reset"}){
                JSONArray history=pair("Wersja");
                history.getJSONObject(i).put(k,k.equals("context_reset")?Boolean.TRUE:JSONObject.NULL);
                test(history,null);
            }
        }
        StringBuilder text=new StringBuilder();
        for(int i=0;i<8000;++i)text.append("🐟");
        test(pair(text.toString()),text.toString());
        test(pair(text+"x"),null);
        JSONArray tail=pair("A 120?");
        test(tail.put(new JSONObject().put("role","assistant").put("content","Nowy stan")),null);
        test(tail.put(new JSONObject().put("role","user").put("content","Pytanie")),null);
        System.out.println("PASS last completed draft and read-only checks "+checked);
    }
}
