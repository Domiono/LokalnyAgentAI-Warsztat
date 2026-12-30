package pl.localagent.ai;

import java.io.IOException;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** One local arithmetic edit from stored examples. No code execution. */
final class ExampleRepair059 {
    static final String MORE="Potrzebuję co najmniej trzech różnych prób. Zmień każdy argument i oczekiwany wynik "
            +"przynajmniej raz. Dla dwóch argumentów podaj trzy niezależne pary.";
    static final String NONE="Żadna z prostych zmian działania lub nawiasów nie przeszła wszystkich testów. "
            +"Nie przygotowałem poprawki.";
    static final String MANY="Kilka poprawek pasuje do tych samych wyników. Dodaj próbę, która je rozróżnia.";
    static final String OK="Bieżący wzór przechodzi wszystkie zapisane testy. Nie przygotowałem poprawki.";
    static final String BUSY="Najpierw zapisz lub odrzuć oczekującą zmianę. Nie zastąpiłem jej.";
    static final String BAD="Podaj jeden plik .py lub .gd z prostym wzorem, np. „Dopasuj wzór w koszt.py do zapisanych testów”.";
    static final String OUTDATED="Zmieniono testy, plik lub projekt. Odrzuć propozycję i dopasuj wzór ponownie.";
    static final Pattern ASK=Pattern.compile("(?iu)(?:(?:bob,?|pros[zż][ęe]) )?(?:dopasuj|popraw|napraw) (?:wz[oó]r|funkcj[ęe]) (?:w )?(?:pliku )?"
            +"(.{1,185}) (?:do|wed[łl]ug|na podstawie) (?:zapisanych|zapami[ęe]tanych) "
            +"(?:test[oó]w|przyk[łl]ad[oó]w)");
    static final Pattern LINE=Pattern.compile("([ \\t]+return[ \\t]+)(\\S(?:.*?\\S)?)([ \\t]*\\r?)");

    static String request(String text){
        if(text==null||text.length()>400||text.contains("\n"))return null;
        Matcher m=ASK.matcher(text.trim().replaceAll("[ \\t]+"," ").replaceFirst("[ .!?]+$",""));
        if(!m.matches())return null;
        return FunctionProbe059.safe(m.group(1))?m.group(1):"";
    }

    static void require(boolean valid)throws IOException{
        if(!valid)throw new IOException(BAD);
    }
    static boolean diverse(double[][] cases){
        if(cases.length<3)return false;
        for(int i=0;i<cases[0].length;i++){
            boolean changed=false;
            for(double[] row:cases)if(row[i]!=cases[0][i])changed=true;
            if(!changed)return false;
        }
        if(cases[0].length==2)return true;
        double x=cases[0][0],y=cases[0][1],a=cases[1][0],b=cases[1][1];
        for(int i=2;i<cases.length;i++)
            if(Math.abs((cases[i][0]-x)*(b-y)-(a-x)*(cases[i][1]-y))>1e-8)return true;
        return false;
    }

    static List<String> candidates(String expr)throws IOException{
        List<MatchResult> tokens=new ArrayList<>();
        Matcher matcher=FunctionProbe059.TOKEN.matcher(expr);
        while(matcher.find())tokens.add(matcher.toMatchResult());
        int n=tokens.size();
        require(n>=3&&n<=17&&n%2==1&&expr.length()<=220);
        for(int i=0;i<n;i++){
            String word=tokens.get(i).group();
            if(i%2==0){
                require(Character.isDigit(word.charAt(0))||word.matches(FunctionProbe059.NAME));
            }else{
                require("+-*/".contains(word));
                if(word.equals("/")){
                    String right=tokens.get(i+1).group();
                    require(Character.isDigit(right.charAt(0))&&Double.parseDouble(right)>0);
                }
            }
        }
        List<String> result=new ArrayList<>();
        for(int i=1;i<n;i+=2){
            MatchResult op=tokens.get(i);
            String symbol=op.group();
            if(!symbol.equals("/")){
                for(String sign:new String[]{"+","-","*"})
                    if(!sign.equals(symbol))result.add(expr.substring(0,op.start())+sign+expr.substring(op.end()));
            }
            if("+-".contains(symbol)&&((i>=3&&tokens.get(i-2).group().equals("*"))
                    ||(i+2<n&&"*/".contains(tokens.get(i+2).group())))){
                if(i>=3&&tokens.get(i-2).group().equals("/"))continue;
                int start=tokens.get(i-1).start(),end=tokens.get(i+1).end();
                result.add(expr.substring(0,start)+"("+expr.substring(start,end)+")"+expr.substring(end));
            }
        }
        return result;
    }

    static final class Result{
        final String answer,proposal;
        Result(String message){this(message,null);}
        Result(String message,String next){answer=message;proposal=next;}
    }

    static Result plan(String raw,String project,String path,String source)throws Exception{
        require(FunctionProbe059.safe(path)&&ExampleMemory059.SHA.matcher(project).matches());
        JSONObject data;
        try{data=ExampleMemory059.checked(raw);}
        catch(Exception e){return new Result(ExampleMemory059.CORRUPT);}
        String key=ExampleMemory059.digest(project+"\n"+path);
        if(!data.has(key))return new Result(ExampleMemory059.MISSING);
        JSONArray item=data.getJSONArray(key),rows=item.getJSONArray(1);
        FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));
        if(!item.getString(0).equals(ExampleMemory059.signature(f)))return new Result(ExampleMemory059.CHANGED);
        double[][] tests=new double[rows.length()][];
        require(f.fallback==null);
        for(int k=0;k<rows.length();k++){
            tests[k]=ExampleMemory059.numbers(rows.getJSONArray(k));
            require(tests[k].length==f.params.size()+1);
        }
        if(!diverse(tests))return new Result(MORE);
        String[] lines=source.split("\n",-1);
        int index=-1;
        Matcher match=null;
        for(int i=0;i<lines.length;i++){
            Matcher part=LINE.matcher(lines[i]);
            if(part.matches()){require(index<0);index=i;match=part;}
        }
        require(index>=0);
        List<String> choices=candidates(match.group(2));
        int before=FunctionProbe059.check(path,source,tests).ok;
        if(before==tests.length)return new Result(OK);
        String winner=null;
        for(String changed:choices){
            lines[index]=match.group(1)+changed+match.group(3);
            String candidate=String.join("\n",lines);
            try {
                if(FunctionProbe059.check(path,candidate,tests).ok!=tests.length)continue;
            }catch(IOException|ArithmeticException e){continue;}
            if(winner!=null)return new Result(MANY);
            winner=candidate;
        }
        if(winner==null)return new Result(NONE);
        int n=tests.length;
        return new Result(path+", wiersz "+(index+1)+". Wśród "+choices.size()+" wariantów tylko jeden spełnia zapisane testy. "
                +"Przed zmianą "+before+"/"+n+", po zmianie "+n+"/"+n+". "
                +"Innych danych nie zweryfikowałem. Przejrzyj różnice i zatwierdź zapis.",winner);
    }
}
