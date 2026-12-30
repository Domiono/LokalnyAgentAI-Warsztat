package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;

public class TestProjectRegression059 {
    static int checks=0;
    static final String A="def add(x,y):\r\n    return x + y\r\n";
    static final String B="extends RefCounted\nfunc diff(a: int,b: int) -> int:\n    return a - b";
    static final String P=new String(new char[64]).replace('\0','a');
    static final String C="Powtórz wszystkie zapisane testy projektu";
    static void check(boolean ok){if(!ok)throw new AssertionError(checks);checks++;}
    static byte[] bytes(String s){return s.getBytes(StandardCharsets.UTF_8);}
    static String save(String raw,String path,String source,double[][] data)throws Exception {
        return ExampleMemory059.apply(raw,P,new ExampleMemory059.Request("save",path,data),path,source).updated;
    }
    public static void main(String[] args)throws Exception {
        for(String q:new String[]{C,"Proszę sprawdź regresję w zapisanych testach!","Bob, powtorz zapisane testy projektu"})
            check(ProjectRegression059.request(q));
        for(String q:new String[]{"Nie "+C,"Powtórz testy w math.py",C+" i zatwierdź","Powtórz wszystkie testy"})
            check(!ProjectRegression059.request(q));
        String one=save("{}","add.py",A,new double[][]{{2,3,6},{4,6,10}});
        String two=save(one,"diff.gd",B,new double[][]{{2,3,-1},{2,2,0}});
        ProjectRegression059.Inventory inv=()->Arrays.asList("add.py","info.md","diff.gd","not_saved.gd");
        List<String> calls=new ArrayList<>();
        ProjectAudit052.Reader reader=path->{
            calls.add(path);
            if(path.equals("add.py"))return bytes(A);
            if(path.equals("diff.gd"))return bytes(B);
            throw new AssertionError("unrelated file");
        };
        check(ProjectRegression059.run("{}",P,inv,reader).answer.equals(ProjectRegression059.EMPTY));
        check(ProjectRegression059.run(two,P.replace('a','b'),inv,reader).answer.equals(ProjectRegression059.EMPTY));
        check(ProjectRegression059.run("{",P,inv,reader).answer.equals(ExampleMemory059.CORRUPT));
        check(ProjectRegression059.run(two,P,()->null,reader).answer.equals(ProjectRegression059.PARTIAL));
        check(ProjectRegression059.run(two,P,()->Arrays.asList("add.py","add.py"),reader).answer.equals(ProjectRegression059.PARTIAL));
        check(calls.isEmpty());
        ExampleMemory059.Result base=ProjectRegression059.run(two,P,inv,reader);
        check(base.answer.contains("3/4. Wcześniej działały, teraz zawodzą: 0."));
        check(base.updated==null);
        check(calls.equals(Arrays.asList("add.py","diff.gd","add.py","diff.gd")));
        ProjectAudit052.Reader changed=path->bytes(path.equals("add.py")?A.replace("x + y","x * y"):B);
        ExampleMemory059.Result accepted=ProjectRegression059.run(two,P,inv,changed);
        check(accepted.answer.contains("3/4. Wcześniej działały, teraz zawodzą: 1."));
        check(accepted.updated!=null&&!accepted.updated.contains("add.py")&&!accepted.updated.contains("extends"));
        ExampleMemory059.Result undo=ProjectRegression059.run(accepted.updated,P,inv,reader);
        check(undo.answer.contains("add.py — 1/2. Utracone wyniki: 1."));
        ExampleMemory059.Result broken=ProjectRegression059.run(two,P,inv,
                path->bytes(path.equals("add.py")?A:B.replace("a - b","a + b")));
        check(broken.answer.contains("1/4. Wcześniej działały, teraz zawodzą: 2."));
        check(broken.answer.split("\n")[1].startsWith("diff.gd — 0/2."));
        check(broken.answer.contains("Powtórz testy w diff.gd"));
        for(byte[] bad:new byte[][]{bytes(B.replace("diff","other")),new byte[]{(byte)0x80},new byte[80001]}){
            ExampleMemory059.Result failed=ProjectRegression059.run(two,P,inv,
                    path->path.equals("add.py")?bytes(A.replace("x + y","x * y")):bad);
            check(failed.answer.equals(ProjectRegression059.UNREAD)&&failed.updated==null);
        }
        int[] count={0};
        ExampleMemory059.Result race=ProjectRegression059.run(two,P,inv,
                path->count[0]++==0?bytes(A.replace("x + y","x * y")):reader.read(path));
        check(race.updated==null&&race.answer.equals(ProjectRegression059.STALE));
        count[0]=0;
        race=ProjectRegression059.run(two,P,()->count[0]++==0?inv.files():Arrays.asList("other.py"),reader);
        check(race.updated==null&&race.answer.equals(ProjectRegression059.STALE));
        List<ProjectRegression059.Row> rows=new ArrayList<>();
        for(int i=0;i<23;i++)rows.add(new ProjectRegression059.Row("x"+i+".gd",12,12,0));
        rows.add(new ProjectRegression059.Row("z.py",3,12,7));
        String text=ProjectRegression059.summary(rows);
        check(text.contains("279/288")&&text.split(" — ").length==9&&text.split("\n")[1].startsWith("z.py"));
        System.out.println("PASS checked project regression "+checks);
    }
}
