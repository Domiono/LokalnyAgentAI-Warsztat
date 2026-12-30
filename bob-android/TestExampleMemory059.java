package pl.localagent.ai;
import java.io.IOException;
import org.json.*;
import java.util.*;

public class TestExampleMemory059 {
    static final String BAD="def average(x, y):\r\n    return x + y / 2\r\n";
    static final String GOOD=BAD.replace("x + y / 2","(x + y) / 2.0");
    static final String SAVE="Zapamiętaj testy funkcji w math.py dla 8 i 2 wynik 5 oraz 4 i 6 wynik 5";
    static final String SHOW="Pokaż zapisane testy dla math.py";
    static final String RUN="Powtórz testy funkcji w pliku math.py";
    static final String DROP="Usuń testy w math.py";
    static final String DRAFT="Powtórz testy poprawki";
    static String project,raw="{}";
    static int checks=0;
    static void ok(boolean b){if(!b)throw new AssertionError("case "+checks);checks++;}
    static String answer(String text,String source)throws Exception{
        ExampleMemory059.Request req=ExampleMemory059.request(text);
        if("help".equals(req.mode))return ExampleMemory059.HELP;
        ExampleMemory059.Result r=ExampleMemory059.apply(raw,project,req,"math.py",source);
        if(r.updated!=null)raw=r.updated;
        return r.answer;
    }
    public static void main(String[] args)throws Exception{
        project=ExampleMemory059.digest("first");
        ok(answer(SAVE,BAD).contains("Zaliczone 0/2"));
        String saved=raw;
        ok(!raw.contains("average")&&!raw.contains("math")&&!raw.contains("first"));
        ok(answer(SHOW,null).contains("8 i 2 → 5 (niepotwierdzony)"));
        project=ExampleMemory059.digest("second");
        ok(answer(SHOW,null).equals(ExampleMemory059.MISSING));
        ok(answer(RUN,GOOD).equals(ExampleMemory059.MISSING));
        ok(answer(DROP,null).equals(ExampleMemory059.MISSING));
        project=ExampleMemory059.digest("first");
        ok(answer(DRAFT,GOOD).contains("Propozycja math.py. Zaliczone 2/2."));
        ok(saved.equals(raw));
        ok(answer(RUN,BAD).contains("0/2"));
        ok(answer(SAVE,BAD).contains("0/2"));
        ok(answer("Zapisz testy w math.py dla 9 i 1 wynik 5 oraz 8 i 2 wynik 9",BAD).equals(ExampleMemory059.CONFLICT));
        ok(saved.equals(raw));
        ok(answer(RUN,GOOD).contains("Zaliczone 2/2"));
        ok(answer(SHOW,null).contains("wcześniej zaliczony"));
        ok(answer(RUN,BAD).contains("Wcześniej działały, teraz zawodzą: 2"));
        ok(answer(RUN,BAD.replace("average","avg")).equals(ExampleMemory059.CHANGED));
        ok(answer(DROP,null).equals(ExampleMemory059.DELETED));
        ok(raw.equals("{}"));
        String before="def ratio(a,b):\n return a / b\n";
        String check="Zapamietaj testy funkcji w math.py dla 4 i 0 wynik -1 oraz 8 i 2 wynik 4";
        String note=answer(check,before);
        ok(note.contains("1/2")&&note.contains("dzielenie przez zero"));
        ok(answer(RUN,before.replace("a / b","-1 if b == 0 else a / b")).contains("2/2"));
        try{
            answer(check,before.replace("a / b","a / b + unknown"));
            throw new AssertionError("unknown variable skipped");
        }catch(IOException expected){checks++;}
        ok(answer(DROP,null).equals(ExampleMemory059.DELETED));
        String number="Zapamietaj testy w math.py dla -0,000001 wynik -0,000002 oraz 0,25 wynik 0,50";
        ok(answer(number,"def scale(v):\n return v * 2\n").contains("2/2"));
        ok(raw.contains("-0.000001")&&raw.contains("0.25")&&!raw.contains("0.50"));
        ok(answer(DROP,null).equals(ExampleMemory059.DELETED));
        for(String bad:new String[]{"Zapisz testy w x/../math.py dla 3 wynik 4","Zapisz testy w math.py dla 3 wynik 4 i usun cos",
                "Zapisz testy w math.py dla 8 i 2 wynik 5\ncofnij plik"})
            ok(answer(bad,BAD).equals(ExampleMemory059.HELP));
        for(String invalid:new String[]{"[]","{\"x\":0}","{\"x\":1,\"x\":2}","{","{ }","abc",
                "{\""+project+"\":[\""+project+"\",[[\"2\",\"4\"]],true]}",
                "{\""+project+"\":[\""+project+"\",[[\"2\",\"4\"]],2]}",
                "{\""+project+"\":[\""+project+"\",[[\"2\",\"4\"],[\"2\",\"4\"]],0]}",
                "{\""+project+"\":[\""+project+"\",[[\"1e3\",\"4\"]],0]}"}){
            raw=invalid;
            ok(answer(DROP,null).equals(ExampleMemory059.CORRUPT));
        }
        raw="{}";
        double[][] rows=new double[12][3];
        for(int i=0;i<12;i++)rows[i]=new double[]{i,2,4};
        for(int i=0;i<24;i++){
            String path="f"+i+".py";
            ExampleMemory059.Request req=new ExampleMemory059.Request("save",path,rows);
            ExampleMemory059.Result r=ExampleMemory059.apply(raw,project,req,path,BAD);
            ok(r.answer.contains("/12.")&&r.updated!=null);
            raw=r.updated;
        }
        ok(new JSONObject(raw).length()==24);
        ok(answer(SAVE,BAD).equals(ExampleMemory059.CAPACITY));
        String q="Zapisz testy w f1.py dla 15 i 2 wynik 6";
        ok(ExampleMemory059.apply(raw,project,ExampleMemory059.request(q),"f1.py",BAD).answer.equals(ExampleMemory059.CAPACITY));
        System.out.println("PASS example memory checks "+checks);
    }
}
