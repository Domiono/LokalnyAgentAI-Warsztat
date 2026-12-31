package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.regex.*;

/** Project-specific, explicitly requested numbers. Never stores file contents or names. */
final class ExampleMemory059 {
    static final String KEY="saved_math_cases059";
    static final String HELP="Podaj plik i oczekiwane wyniki, np. „Zapamiętaj testy funkcji w math.py dla 8 i 2 wynik 5”. "
            +"Możesz też napisać „Powtórz testy w math.py” albo „Powtórz testy poprawki”.";
    static final String MISSING="Nie mam zapisanych testów dla tego pliku w wybranym projekcie.";
    static final String CHANGED="Zmieniła się nazwa funkcji, argumenty lub typy. Pomiń stare testy albo usuń je i zapisz nowe.";
    static final String CORRUPT="Nie mogę zweryfikować zapisanych testów. Nie zastąpiłem pamięci.";
    static final String CONFLICT="Te same argumenty mają już inny oczekiwany wynik. Nie zastąpiłem zapisanych testów.";
    static final String CAPACITY="Można zachować po 12 przykładów dla 24 plików. Usuń niepotrzebne testy, aby dopisać nowe.";
    static final String DELETED="Usunąłem zapisane testy tego pliku. Kod pozostał bez zmian.";
    static final String STALE="Plik zmienił się w czasie kontroli. Ponów testy.";
    static final String MISMATCH="Nie zgadza się plik, zestaw argumentów lub poprzedni wynik. Nie zmieniłem testów.";
    static final String UNCHANGED="Dla tych argumentów wynik pozostaje taki sam. Nie zmieniłem testów.";
    static final String REPLACE_HELP="Podaj jeden zapisany przykład, np. „Popraw wynik testu w math.py dla 8 i 2 z 9 na 5”.";
    private static final String N=FunctionProbe059.NUMBER;
    private static final String CHANGE="(?iu)(?:(?:bob,?|pros[zż][ęe]) )?(?:popraw|zmie[nń]) wynik testu";
    static final Pattern CHANGE_PREFIX=Pattern.compile(CHANGE+"\\b");
    static final Pattern CHANGE_FORM=Pattern.compile(CHANGE+" w (?:pliku )?("+FunctionProbe059.PATH+") dla "+N+"(?: i "+N+")? z "+N+" na "+N);
    static final Pattern ASK=Pattern.compile("(?ius)(?:(?:bob,?|pros[zż][ęe]) )?(zapami[ęe]taj|zapisz|poka[zż]|powt[oó]rz|usu[nń]) "
            +"(?:zapisane |zapami[ęe]tane )?testy(?: (?:funkcji|liczbowe))? (.*)");
    static final Pattern TARGET=Pattern.compile("(?iu)(?:(?:dla|w|z) )?(?:pliku )?("+FunctionProbe059.PATH+")(?: dla (.+))?");
    static final Pattern SHA=Pattern.compile("[a-f0-9]{64}");
    static final Pattern NUM=Pattern.compile("-?(?:0|[1-9][0-9]{0,7})(?:\\.[0-9]{1,6})?");

    static final class Request {
        final String mode,path;
        final double[][] examples;
        Request(String mode,String path,double[][] examples){this.mode=mode;this.path=path;this.examples=examples;}
    }
    static final class Result {
        final String answer,updated;
        final int passed,count,lost,mask;
        Result(String a,String u,int p,int c,int l,int m){answer=a;updated=u;passed=p;count=c;lost=l;mask=m;}
        Result(String a,String u,int p,int c,int l){this(a,u,p,c,l,0);}
        Result(String a,String u){this(a,u,0,0,0);}
        Result(String a){this(a,null);}
    }
    static Request request(String text) {
        if(text==null||text.length()>8000)return null;
        String t=text.trim().replaceAll("[ \\t]+"," ").replaceFirst("(?<![ .!?])[ .!?]+$","");
        if(CHANGE_PREFIX.matcher(t).lookingAt()){
            Matcher change=CHANGE_FORM.matcher(t);
            if(!change.matches()||!FunctionProbe059.safe(change.group(1)))return new Request("change_help",null,null);
            double[] old=new double[change.group(3)==null?2:3];
            int i=0;
            for(int j=2;j<=4;++j)if(change.group(j)!=null)old[i++]=Double.parseDouble(change.group(j).replace(',','.'));
            double[] fresh=old.clone();
            fresh[fresh.length-1]=Double.parseDouble(change.group(5).replace(',','.'));
            return new Request("change",change.group(1),new double[][]{old,fresh});
        }
        Matcher m=ASK.matcher(t);
        if(!m.matches())return null;
        String cmd=NaturalChat.fold(m.group(1)),tail=m.group(2);
        if("powtorz".equals(cmd)&&NaturalChat.fold(tail).equals("poprawki"))return new Request("patch",null,null);
        Matcher file=TARGET.matcher(tail);
        Request invalid=new Request("help",null,null);
        boolean save="zapamietaj".equals(cmd)||"zapisz".equals(cmd);
        if(!file.matches())return save||"usun".equals(cmd)||tail.contains(".py")||tail.contains(".gd")?invalid:null;
        String path=file.group(1);
        if(!FunctionProbe059.safe(path))return invalid;
        if(save){
            if(file.group(2)==null)return invalid;
            FunctionProbe059.Request r=FunctionProbe059.request("Przetestuj funkcję w "+path+" dla "+file.group(2));
            if(r==null||!"file".equals(r.kind))return invalid;
            return new Request("save",path,r.examples);
        }
        if(file.group(2)!=null)return invalid;
        return new Request("pokaz".equals(cmd)?"show":"powtorz".equals(cmd)?"run":"drop",path,null);
    }

    private static void require(boolean valid)throws IOException {
        if(!valid)throw new IOException(FunctionProbe059.UNSUPPORTED);
    }
    static String digest(String text)throws Exception {
        byte[] raw=MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));
        StringBuilder out=new StringBuilder(64);
        for(byte b:raw)out.append(Character.forDigit((b&255)>>>4,16)).append(Character.forDigit(b&15,16));
        return out.toString();
    }
    static String signature(FunctionProbe059.Function f)throws Exception {
        StringBuilder s=new StringBuilder(f.gd?"gd":"py").append('|').append(f.name).append('|').append(f.ret==null?"":f.ret);
        for(int i=0;i<f.params.size();i++)s.append('|').append(f.params.get(i)).append(':').append(f.types.get(i)==null?"":f.types.get(i));
        return digest(s.toString());
    }
    static String literal(double n){return n==0?"0":BigDecimal.valueOf(n).stripTrailingZeros().toPlainString();}
    static double[] numbers(JSONArray row)throws Exception {
        require(row.length()==2||row.length()==3);
        double[] result=new double[row.length()];
        for(int i=0;i<row.length();i++){
            require(row.get(i) instanceof String);
            String v=row.getString(i);
            require(NUM.matcher(v).matches());
            result[i]=Double.parseDouble(v);
            require(literal(result[i]).equals(v));
        }
        return result;
    }
    static String arguments(JSONArray row)throws Exception{
        return row.getString(0)+(row.length()==3?" i "+row.getString(1):"");
    }
    static JSONObject checked(String raw)throws Exception {
        require(raw!=null&&raw.length()<=32768);
        JSONObject data=new JSONObject(raw);
        require(data.length()<=24&&raw.equals(data.toString()));
        Iterator<String> keys=data.keys();
        while(keys.hasNext()){
            String k=keys.next();
            JSONArray item=data.getJSONArray(k);
            require(SHA.matcher(k).matches()&&item.length()==3&&item.get(0) instanceof String&&SHA.matcher(item.getString(0)).matches());
            JSONArray rows=item.getJSONArray(1);
            require(rows.length()>=1&&rows.length()<=12&&item.get(2) instanceof Integer);
            int ever=item.getInt(2);
            require(ever>=0&&ever<(1<<rows.length()));
            Set<String> seen=new HashSet<>();
            for(int i=0;i<rows.length();i++){
                JSONArray row=rows.getJSONArray(i);
                numbers(row);
                require(row.length()==rows.getJSONArray(0).length()&&seen.add(arguments(row)));
            }
        }
        return data;
    }

    static Result compare(String raw,String project,Request req,String path,String source,String proposal)throws Exception{
        require("patch".equals(req.mode));
        Result after=apply(raw,project,req,path,proposal);
        if(after.count==0)return after;
        Result before=null;
        try{before=apply(raw,project,req,path,source);}catch(Exception ignored){}
        if(before==null||before.count!=after.count)
            return new Result(after.answer+"\nNie mogę porównać wyników z obecną wersją pliku.");
        int gains=after.mask&~before.mask,losses=before.mask&~after.mask;
        String report="Plik "+before.passed+"/"+after.count+", poprawka "+after.passed+"/"+after.count
                +". Naprawione próby: "+Integer.bitCount(gains)+". Utracone: "+Integer.bitCount(losses)+".";
        if(losses!=0){
            StringBuilder indices=new StringBuilder();
            for(int i=0;i<after.count;++i)if((losses&(1<<i))!=0){
                if(indices.length()>0)indices.append(", ");
                indices.append(i+1);
            }
            report+="\nUwaga! Poprawka psuje próby nr "+indices+". Przejrzyj ją przed zapisem.";
        }
        int end=after.answer.indexOf('\n');
        return new Result(after.answer.substring(0,end)+"\n"+report+after.answer.substring(end),null,
                after.passed,after.count,after.lost,after.mask);
    }

    static Result apply(String raw,String project,Request req,String path,String source)throws Exception {
        JSONObject data;
        try{data=checked(raw);}catch(Exception e){return new Result(CORRUPT);}
        require(SHA.matcher(project).matches()&&FunctionProbe059.safe(path));
        String key=digest(project+"\n"+path),mode=req.mode;
        boolean save="save".equals(mode),patch="patch".equals(mode);
        if(!data.has(key)&&!save)return new Result(MISSING);
        if("drop".equals(mode)){data.remove(key);return new Result(DELETED,data.toString());}
        if("show".equals(mode)){
            JSONArray item=data.getJSONArray(key),rows=item.getJSONArray(1);
            int ever=item.getInt(2);
            StringBuilder out=new StringBuilder("Testy "+path+". Oczekiwane wyniki, bez uruchamiania.");
            for(int i=0;i<rows.length();i++){
                JSONArray row=rows.getJSONArray(i);
                out.append('\n').append(arguments(row)).append(" → ").append(row.getString(row.length()-1))
                   .append((ever&(1<<i))!=0?" (wcześniej zaliczony)":" (niepotwierdzony)");
            }
            return new Result(out.toString());
        }
        require(save||patch||"run".equals(mode)||"change".equals(mode));
        FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));
        String sig=signature(f);
        if(!data.has(key)){
            if(data.length()>=24)return new Result(CAPACITY);
            data.put(key,new JSONArray().put(sig).put(new JSONArray()).put(0));
        }
        JSONArray item=data.getJSONArray(key),rows=item.getJSONArray(1);
        if(!sig.equals(item.getString(0)))return new Result(CHANGED);
        int ever=item.getInt(2);
        if(save){
            require(req.examples!=null&&req.examples.length>=1&&req.examples.length<=12);
            for(double[] example:req.examples){
                JSONArray fresh=new JSONArray();
                for(double v:example)fresh.put(literal(v));
                numbers(fresh);
                boolean duplicate=false;
                for(int i=0;i<rows.length();i++){
                    JSONArray prev=rows.getJSONArray(i);
                    if(!arguments(prev).equals(arguments(fresh)))continue;
                    if(!prev.toString().equals(fresh.toString()))return new Result(CONFLICT);
                    duplicate=true;
                    break;
                }
                if(duplicate)continue;
                if(rows.length()>=12)return new Result(CAPACITY);
                rows.put(fresh);
            }
        }
        if("change".equals(mode)){
            require(req.examples!=null&&req.examples.length==2);
            JSONArray old=new JSONArray(),fresh=new JSONArray();
            for(double v:req.examples[0])old.put(literal(v));
            for(double v:req.examples[1])fresh.put(literal(v));
            numbers(old);numbers(fresh);require(arguments(old).equals(arguments(fresh)));
            int index=-1;
            for(int i=0;i<rows.length();++i)if(old.toString().equals(rows.getJSONArray(i).toString()))index=i;
            if(index<0)return new Result(MISMATCH);
            if(old.toString().equals(fresh.toString()))return new Result(UNCHANGED);
            rows.put(index,fresh);
            ever&=~(1<<index);
        }
        int success=0;
        List<String> problems=new ArrayList<>();
        for(int i=0;i<rows.length();i++){
            double[] values=numbers(rows.getJSONArray(i));
            double expected=values[values.length-1];
            String result;
            try {
                double got=f.call(values);
                if(Math.abs(got-expected)<=1e-8){success|=1<<i;continue;}
                result=FunctionProbe059.fmt(got);
            } catch(FunctionProbe059.ZeroDivisor e){
                require(f.branchOp!=null||!f.localExpr.isEmpty()||f.params.size()==2&&f.expression.tokens.equals(Arrays.asList(f.params.get(0),"/",f.params.get(1))));
                result="dzielenie przez zero";
            }
            problems.add("Próba "+(i+1)+". Wynik "+result+", oczekiwano "+FunctionProbe059.fmt(expected)+".");
        }
        String label=save?"Zapamiętałem testy dla":patch?"Propozycja":"change".equals(mode)?"Poprawiłem wynik jednego testu w":"Plik";
        int lost=Integer.bitCount(ever&~success);
        StringBuilder answer=new StringBuilder(label+" "+path+". Zaliczone "+(rows.length()-problems.size())+"/"+rows.length()+".");
        if(lost!=0)answer.append("\nWcześniej działały, teraz zawodzą: ").append(lost).append('.');
        for(int i=0;i<Math.min(3,problems.size());i++)answer.append('\n').append(problems.get(i));
        if(patch)return new Result(answer.append("\nSprawdziłem propozycję bez zapisu. Nie zmieniam historii wyników.").toString(),null,rows.length()-problems.size(),rows.length(),lost,success);
        item.put(2,ever|success);
        answer.append("\nSprawdziłem wzór lokalnie bez uruchamiania projektu.");
        String updated=data.toString();
        checked(updated);
        return new Result(answer.toString(),updated.equals(raw)?null:updated,rows.length()-problems.size(),rows.length(),lost);
    }
}
