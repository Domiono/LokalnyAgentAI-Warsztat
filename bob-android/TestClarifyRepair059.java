package pl.localagent.ai;
import java.util.*;
import org.json.JSONObject;

public class TestClarifyRepair059 {
    static final String P=new String(new char[64]).replace('\0','a');
    static final String SRC="def price(x,y):\r\n    return x + x + y\r\n";
    static final String GDS="extends RefCounted\nfunc price(x: int,y: int) -> int:\n    return x + x + y";
    static final String REPLY="Zapisz wynik 7 i dopasuj wzór";
    static int checks=0;
    static void check(boolean ok){if(!ok)throw new AssertionError(checks);checks++;}
    static void both(String path,String src)throws Exception{
        double[][] rows={{1,0,1},{1,1,2},{3,3,12}};
        ExampleMemory059.Request req=new ExampleMemory059.Request("save",path,rows);
        String raw=ExampleMemory059.apply("{}",P,req,path,src).updated;
        ExampleRepair059.Result result=ExampleRepair059.plan(raw,P,path,src);
        check(result.proposal==null);
        check(result.answer.contains("Jaki powinien być wynik dla 2 i 3?")&&!result.answer.contains("wynik 7"));
        check(result.extra[0]==2&&result.extra[1]==3);
        JSONObject anchor=new JSONObject().put("scope",ExampleRepair059.SCOPE).put("kind","project_read")
                .put("path",path).put("project",P).put("source",ExampleMemory059.digest(src))
                .put("tests",ExampleMemory059.digest(raw));
        check(ExampleRepair059.complete(null,P,path,src,raw,7)==null);
        check(ExampleRepair059.complete(anchor,P,path,src+"\n",raw,7)==null);
        check(ExampleRepair059.complete(anchor,P,"other.py",src,raw,7)==null);
        check(ExampleRepair059.complete(anchor,P,path,src,"{}",7)==null);
        check(ExampleRepair059.complete(anchor,P.replace('a','b'),path,src,raw,7)==null);
        for(int want:new int[]{7,8,900}){
            String value=ExampleRepair059.complete(anchor,P,path,src,raw,want);
            check(value!=null&&!value.equals(raw));
            ExampleRepair059.Result verified=ExampleRepair059.plan(value,P,path,src);
            if(want==900){
                check(verified.proposal==null&&verified.answer.equals(ExampleRepair059.NONE));
                continue;
            }
            check(verified.proposal.equals(src.replace("x + x + y",want==7?"x * x + y":"x + x * y")));
            check(verified.answer.contains("po zmianie 4/4"));
            check(ExampleRepair059.complete(anchor,P,path,src,value,7)==null);
        }
    }
    public static void main(String[] args)throws Exception{
        for(String q:new String[]{"Nie "+REPLY,REPLY+" i uruchom",REPLY.replace("7","x"),REPLY.replace("7","123456789"),"wynik 7"})
            check(ExampleRepair059.answerRequest(q)==null);
        check(ExampleRepair059.answerRequest("Zapisz wynik -0,25 i dopasuj wzor.")==-.25);
        check(ExampleRepair059.answerRequest(REPLY.replace("7","0"))==0);
        both("price.py",SRC);
        both("price.gd",GDS);
        check(ExampleRepair059.distinguish("a.py",Collections.nCopies(9,SRC),new double[0][]).extra==null);
        check(ExampleRepair059.distinguish("a.py",Collections.nCopies(2,SRC),new double[12][3]).extra==null);
        System.out.println("PASS ambiguous examples resolved by explicit expected values "+checks);
    }
}
