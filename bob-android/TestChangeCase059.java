package pl.localagent.ai;
import org.json.*;
import static pl.localagent.ai.ExampleMemory059.*;

public final class TestChangeCase059 {
    static final String SOURCE="def average(x, y):\r\n    return x + y / 2\r\n";
    static final String REPAIR=SOURCE.replace("x + y / 2","(x + y) / 2.0");
    static final String SAVE="Zapisz testy w math.py dla 8 i 2 wynik 9 oraz 4 i 6 wynik 5 oraz 0 i 2 wynik 1";
    static final String EDIT="Popraw wynik testu w math.py dla 8 i 2 z 9 na 5";
    static String project;
    static int checks;
    static void ok(boolean v){checks++;if(!v)throw new AssertionError(checks);}
    static Result answer(String data,String q,String source)throws Exception{
        Request r=request(q);
        return apply(data,project,r,r.path,source);
    }
    static int mask(String data,String path)throws Exception{
        return checked(data).getJSONArray(digest(project+"\n"+path)).getInt(2);
    }
    public static void main(String[] args)throws Exception{
        project=digest("qa");
        Result before=answer("{}",SAVE,SOURCE);
        ok(before.passed==2&&before.count==3&&mask(before.updated,"math.py")==5);
        Request draft=request("Powtórz testy poprawki");
        Result trial=compare(before.updated,project,draft,"math.py",SOURCE,REPAIR);
        ok(trial.updated==null&&trial.answer.contains("Plik 2/3, poprawka 2/3. Naprawione próby: 1. Utracone: 1."));
        ok(trial.answer.contains("psuje próby nr 1."));
        Result after=answer(before.updated,EDIT,SOURCE);
        ok(after.answer.contains("Poprawiłem wynik jednego testu w math.py. Zaliczone 1/3."));
        ok(mask(after.updated,"math.py")==4);
        trial=compare(after.updated,project,draft,"math.py",SOURCE,REPAIR);
        ok(trial.answer.contains("Plik 1/3, poprawka 3/3. Naprawione próby: 2. Utracone: 0."));
        ok(trial.updated==null&&!trial.answer.contains("Uwaga!"));
        Result view=answer(after.updated,"Pokaż testy w math.py",null);
        ok(view.answer.contains("8 i 2 → 5 (niepotwierdzony)"));
        ok(view.answer.contains("0 i 2 → 1 (wcześniej zaliczony)"));
        ok(answer("{}",EDIT,SOURCE).answer.equals(MISSING));
        ok(answer("[]",EDIT,SOURCE).answer.equals(CORRUPT));
        ok(answer(before.updated,EDIT,SOURCE.replace("average","ratio")).answer.equals(CHANGED));
        ok(answer(before.updated,EDIT.replace("na 5","na 9"),SOURCE).answer.equals(UNCHANGED));
        for(String q:new String[]{EDIT.replace("z 9","z 8"),EDIT.replace("8 i 2","2 i 8"),EDIT.replace("8 i 2","8")}){
            Result r=answer(before.updated,q,SOURCE);
            ok(r.answer.equals(MISMATCH)&&r.updated==null);
        }
        for(String q:new String[]{EDIT+" i inne",EDIT.replace("math.py","../math.py"),EDIT.replace("math.py","private_key.py"),
                  EDIT.replace("z 9",""),EDIT.replace("na 5","na 0.0000001"),EDIT+" oraz 4 i 6 z 5 na 7"}){
            ok(request(q).mode.equals("change_help"));
        }
        String fun="def same(x):\n    return x";
        String raw=answer("{}","Zapisz testy w case.py dla -1,5 wynik -2,5",fun).updated;
        Result one=answer(raw,"Proszę zmień wynik testu w pliku case.py dla -1,5 z -2,5 na -1,5.",fun);
        ok(one.answer.contains("Zaliczone 1/1")&&mask(one.updated,"case.py")==1);
        for(String path:new String[]{"cost.py","sum.gd"}){
            String body=path.endsWith("py")?"def f(a,b):\n    return a + b":
                "extends RefCounted\nfunc f(a: int,b: int) -> int:\n    return a + b";
            double[][] rows=new double[12][];
            for(int i=0;i<12;i++)rows[i]=new double[]{i,1,i+1};
            String full=apply("{}",project,new Request("save",path,rows),path,body).updated;
            for(int i=0;i<12;i++){
                String q="Popraw wynik testu w "+path+" dla "+i+" i 1 z "+(i+1)+" na 999";
                Result row=answer(full,q,body);
                ok(row.answer.contains("Zaliczone 11/12"));
                ok(mask(row.updated,path)==(4095^(1<<i)));
            }
            String report=compare(full,project,draft,path,body,body.replace("a + b","a - b")).answer;
            ok(report.contains("Utracone: 12."));
            ok(report.contains("nr 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12."));
            ok(compare(full,project,draft,path,"",body).answer.contains("Nie mogę porównać"));
        }
        System.out.println("PASS checked corrections and per-example patch effects "+checks);
    }
}
