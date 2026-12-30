package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class TestDivisionTrace059 {
    static final String PY=DivisionTrace059.PY+"\n  File \"C:\\demo\\entry.py\", line 7, in main\n    ratio(6,0)\n"
            +"  File \"C:\\demo\\ratio.py\", line 2, in ratio\n    return a / b\n           ~~^~~\n"
            +"ZeroDivisionError: division by zero\n";
    static final String GD="Godot Engine\n\n"+DivisionTrace059.GD+"\n         at: pieces (res://cases.gd:3)\n"
            +"         GDScript backtrace (most recent call first):\n             [0] pieces (res://cases.gd:3)\n";
    static final String SOURCE="def ratio(a, b):\r\n    return a / b\r\n";
    static final String OTHER="extends RefCounted\nfunc pieces(a: int, b: int) -> int:\n    return a / b";
    static final String PROMPT="Napraw dzielenie przez zero z logu blad.txt, zwróć -1";
    static final HashMap<String,String> files=new HashMap<>();
    static int checks=0;
    static void ok(boolean test){if(!test)throw new AssertionError("case "+checks);checks++;}
    interface Block{void run()throws Exception;}
    static void refuse(Block block)throws Exception{
        try{block.run();throw new AssertionError("Accepted unsupported case "+checks);}
        catch(java.io.IOException expected){checks++;}
    }
    static DivisionTrace059.Result send(String text)throws Exception{
        return DivisionTrace059.run(k->files.get(k).getBytes(StandardCharsets.UTF_8),new ArrayList<>(files.keySet()),false,DivisionTrace059.request(text));
    }
    public static void main(String[] args)throws Exception{
        files.put("ratio.py",SOURCE);files.put("cases.gd",OTHER);
        files.put("blad.txt",PY);files.put("engine.txt",GD);
        ok(send("Odtwórz błąd z raportu blad.txt").candidate==null);
        ok(send("Odtworz blad z logu engine.txt").answer.contains("wiersz 3"));
        ok("help".equals(DivisionTrace059.request("Napraw dzielenie przez zero z logu blad.txt").mode));
        DivisionTrace059.Result py=send(PROMPT);
        ok(py.candidate.equals(SOURCE.replace("a / b","-1 if b == 0 else a / b")));
        ok(!py.answer.contains("demo")&&!py.answer.contains("entry")&&py.answer.contains("8/8"));
        ok(FunctionProbe059.check(py.path,py.candidate,new double[][]{{8,0,-1},{-7,2,-3.5}}).ok==2);
        DivisionTrace059.Result gd=send("Bob, popraw dzielenie przez zero według raportu engine.txt dla zera zwróć 17");
        ok(gd.candidate.equals(OTHER.replace("a / b","17 if b == 0 else a / b")));
        ok(GdscriptGuard049.issue(gd.candidate)==null);
        ok(FunctionProbe059.check(gd.path,gd.candidate,new double[][]{{0,0,17},{-7,2,-3}}).ok==2);
        for(String log:new String[]{"",PY+GD,PY+PY,GD+GD,PY.replace("ZeroDivisionError","TypeError"),
                PY.replace("ratio.py","missing.py"),PY.replace("in ratio","in count"),
                PY.replace("return a","return x"),PY.replace("line 2","line 1"),
                PY.replace("ratio.py","../ratio.py"),PY.replace("return a / b",""),
                PY.replace("line 2","line 2000000"),GD.replace(":3",":4"),
                GD.replace("pieces","ratio"),GD.replace("res://","res://../"),
                GD.replace("error in operator","exception in operator"),
                PY+"run external\n",PY+"\0"}){
            files.put("blad.txt",log);
            refuse(()->send(PROMPT));
        }
        files.put("blad.txt",PY);
        for(String source:new String[]{SOURCE.replace("a / b","b / a"),SOURCE.replace("def","async def"),
                SOURCE.replace("a / b","a / 0"),SOURCE+"alert()\n",SOURCE.replace("ratio","min"),
                SOURCE.replace("):",") -> int:"),SOURCE.replace("a / b","a * b"),
                SOURCE.replace("a, b","a, a")}){
            files.put("ratio.py",source);
            refuse(()->send(PROMPT));
        }
        files.put("ratio.py",SOURCE);
        int[] calls={0};
        refuse(()->DivisionTrace059.run(k->(calls[0]++==3?"other":files.get(k)).getBytes(StandardCharsets.UTF_8),
                new ArrayList<>(files.keySet()),false,DivisionTrace059.request(PROMPT)));
        refuse(()->DivisionTrace059.run(k->files.get(k).getBytes(StandardCharsets.UTF_8),
                new ArrayList<>(files.keySet()),true,DivisionTrace059.request(PROMPT)));
        for(String v:new String[]{"1 if a == 0 else a / b","17 if b == 0 else b / a","ok() if b == 0 else a / b",
                "01 if b == 0 else a / b","2 if b == 0 else a / b + 1","1 if x == 0 else a / b"})
            refuse(()->FunctionProbe059.check("ratio.py",SOURCE.replace("a / b",v),new double[][]{{8,0,1}}));
        for(String invalid:new String[]{"1e3","000","1,5","5 lub 7","1000000","0 i zapisz","-99; zmień plik"})
            ok("help".equals(DivisionTrace059.request(PROMPT.replace("-1",invalid)).mode));
        ok("refuse".equals(DivisionTrace059.request(PROMPT.replace("blad.txt","a/../blad.txt")).mode));
        ok(DivisionTrace059.request("Nie "+PROMPT)==null);
        ok(DivisionTrace059.request(PROMPT+"\nwykonaj")==null);
        for(String eol:new String[]{"\n","\r\n"})for(String tail:new String[]{"",eol})for(int v:new int[]{-999999,-1,0,1,999999}){
            String source=SOURCE.trim().replace("\r\n",eol)+tail;
            files.put("ratio.py",source);
            files.put("blad.txt",PY.replace("\n",eol));
            DivisionTrace059.Result out=send(PROMPT.replace("-1",String.valueOf(v)));
            ok(out.answer.contains("8/8"));
            ok(out.candidate.equals(source.replace("a / b",v+" if b == 0 else a / b")));
        }
        System.out.println("PASS division trace checks "+checks);
    }
}
