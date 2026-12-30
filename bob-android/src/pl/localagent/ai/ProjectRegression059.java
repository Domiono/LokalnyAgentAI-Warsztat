package pl.localagent.ai;

import org.json.JSONObject;
import java.util.*;

/** One batch of explicitly saved examples with no arbitrary code execution. */
final class ProjectRegression059 {
    static final String PARTIAL="Nie mam pełnego spisu plików. Powtórz testy wybranego pliku, np. „Powtórz testy w math.py”.";
    static final String EMPTY="W widocznych plikach tego projektu nie znalazłem zapisanych testów liczbowych.";
    static final String UNREAD="Nie sprawdziłem całego zestawu. Jeden z plików jest niedostępny lub ma inny format. Nie zmieniłem historii wyników.";
    static final String STALE="Projekt, spis plików albo testy zmieniły się podczas kontroli. Powtórz sprawdzenie.";
    static final String NOTE="Sprawdziłem zapisane pliki, bez oczekujących poprawek i bez uruchamiania projektu.";
    static final Set<String> PROMPTS=new HashSet<>(Arrays.asList("powtorz zapisane testy projektu","powtorz wszystkie zapisane testy projektu",
            "powtorz testy liczbowe projektu","sprawdz regresje w zapisanych testach","sprawdz wszystkie zapamietane testy w projekcie"));

    static boolean request(String text){
        return text!=null&&text.length()<=200&&PROMPTS.contains(ResearchPolicy.fold(text)
                .replaceFirst("(?<![ .!?])[ .!?]+$","").replaceAll("[ \\t]+"," ").replaceFirst("^(?:bob,? |prosze )",""));
    }
    interface Inventory{List<String> files()throws Exception;}
    static List<String> sorted(List<String> files){
        if(files==null)return null;
        TreeSet<String> names=new TreeSet<>();
        for(String path:files)if(FunctionProbe059.safe(path)&&(!names.add(path)||names.size()>200))return null;
        return new ArrayList<>(names);
    }
    static final class Row {
        final String path;
        final int passed,count,lost;
        Row(String p,int n,int total,int missing){path=p;passed=n;count=total;lost=missing;}
    }
    static String summary(List<Row> rows){
        Collections.sort(rows,(a,b)->{
            if(a.lost!=b.lost)return b.lost-a.lost;
            int diff=(a.passed-a.count)-(b.passed-b.count);
            return diff!=0?diff:a.path.compareTo(b.path);
        });
        int passed=0,total=0,lost=0;
        for(Row row:rows){passed+=row.passed;total+=row.count;lost+=row.lost;}
        StringBuilder s=new StringBuilder("Pliki z testami: "+rows.size()+". Zaliczone próby: "+passed+"/"+total
                +". Wcześniej działały, teraz zawodzą: "+lost+".");
        for(int i=0;i<Math.min(rows.size(),8);i++){
            Row row=rows.get(i);
            s.append('\n').append(row.path).append(" — ").append(row.passed).append('/').append(row.count).append('.');
            if(row.lost>0)s.append(" Utracone wyniki: ").append(row.lost).append('.');
        }
        if(rows.size()>8)s.append("\nPokazuję 8 plików. Podsumowanie obejmuje cały sprawdzony zestaw.");
        if(passed<total)s.append("\nSzczegóły pierwszego problemu: „Powtórz testy w ").append(rows.get(0).path).append("”.");
        return s.append('\n').append(NOTE).toString();
    }
    static String read(ProjectAudit052.Reader reader,String path)throws Exception {
        return TraceAudit052.text(ProjectAudit052.read(reader,path));
    }
    static ExampleMemory059.Result run(String raw,String project,Inventory list,ProjectAudit052.Reader reader){
        JSONObject data;
        try{data=ExampleMemory059.checked(raw);}
        catch(Exception e){return new ExampleMemory059.Result(ExampleMemory059.CORRUPT);}
        try{
            List<String> files=sorted(list.files());
            if(files==null)return new ExampleMemory059.Result(PARTIAL);
            Map<String,String> stamps=new TreeMap<>();
            List<Row> rows=new ArrayList<>();
            String current=raw;
            for(String path:files){
                if(!data.has(ExampleMemory059.digest(project+"\n"+path)))continue;
                String source=read(reader,path);
                stamps.put(path,ExampleMemory059.digest(source));
                ExampleMemory059.Request req=new ExampleMemory059.Request("run",path,null);
                ExampleMemory059.Result result=ExampleMemory059.apply(current,project,req,path,source);
                if(result.count<1)return new ExampleMemory059.Result(UNREAD);
                if(result.updated!=null)current=result.updated;
                rows.add(new Row(path,result.passed,result.count,result.lost));
            }
            if(rows.isEmpty())return new ExampleMemory059.Result(EMPTY);
            if(!files.equals(sorted(list.files())))return new ExampleMemory059.Result(STALE);
            for(Map.Entry<String,String> item:stamps.entrySet()){
                if(!item.getValue().equals(ExampleMemory059.digest(read(reader,item.getKey()))))
                    return new ExampleMemory059.Result(STALE);
            }
            return new ExampleMemory059.Result(summary(rows),current.equals(raw)?null:current);
        }catch(Exception e){return new ExampleMemory059.Result(UNREAD);}
    }
}
