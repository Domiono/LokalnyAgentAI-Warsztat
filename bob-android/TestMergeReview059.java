package pl.localagent.ai;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

public final class TestMergeReview059 {
    static final String CASE="{\r\n<<<<<<< HEAD\r\n  \"fps\": 30\r\n||||||| base\r\n  \"fps\": 15\r\n=======\r\n  \"fps\": 60\r\n>>>>>>> next\r\n}\r\n";
    static int checks;
    static void ok(boolean b) {
        if(!b)throw new AssertionError("case "+(checks+1));
        checks++;
    }

    public static void main(String[] args) throws Exception {
        MergeReview059.Request cmd=MergeReview059.request("Rozwiąż konflikt Git w pliku Game.json, zachowaj górną wersję!");
        ok(cmd.action.equals("top")&&cmd.path.equals("Game.json"));
        ok(MergeReview059.request("Znajdź konflikty Git w projekcie").action.equals("scan"));
        ok(MergeReview059.request("Pokaz konflikt w Game.json").action.equals("check"));
        ok(MergeReview059.request("Rozwiąż konflikt Git w Game.json")==null);
        ok(MergeReview059.request("Rozwiąż konflikt Git w Game.py wybierz górną")==null);
        MergeReview059.Review r=new MergeReview059.Review(CASE);
        ok(r.summary("Game.json").contains("wiersze 2–8"));
        ok(r.top.equals("{\r\n  \"fps\": 30\r\n}\r\n"));
        ok(r.bottom.equals("{\r\n  \"fps\": 60\r\n}\r\n"));
        for(String bad:new String[] {CASE+CASE,CASE.replace("=======",""),CASE.replace("HEAD","HEAD\n<<<<<<< x"),
                CASE.replace(">>>>>>>"," >>>>>>>"),CASE.replace("<<<<<<<","<<<<<<<<"),
                CASE.replace("=======","======= x"),CASE.replace("|||||||","|||||||\n|||||||"),
                CASE+"\u0000","=======\n>>>>>>> end"}) {
            try {new MergeReview059.Review(bad);ok(false);}catch(IOException expected){ok(true);}
        }
        for(String bad:new String[]{"\"fps\":4,\"fps\":7","\"fps\":NaN","\"fps\":30,","\"fps\":{}{}"}) {
            MergeReview059.Review invalid=new MergeReview059.Review(CASE.replace("\"fps\": 30",bad));
            ok(invalid.top==null && invalid.bottom!=null);
        }
        ProjectAudit052.Scan files=new ProjectAudit052.Scan();
        files.rows.put("Game.json",CASE.getBytes(StandardCharsets.UTF_8));
        files.rows.put("bad.gd","<<<<<<< demo\nnot_for_report".getBytes(StandardCharsets.UTF_8));
        files.rows.put("title.md","Heading\n============".getBytes(StandardCharsets.UTF_8));
        String answer=MergeReview059.report(files);
        ok(answer.contains("Pełne bloki: 1.") && answer.contains("znacznikami: 1."));
        ok(!answer.contains("not_for_report") && !answer.contains("fps"));
        for(String eol:new String[]{"\n","\r\n"}) {
            String source="<<<<<<< a\n{\"n\":1}\n=======\n>>>>>>> b";
            MergeReview059.Review single=new MergeReview059.Review(source.replace("\n",eol));
            ok(single.top.equals("{\"n\":1}") && single.bottom==null);
        }
        System.out.println("PASS "+checks+" merge review cases");
    }
}
