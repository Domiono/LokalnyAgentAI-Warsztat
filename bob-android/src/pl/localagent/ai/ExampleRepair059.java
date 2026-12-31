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
    static final String MANY="Kilka poprawek pasuje do tych samych wyników. Nie znalazłem rozstrzygającej próby w sprawdzonym zakresie.";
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
        Matcher m=ASK.matcher(text.trim().replaceAll("[ \\t]+"," ").replaceFirst("(?<![ .!?])[ .!?]+$",""));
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

    static final String SCOPE="distinguishing_case059";
    static final String HOLD="Brakuje aktualnego pytania o próbę. Dopasuj wzór ponownie.";
    static final Pattern CONFIRM=Pattern.compile("zapisz wynik "+FunctionProbe059.NUMBER+" i dopasuj wzor");
    static final int[][] GRID={{2,3},{3,2},{4,1},{1,4},{0,1},{1,0},{0,0},{-1,2},{2,-1},{7,3},{10,4},{5,7},{3,5},{11,6},{-2,-2},{-1,-1},{1,1},{3,3},{4,4},{5,5},{0,2},{2,0}};

    static Double answerRequest(String text){
        if(text==null||text.length()>160)return null;
        Matcher m=CONFIRM.matcher(ResearchPolicy.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$","").replaceAll("[ \\t]+"," "));
        return m.matches()?Double.valueOf(m.group(1).replace(',','.')):null;
    }
    static final class Result{
        final String answer,proposal;
        final double[] extra;
        Result(String message){this(message,null);}
        Result(String message,String next){this(message,next,null);}
        Result(String message,String next,double[] args){answer=message;proposal=next;extra=args;}
    }
    static Result distinguish(String path,List<String> winners,double[][] tests)throws Exception{
        if(winners.size()<2||winners.size()>8||tests.length>=12)return new Result(MANY);
        List<FunctionProbe059.Function> funcs=new ArrayList<>();
        for(String s:winners)funcs.add(new FunctionProbe059.Function(s,path.toLowerCase(Locale.ROOT).endsWith(".gd")));
        double[] best=null;int worst=Integer.MAX_VALUE,pairs=Integer.MAX_VALUE;
        for(int[] pair:GRID){
            double[] extra=tests[0].length==3?new double[]{pair[0],pair[1],0}:new double[]{pair[0],0};
            boolean valid=true;
            for(double[] row:tests)if(row[0]==extra[0]&&(row.length==2||row[1]==extra[1]))valid=false;
            if(!valid)continue;
            double[] results=new double[funcs.size()];
            try{
                for(int i=0;i<results.length;i++){
                    results[i]=funcs.get(i).call(extra);
                    if(!ExampleMemory059.NUM.matcher(ExampleMemory059.literal(results[i])).matches())valid=false;
                }
            }catch(IOException|ArithmeticException e){continue;}
            if(!valid)continue;Arrays.sort(results);
            List<Integer> sizes=new ArrayList<>();sizes.add(1);
            for(int i=1;i<results.length;i++)if(results[i]-results[i-1]<=1e-6)sizes.set(sizes.size()-1,sizes.get(sizes.size()-1)+1);else sizes.add(1);
            if(sizes.size()==results.length){best=extra;break;}
            if(sizes.size()>1){int max=Collections.max(sizes),score=0;for(int n:sizes)score+=n*n;if(max<worst||max==worst&&score<pairs){best=extra;worst=max;pairs=score;}}
        }
        if(best==null)return new Result(MANY);
        String args=Integer.toString((int)best[0])+(best.length==3?" i "+(int)best[1]:"");
        return new Result("Kilka poprawek pasuje do tych samych wyników w "+path+". "
                +"Jaki powinien być wynik dla "+args+"? Ta próba zawęzi lub rozróżni warianty. "
                +"Napisz „Zapisz wynik [liczba] i dopasuj wzór”. Zapiszę test, a zmianę kodu pokażę do zatwierdzenia.",null,best);
    }
    static String complete(JSONObject prior,String project,String path,String source,String raw,double value)throws Exception{
        if(prior==null||!SCOPE.equals(prior.optString("scope"))||!"project_read".equals(prior.optString("kind"))
                ||!project.equals(prior.optString("project"))||!path.equals(prior.optString("path"))
                ||!ExampleMemory059.digest(source).equals(prior.optString("source"))
                ||!ExampleMemory059.digest(raw).equals(prior.optString("tests")))return null;
        Result again=plan(raw,project,path,source);
        if(again.extra==null||again.proposal!=null)return null;
        double[] extra=again.extra.clone();
        extra[extra.length-1]=value;
        ExampleMemory059.Request add=new ExampleMemory059.Request("save",path,new double[][]{extra});
        return ExampleMemory059.apply(raw,project,add,path,source).updated;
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
        List<String> choices,winners=new ArrayList<>();int before,index=-1;
        if(!f.localExpr.isEmpty()){
            List<LocalChain066.Candidate> variants=LocalChain066.candidates(source,f.gd,ExampleRepair059::candidates);
            choices=new ArrayList<>();before=FunctionProbe059.check(path,source,tests).ok;if(before==tests.length)return new Result(OK);
            for(LocalChain066.Candidate candidate:variants){
                choices.add(candidate.text);
                try{if(FunctionProbe059.check(path,candidate.text,tests).ok==tests.length){winners.add(candidate.text);if(index<0)index=candidate.line;}}catch(IOException|ArithmeticException ignored){}
            }
        }else if(f.branchOp!=null){
            choices=BranchGuard066.candidates(source);before=FunctionProbe059.check(path,source,tests).ok;if(before==tests.length)return new Result(OK);
            String[] rowsText=source.split("\n",-1);for(int i=0;i<rowsText.length;i++)if(BranchGuard066.COND.matcher(rowsText[i].replaceFirst("\r$","")).matches()){index=i;break;}
            boolean uncovered=false;for(String candidate:choices)try{
                FunctionProbe059.Function trial=new FunctionProbe059.Function(candidate,path.toLowerCase(Locale.ROOT).endsWith(".gd"));boolean yes=false,no=false;
                for(double[] row:tests){if(trial.branchTaken(row))yes=true;else no=true;}
                if(FunctionProbe059.check(path,candidate,tests).ok==tests.length){if(yes&&no)winners.add(candidate);else uncovered=true;}
            }catch(IOException|ArithmeticException ignored){}
            if(winners.isEmpty()&&uncovered)return new Result("Potrzebuję zapisanych prób obejmujących obie gałęzie warunku. Nie przygotowałem poprawki.");
        }else{
            String[] lines=source.split("\n",-1);
            Matcher match=null;
            for(int i=0;i<lines.length;i++){
                Matcher part=LINE.matcher(lines[i]);
                if(part.matches()){require(index<0);index=i;match=part;}
            }
            require(index>=0);
            choices=candidates(match.group(2));
            before=FunctionProbe059.check(path,source,tests).ok;
            if(before==tests.length)return new Result(OK);
            for(String changed:choices){
                lines[index]=match.group(1)+changed+match.group(3);
                String candidate=String.join("\n",lines);
                try {
                    if(FunctionProbe059.check(path,candidate,tests).ok!=tests.length)continue;
                }catch(IOException|ArithmeticException e){continue;}
                winners.add(candidate);
            }
        }
        if(winners.isEmpty())return new Result(NONE);
        if(winners.size()>1)return distinguish(path,winners,tests);
        String winner=winners.get(0);
        int n=tests.length;
        return new Result(path+", wiersz "+(index+1)+". Wśród "+choices.size()+" wariantów tylko jeden spełnia zapisane testy. "
                +"Przed zmianą "+before+"/"+n+", po zmianie "+n+"/"+n+". "
                +"Innych danych nie zweryfikowałem. Przejrzyj różnice i zatwierdź zapis.",winner);
    }
}
