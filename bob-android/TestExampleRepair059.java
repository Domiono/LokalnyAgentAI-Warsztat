package pl.localagent.ai;

import java.io.IOException;
import static pl.localagent.ai.ExampleRepair059.*;

public final class TestExampleRepair059 {
    static int checks;
    static final String PROJECT="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
    static final String COST="# test\r\ndef fee(x,y):\r\n    return x + y + 7 \t\r\n";
    static final double[][] SAMPLES={{2,3,13},{4,5,27},{0,4,7}};
    static void ok(boolean v){checks++;if(!v)throw new AssertionError("case "+checks);}
    static String saved(String file,String source,double[][] rows)throws Exception{
        return ExampleMemory059.apply("{}",PROJECT,new ExampleMemory059.Request("save",file,rows),file,source).updated;
    }
    static Result fit(String file,String source,double[][] rows)throws Exception{
        return plan(saved(file,source,rows),PROJECT,file,source);
    }
    public static void main(String[] args)throws Exception{
        String ask="Dopasuj wzór w cost.py do zapisanych testów";
        ok(request(ask).equals("cost.py"));
        ok(request("Proszę popraw funkcję w pliku cost.py według zapamiętanych przykładów.").equals("cost.py"));
        ok(request("Nie "+ask)==null);
        ok(request(ask+" i zapisz")==null);
        for(String path:new String[]{"../secret.py","a//b.py",".a.py","key/token.py","raport.txt","/tmp/x.py"})
            ok(request(ask.replace("cost.py",path)).isEmpty());
        String raw=saved("cost.py",COST,SAMPLES);
        Result win=plan(raw,PROJECT,"cost.py",COST);
        ok(win.proposal.equals(COST.replace("x + y","x * y")));
        ok(win.answer.contains("Przed zmianą 0/3, po zmianie 3/3."));
        ok(plan(raw,PROJECT,"cost.py",win.proposal).answer.equals(OK));
        ok(plan(raw,PROJECT,"cost.py",COST.replace("fee","different")).answer.equals(ExampleMemory059.CHANGED));
        ok(plan(raw,PROJECT,"other.py",COST).answer.equals(ExampleMemory059.MISSING));
        ok(plan("{",PROJECT,"cost.py",COST).answer.equals(ExampleMemory059.CORRUPT));
        ok(fit("cost.py",COST,new double[][]{{2,3,13},{4,5,27}}).answer.equals(MORE));
        ok(fit("cost.py",COST,new double[][]{{2,3,13},{4,5,27},{0,4,9}}).answer.equals(NONE));
        ok(fit("cost.py",COST,new double[][]{{2,3,4},{3,4,5},{4,5,6}}).answer.equals(MORE));
        ok(fit("cost.py",COST,new double[][]{{2,3,4},{3,4,4},{0,5,4}}).answer.equals(MORE));
        ok(fit("same.py","def f(a,b):\n return a + b + b",new double[][]{{2,3,2},{4,5,4},{0,4,0}}).answer.equals(MANY));
        String gd="extends RefCounted\nfunc fn(a: int,b: int) -> int:\n\treturn a + b * 3";
        ok(fit("span.gd",gd,new double[][]{{2,3,15},{4,5,27},{0,4,12}}).proposal.equals(gd.replace("a + b","(a + b)")));
        String py="def fn(a,b):\n  return a + b / 2";
        ok(fit("avg.py",py,new double[][]{{8,2,5},{5,5,5},{0,3,1.5}}).proposal.equals(py.replace("a + b","(a + b)")));
        for(String expr:new String[]{"a / b","a / 0","max(a,b)","a + (b * 2)","a+a+a+a+a+a+a+a+a+b","-a + b"}){
            try{candidates(expr);throw new AssertionError("accepted "+expr);}catch(IOException expected){ok(true);}
        }
        for(int i=1;i<=200;i++){
            String f="def sample(a,b):\n  return a - b + "+i;
            Result r=fit("fn.py",f,new double[][]{{2,3,i+6},{4,5,i+20},{0,4,i},{-1,4,i-4}});
            ok(r.proposal.equals(f.replace("a - b","a * b")));
        }
        System.out.println("PASS "+checks+" example-driven repair checks");
    }
}
