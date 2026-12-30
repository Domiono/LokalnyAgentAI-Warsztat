package pl.localagent.ai;
import org.json.*;
import java.io.IOException;
import java.util.*;

public final class TestContextWindow059 {
    private static int n;
    private static void ok(boolean v){n++;if(!v)throw new AssertionError("case "+n);}
    private static String repeat(String what,int count){return new String(new char[count]).replace("\0",what);}
    private static JSONObject row(String role,String text)throws Exception{
        return new JSONObject().put("role",role).put("content",text);
    }
    public static void main(String[] args)throws Exception{
        String last=repeat("E",2100)+" 🐟 KONIEC";
        JSONArray history=new JSONArray()
                .put(row("user",repeat("A",1600))).put(row("assistant",repeat("B",1100)))
                .put(row("user",repeat("C",1200))).put(row("assistant",repeat("D",500))).put(row("user",last));
        JSONArray messages=new JSONArray().put(row("system","Odpowiadaj po polsku."));
        for(int i=0;i<history.length();i++)messages.put(history.get(i));
        JSONObject body=new JSONObject().put("messages",messages).put("max_tokens",900).put("temperature",.65);
        JSONObject reviewed=ContextWindow059.fit(body,3072,b->{
            JSONArray rows=b.getJSONArray("messages");
            ok(last.equals(rows.getJSONObject(rows.length()-1).getString("content")));
            return rows.length()==6?3999:rows.length()==4?2930:1700;
        });
        ok(reviewed.getJSONArray("messages").length()==2);
        ok(reviewed.getInt("max_tokens")==900);
        ok(reviewed.getDouble("temperature")==.65);
        ok(body.getJSONArray("messages").length()==6);
        ok(ContextWindow059.fit(body,2048,b->1600).getInt("max_tokens")==400);
        ok(ContextWindow059.fit(body,2048,b->1900).getInt("max_tokens")==100);
        try{
            ContextWindow059.fit(body,2048,b->2500);
            throw new AssertionError("oversized message was sent");
        }catch(IOException expected){
            ok(expected.getMessage().equals(ContextWindow059.LIMIT_MESSAGE));
        }
        final int[] calls={0};
        try{
            ContextWindow059.fit(body,2048,b->{calls[0]++;throw new IOException();});
            throw new AssertionError("silent fallback on oversized input");
        }catch(IOException expected){
            ok(expected.getMessage().equals(ContextWindow059.COUNT_MESSAGE));
            ok(calls[0]==1);
        }
        messages.put(5,row("user","Teraz bardzo krótko."));
        JSONObject shortBody=ContextWindow059.fit(body,2048,b->{calls[0]++;throw new IOException();});
        ok(shortBody.getJSONArray("messages").length()==2);
        ok(calls[0]==2);
        ContextWindow059.fit(shortBody,2048,b->{throw new AssertionError("extra template request");});
        int count=ContextWindow059.tokens(body,(path,b)->{
            if(path.equals("/apply-template"))return new JSONObject().put("prompt","ABC");
            ok("/tokenize".equals(path));
            ok(b.getBoolean("add_special")&&b.getBoolean("parse_special"));
            ok(b.getString("content").equals("ABC"));
            return new JSONObject().put("tokens",new JSONArray().put(1).put(2).put(3));
        });
        ok(count==3);
        for(Object value:new Object[]{new JSONArray(),new JSONArray().put(false),new JSONArray().put("1"),"abc"}){
            try{
                ContextWindow059.tokens(body,(path,b)->path.equals("/apply-template")?new JSONObject().put("prompt","X"):new JSONObject().put("tokens",value));
                throw new AssertionError("accepted malformed token list");
            }catch(IOException expected){ok(true);}
        }
        for(boolean writing:new boolean[]{false,true}){
            String longText="Napisz opis "+repeat("dolina i góry, ",430)+"ZAKOŃCZ SŁOWEM RZEKA 🐟";
            JSONArray h=new JSONArray().put(row("user","Cześć")).put(row("assistant","Hej")).put(row("user",longText));
            JSONArray result=ChatProtocol.conversation(h,new JSONArray(),"Bob",writing).getJSONArray("messages");
            ok(result.getJSONObject(result.length()-1).getString("content").equals(longText));
            String edge=repeat("a",1399)+"🐟!";
            h=new JSONArray().put(row("user",edge)).put(row("assistant","Hej")).put(row("user","Teraz druga."));
            result=ChatProtocol.conversation(h,new JSONArray(),"Bob",writing).getJSONArray("messages");
            for(int i=0;i<result.length();i++){
                String content=result.getJSONObject(i).getString("content");
                ok(!Character.isHighSurrogate(content.charAt(content.length()-1)));
            }
        }
        System.out.println("PASS "+n+" context and tokenizer checks");
    }
}
