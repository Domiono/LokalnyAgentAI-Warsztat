package pl.localagent.ai;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Byte-verified local numerical repair lessons, scoped to exact source/tests. */
final class RepairLesson065 {
    static final String KEY = "repair_lessons065";
    static final String BAD = "Nie potwierdziłem sprawdzonej naprawy. Potrzebuję ostatniej zapisanej poprawki wzoru i co najmniej trzech rozróżniających zapisanych prób.";
    static final String MISSING = "Nie mam sprawdzonej naprawy dla tego pliku i projektu.";
    static final String STALE = "Zmieniono plik lub zapisane próby. To doświadczenie nie pasuje do aktualnych danych.";
    static final Pattern ASK=Pattern.compile("(?iu)(sprawdź|sprawdz|odtwórz|odtworz|usuń|usun) (?:sprawdzoną|sprawdzona|zapamiętaną|zapamietana) napraw[ęe] wzoru w (?:pliku )?(.{1,185})");

    static String[] request(String text) {
        if(text==null||text.length()>400)return null;
        String t=text.trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
        if(Arrays.asList("zapamietaj sprawdzona naprawe wzoru","naucz sie tej naprawy wzoru",
                "zapisz doswiadczenie z naprawy wzoru").contains(NaturalChat.fold(t)))return new String[]{"learn",null};
        Matcher m=ASK.matcher(t);if(!m.matches())return null;
        if(!FunctionProbe059.safe(m.group(2)))return new String[]{"bad",null};
        String verb=NaturalChat.fold(m.group(1));
        return new String[]{verb.equals("sprawdz")?"check":verb.equals("odtworz")?"replay":"drop",m.group(2)};
    }
    static void need(boolean valid)throws IOException{if(!valid)throw new IOException(BAD);}
    static JSONObject load(String raw)throws Exception{
        need(raw!=null&&raw.length()<=32768);
        JSONObject d=new JSONObject(raw);need(d.length()<=24&&raw.equals(d.toString()));
        Iterator<String> keys=d.keys();
        while(keys.hasNext()){
            String k=keys.next();JSONArray r=d.getJSONArray(k);
            need(ExampleMemory059.SHA.matcher(k).matches()&&r.length()==4);
            for(int i=0;i<3;i++)need(r.get(i) instanceof String&&ExampleMemory059.SHA.matcher(r.getString(i)).matches());
            need(!r.getString(0).equals(r.getString(1))&&r.get(3) instanceof Integer&&r.getInt(3)>=3&&r.getInt(3)<=12);
        }
        return d;
    }
    static String key(String project,String path)throws Exception{
        need(ExampleMemory059.SHA.matcher(project).matches()&&FunctionProbe059.safe(path));
        return ExampleMemory059.digest(project+"\n"+path);
    }
    static JSONArray proof(String raw,String project,String path)throws Exception{
        JSONArray item=ExampleMemory059.checked(raw).getJSONArray(key(project,path));
        return new JSONArray().put(ExampleMemory059.digest(new JSONArray().put(item.get(0)).put(item.get(1)).toString()))
                .put(item.getJSONArray(1).length());
    }
    static void clean(String source)throws Exception{
        need(source!=null&&!source.isEmpty()&&source.getBytes(StandardCharsets.UTF_8).length<=80000
                &&source.indexOf(0)<0&&ProjectReadPolicy.scrub(source).equals(source));
    }
    static final class Result{
        final String answer,updated,proposal;
        Result(String a,String u,String p){answer=a;updated=u;proposal=p;}
        Result(String a){this(a,null,null);}
    }
    static Result learned(String raw,String tests,String project,String path,String before,String after)throws Exception{
        JSONObject d=load(raw);clean(before);clean(after);
        String k=key(project,path);JSONArray proof=proof(tests,project,path);
        ExampleRepair059.Result replay=ExampleRepair059.plan(tests,project,path,before);
        need(replay.proposal!=null&&replay.proposal.equals(after));
        int count=proof.getInt(1);
        JSONArray row=new JSONArray().put(ExampleMemory059.digest(before)).put(ExampleMemory059.digest(after)).put(proof.get(0)).put(count);
        if(d.has(k)&&row.toString().equals(d.getJSONArray(k).toString()))return new Result("Ta sprawdzona naprawa jest już zapamiętana.");
        if(!d.has(k)&&d.length()>=24)return new Result("Pamięć sprawdzonych napraw jest pełna (24 pliki). Usuń zbędne doświadczenie.");
        d.put(k,row);String update=d.toString();load(update);
        return new Result("Zapamiętałem sprawdzoną naprawę wzoru: była potwierdzona zapisem i ponownie zaliczyła "+count+"/"+count+
                " prób. Zapisuję jedynie odciski SHA-256 i liczbę prób. To nie jest trening wag.",update,null);
    }
    static Result resolve(String raw,String tests,String project,String path,String mode,String current)throws Exception{
        JSONObject d=load(raw);String k=key(project,path);JSONArray row=d.optJSONArray(k);
        if(row==null)return new Result(MISSING);
        if("drop".equals(mode)){d.remove(k);return new Result("Usunąłem lokalne doświadczenie naprawy wzoru. Kod bez zmian.",d.toString(),null);}
        try{
            JSONArray p=proof(tests,project,path);clean(current);int count=p.getInt(1);
            if(!row.getString(2).equals(p.getString(0))||row.getInt(3)!=count)return new Result(STALE);
            String currentHash=ExampleMemory059.digest(current);
            if(row.getString(1).equals(currentHash)){
                ExampleMemory059.Result retry=ExampleMemory059.apply(tests,project,new ExampleMemory059.Request("patch",path,null),path,current);
                if(retry.passed!=count||retry.count!=count)return new Result(STALE);
                return new Result("Plik nadal ma zapamiętaną, sprawdzoną wersję. Ponownie zaliczone próby: "+count+"/"+count+".");
            }
            if(!currentHash.equals(row.getString(0)))return new Result(STALE);
            ExampleRepair059.Result retry=ExampleRepair059.plan(tests,project,path,current);
            if(retry.proposal==null||!row.getString(1).equals(ExampleMemory059.digest(retry.proposal)))return new Result(STALE);
            String label="Wróciła dokładnie poprzednia wadliwa wersja. Odtworzyłem znaną poprawkę i ponownie zaliczyłem "+count+"/"+count+" prób.";
            if(mode.equals("check"))return new Result(label+" Niczego nie zmieniłem. Możesz napisać „Odtwórz sprawdzoną naprawę wzoru w "+path+"”.");
            if(mode.equals("replay"))return new Result(label+" Przejrzyj propozycję i zatwierdź zapis. Kod bez zmian do zatwierdzenia.",null,retry.proposal);
        }catch(Exception e){return new Result(STALE);}
        throw new IOException(BAD);
    }
}
