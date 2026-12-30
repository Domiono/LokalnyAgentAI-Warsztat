package pl.localagent.ai;

import java.io.IOException;

public final class TestFunctionProbe059 {
    static int count;
    static String bad="def average(x, y):\r\n    return x + y / 2\r\n";
    static String good=bad.replace("x + y / 2","(x + y) / 2.0");
    static void ok(boolean v){count++;if(!v)throw new AssertionError("case "+count);}
    static void deny(String path,String source,double[] example)throws Exception {
        try {
            FunctionProbe059.check(path,source,new double[][]{example});
            throw new AssertionError("Should reject "+source.substring(0,Math.min(50,source.length())));
        } catch(IOException e){count++;}
    }
    public static void main(String[] args)throws Exception {
        for(String text:new String[]{
                "Bob, przetestuj funkcję w pliku Kalk.py dla 12 i 8 wynik 10 oraz -8 i 2 ma dać -3",
                "Sprawdz funkcje w Kalk.py dla 12 i 8 -> 10; -8 i 2 => -3",
                "Testuj funkcję Kalk.py dla 12 i 8 oczekuję 10 oraz -8 i 2 powinno być -3."}){
            FunctionProbe059.Request r=FunctionProbe059.request(text);
            ok(r.kind.equals("file")&&r.path.equals("Kalk.py"));
            ok(FunctionProbe059.check(r.path,good,r.examples).ok==2);
            ok(FunctionProbe059.check(r.path,bad,r.examples).ok==0);
            ok(FunctionProbe059.report(r.path,bad,r).contains("wynik 16, oczekiwano 10"));
        }
        FunctionProbe059.Request req=FunctionProbe059.request("Przetestuj poprawkę dla -1,5 → -3,25");
        ok(req.kind.equals("patch")&&req.path==null&&req.examples[0][0]==-1.5&&req.examples[0][1]==-3.25);
        ok(FunctionProbe059.request("Nie testuj poprawki dla 2 wynik 3")==null);
        ok(FunctionProbe059.request("Przetestuj funkcję w pliku demo.py")==null);
        for(String tail:new String[]{"1 2","2 wynik 1 czy 2",new String(new char[13]).replace("\0","1->2;"),"1e2->100","1/2->1"})
            ok("help".equals(FunctionProbe059.request("Testuj poprawke dla "+tail).kind));
        for(String code:new String[]{"x) + (y","__import__('os')", "2 * 1e9", "2 ** 7", "x or y", "x.bit_length()",
                "print(x)", "2(3)", "eval(y)", "x.__class__", "x * 999999999999","x / 0",
                "(x + y", "x / (y - y)", "x if y else 2", "x // y","min(x,y,1)", "maxi(x,y)",
                "10++20", "0x12", "001", "z",new String(new char[24]).replace("\0","- ")+"x",
                new String(new char[1000]).replace("\0","1+")+"3", "x ; y","x\nprint(x)","x\0","x # comment", "x\n    return 3"})
            deny("game.py",bad.replace("x + y / 2",code),new double[]{5,2,1});
        for(String src:new String[]{"def def(x):\n return x","import a\n"+bad,"@abc\n"+bad,bad.replace("x, y","x, x"),
                bad.replace("def","async def")," "+bad, "def min(v):\n return v",bad.replace("y):","y=2):")})
            deny("game.py",src,new double[]{3,4,2});
        for(String path:new String[]{"../a.py","x/.git/t.py","/root.py","oauth_token.py","private_key.gd","bad.js","a//b.py"})
            ok(!FunctionProbe059.safe(path));
        String gd="extends RefCounted\nfunc half(value: int) -> int:\n    return value / 2\n";
        ok(FunctionProbe059.check("x.gd",gd,new double[][]{{-5,-2},{3,1}}).ok==2);
        ok(FunctionProbe059.check("x.py","def half(x):\n    return x / 2",new double[][]{{-5,-2.5}}).ok==1);
        for(double[] row:new double[][]{{1},{4,2,2},{3.5,2}})deny("x.gd",gd,row);
        ok(FunctionProbe059.check("x.py",good,new double[][]{{2.3,1.9,2.1}}).ok==1);
        ok(FunctionProbe059.fmt(-0.).equals("0"));
        ok(FunctionProbe059.fmt(51.5).equals("51,5"));
        ok(FunctionProbe059.verify("mean","x.py",bad,good).contains("po zmianie 5/5"));
        try{
            FunctionProbe059.verify("mean","x.py",bad,good.replace("2.0","3.0"));
            throw new AssertionError("accepted wrong patch");
        }catch(IOException expected){count++;}
        String old="extends RefCounted\nfunc rabat(c: float, d: float) -> float:\n    return c * (1-d)\n";
        BoundedRepair052.Result after=BoundedRepair052.prepare(new BoundedRepair052.Request("percent","price.gd"),old);
        ok(after.desc.contains("po zmianie 5/5"));
        for(String[] pair:new String[][]{
            {"alpha","def opacity(x):\n    return x"},
            {"stock","extends RefCounted\nfunc stock(q: int, n: int) -> int:\n    return q - n"},
            {"mean","extends RefCounted\nfunc average(x: float, y: float) -> float:\n    return x + y / 2"}}){
            String path=pair[1].startsWith("def")?"demo.py":"demo.gd";
            ok(BoundedRepair052.prepare(new BoundedRepair052.Request(pair[0],path),pair[1]).desc.contains("po zmianie"));
        }
        System.out.println("PASS "+count+" function and numeric patch checks");
    }
}
