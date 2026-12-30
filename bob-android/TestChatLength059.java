package pl.localagent.ai;
import org.json.*;
import java.io.IOException;

public class TestChatLength059 {
    static int checks;
    static void verify(boolean b) {
        if(!b)throw new AssertionError("case "+checks);
        checks++;
    }
    public static void main(String[] args)throws Exception{
        StringBuilder text=new StringBuilder();
        for(int i=1;i<=8001;i++){
            text.append(i%2==0?"🐟":"Ś");
            if(i%250==0||i==7199||i==7200||i>=7999){
                String sample=text.toString();
                String label=ChatProtocol.budgetLabel(" "+sample+" ");
                verify(i<7200?label.isEmpty():label.startsWith(i+" / 8000"));
                if(i<=8000){
                    ChatProtocol.validateText(sample);
                    verify(sample.equals(ChatProtocol.boundedMessage(sample)));
                }else{
                    verify(label.endsWith("Skróć tekst o 1"));
                    try{ChatProtocol.validateText(sample);throw new AssertionError("oversized");}
                    catch(IOException ok){checks++;}
                }
            }
        }
        String v=text.toString();
        JSONArray state=ChatProtocol.append(new JSONArray(),"assistant",v);
        String result=new JSONArray(state.toString()).getJSONObject(0).getString("content");
        verify(result.codePointCount(0,result.length())==8000);
        verify(result.endsWith("🐟"));
        verify(result.equals(v.substring(0,v.length()-1)));
        System.out.println("PASS message length and Unicode "+checks);
    }
}
