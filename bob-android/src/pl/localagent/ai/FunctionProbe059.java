package pl.localagent.ai;

import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.*;
import java.util.regex.*;

/** Numeric example evaluator. Reads one return, never compiles or runs a project. */
final class FunctionProbe059 {
    static final String UNSUPPORTED="Nie mogę sprawdzić tego przykładu. Obsługuję proste obliczenia: do trzech zmiennych lub jedno porównanie z gałęziami return w pliku .py lub .gd. Nie uruchomiłem projektu.";
    static final String HELP="Podaj od 1 do 12 prób. Przykład „Przetestuj funkcję w pliku cena.py dla 100 i 20 wynik 80 oraz 50 i 10 wynik 45”.";
    static final String STALE="Plik zmienił się od przygotowania poprawki. Pomiń ją i przygotuj nową.";
    static final String NO_PATCH="Wybierz jedną aktualną poprawkę w pliku .py lub .gd.";
    static final String NUMBER="(-?[0-9]{1,8}(?:[.,][0-9]{1,6})?)";
    static final String NAME="[A-Za-z_][A-Za-z_0-9]{0,47}";
    static final String PATH="[A-Za-z0-9_-][A-Za-z0-9_./-]{0,155}\\.(?:py|gd)";
    static final Pattern EXAMPLE=Pattern.compile(NUMBER+"(?:\\s+i\\s+"+NUMBER+")?\\s*(?:->|=>|→|wynik|oczekuje|ma dac|powinno byc)\\s*"+NUMBER);
    static final Pattern ASK=Pattern.compile("(?iu)(?:(?:bob,?|pros[zż][ęe]) )*(?:przetestuj|testuj|sprawd[zź]) (funkcj[ęe](?: w(?: pliku)?)?|poprawk[ęe])(?: ("+PATH+"))? dla (.*)");
    static final Pattern TOKEN=Pattern.compile("[0-9]{1,12}(?:\\.[0-9]{1,9})?|"+NAME+"|[-+*/(),]");
    static final Set<String> RESERVED=new HashSet<>(Arrays.asList(
            ("int float self super pass var const return func extends def import if else elif for in as "
           + "or and not while match setget break continue await async lambda class yield from is global "
           + "True False None true false null assert raise try except finally del with nonlocal min max clampf maxi").split(" ")));

    static final class Request {
        final String kind,path;
        final double[][] examples;
        Request(String k,String p,double[][] e){kind=k;path=p;examples=e;}
    }

    static boolean safe(String path) {
        if(path==null||!path.matches("(?i)"+PATH)||path.matches("(?i).*(secret|credential|password|token|private_key).*"))return false;
        for(String part:path.split("/",-1))if(part.isEmpty()||part.startsWith("."))return false;
        return true;
    }

    static Request request(String text) {
        if(text==null||text.length()>1200||text.contains("\n"))return null;
        String t=text.trim().replaceAll("[ \\t]+"," ").replaceFirst("(?<![ .!?])[ .!?]+$","");
        Matcher m=ASK.matcher(t);
        if(!m.matches())return null;
        boolean patch=NaturalChat.fold(m.group(1)).equals("poprawke");
        String path=m.group(2);
        String[] cases=NaturalChat.fold(m.group(3)).split("\\s*(?:;|\\boraz\\b)\\s*",-1);
        Request help=new Request("help",null,null);
        if(cases.length<1||cases.length>12||((!patch||path!=null)&&!safe(path)))return help;
        double[][] rows=new double[cases.length][];
        for(int i=0;i<cases.length;i++) {
            Matcher ex=EXAMPLE.matcher(cases[i]);
            if(!ex.matches())return help;
            rows[i]=new double[ex.group(2)==null?2:3];
            int j=0;
            for(int k=1;k<=3;k++)if(ex.group(k)!=null)rows[i][j++]=Double.parseDouble(ex.group(k).replace(',','.'));
        }
        return new Request(patch?"patch":"file",path,rows);
    }

    private static void require(boolean value)throws IOException {
        if(!value)throw new IOException(UNSUPPORTED);
    }

    static final class ZeroDivisor extends IOException {}
    static final class NumberValue {
        final double v;
        final boolean whole;
        NumberValue(double value,boolean integer)throws IOException {
            require(Double.isFinite(value)&&Math.abs(value)<=1e12&&(!integer||(long)value==value));
            v=value;whole=integer;
        }
    }

    static final class Expression {
        final List<String> tokens=new ArrayList<>();
        final boolean gd;
        int i;
        Map<String,NumberValue> values;
        Expression(String body,boolean gd)throws IOException {
            this.gd=gd;
            require(body.length()>0&&body.length()<=512&&!body.contains("--")&&!body.contains("++")&&!body.contains("//"));
            Matcher matcher=TOKEN.matcher(body);
            for(int at=0;at<body.length();) {
                char c=body.charAt(at);
                if(c==' '||c=='\t'){at++;continue;}
                require(matcher.region(at,body.length()).lookingAt()&&tokens.size()<100);
                tokens.add(matcher.group());
                at=matcher.end();
            }
        }
        boolean take(String wanted) {
            if(i<tokens.size()&&tokens.get(i).equals(wanted)){i++;return true;}
            return false;
        }
        NumberValue atom(int depth)throws IOException {
            require(depth<=16&&i<tokens.size());
            if(take("-")){
                NumberValue n=atom(depth+1);
                return new NumberValue(-n.v,n.whole);
            }
            if(take("(")){
                NumberValue n=expr(depth+1);
                require(take(")"));return n;
            }
            String token=tokens.get(i++);
            if(values.containsKey(token))return values.get(token);
            if(Character.isDigit(token.charAt(0))){
                require(token.length()==1||token.charAt(0)!='0'||token.charAt(1)=='.');
                return new NumberValue(Double.parseDouble(token),!token.contains("."));
            }
            require((gd?(token.equals("maxi")||token.equals("clampf")):(token.equals("min")||token.equals("max")))&&take("("));
            NumberValue a=expr(depth+1);
            require(take(","));
            NumberValue b=expr(depth+1),n;
            if(token.equals("clampf")){
                require(take(","));
                NumberValue c=expr(depth+1);
                require(b.v<=c.v);
                n=new NumberValue(Math.max(b.v,Math.min(a.v,c.v)),false);
            } else {
                require(!token.equals("maxi")||(a.whole&&b.whole));
                n=(token.equals("min")?a.v<=b.v:a.v>=b.v)?a:b;
            }
            require(take(")"));
            return n;
        }
        NumberValue product(int depth)throws IOException {
            NumberValue v=atom(depth);
            while(true){
                if(take("*")){
                    NumberValue w=atom(depth);
                    v=new NumberValue(v.v*w.v,v.whole&&w.whole);
                } else if(take("/")){
                    NumberValue w=atom(depth);
                    if(w.v==0)throw new ZeroDivisor();
                    boolean integer=gd&&v.whole&&w.whole;
                    v=new NumberValue(integer?(long)v.v/(long)w.v:v.v/w.v,integer);
                } else return v;
            }
        }
        NumberValue expr(int depth)throws IOException {
            NumberValue v=product(depth);
            while(true){
                int sign;
                if(take("+"))sign=1;
                else if(take("-"))sign=-1;
                else return v;
                NumberValue w=product(depth);
                v=new NumberValue(v.v+sign*w.v,v.whole&&w.whole);
            }
        }
        NumberValue evaluate(Map<String,NumberValue> scope)throws IOException {
            values=scope;
            i=0;
            NumberValue n=expr(0);
            require(i==tokens.size());
            return n;
        }
    }

    static final class Function {
        final boolean gd;
        final String ret;
        final Expression expression;
        final Expression branchLeft,branchRight,branchYes;final String branchOp;
        final List<String> localNames=new ArrayList<>(),localTypes=new ArrayList<>();final List<Expression> localExpr=new ArrayList<>();
        final Integer fallback;
        final String name;
        final List<String> params=new ArrayList<>(),types=new ArrayList<>();
        Function(String source, boolean gd)throws IOException {
            this.gd=gd;
            require(source!=null&&source.length()<=12000&&!Pattern.compile("[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f]|\\r(?!\\n)").matcher(source).find());
            String[] lines=source.split("\n",-1);
            require(lines.length<=100);
            List<String> rows=new ArrayList<>();
            for(String line:lines){
                if(line.trim().isEmpty()||line.trim().startsWith("#"))continue;
                int end=line.length();
                while(end>0&&" \t\r".indexOf(line.charAt(end-1))>=0)end--;
                rows.add(line.substring(0,end));
            }
            if(gd)require(!rows.isEmpty()&&rows.remove(0).equals("extends RefCounted"));
            String[] branch=BranchGuard066.parse(rows);LocalChain066.Chain chain=LocalChain066.parse(rows,gd);require(rows.size()==2||branch!=null||chain!=null);
            Matcher header=Pattern.compile((gd?"func":"def")+"[ \\t]+("+NAME+")\\(([^()]{1,180})\\)(?:[ \\t]*->[ \\t]*(int|float))?[ \\t]*:").matcher(rows.get(0));
            Matcher body=Pattern.compile("[ \\t]+return[ \\t]+(.+)").matcher(rows.get(1));
            require(header.matches()&&(branch!=null||chain!=null||body.matches())&&(!gd||header.group(3)!=null));
            ret=header.group(3);
            name=header.group(1);
            Set<String> used=new HashSet<>(RESERVED);
            require(used.add(header.group(1)));
            for(String arg:header.group(2).split(",",-1)){
                Matcher m=Pattern.compile("("+NAME+")(?:[ \\t]*:[ \\t]*(int|float))?").matcher(arg.trim());
                require(m.matches()&&used.add(m.group(1))&&(!gd||m.group(2)!=null));
                params.add(m.group(1));
                types.add(m.group(2));
            }
            require(params.size()>=1&&params.size()<=2);
            if(chain!=null){
                branchLeft=null;branchRight=null;branchYes=null;branchOp=null;fallback=null;
                Set<String> allowed=new HashSet<>(params);
                for(String[] local:chain.locals){
                    String name=local[0];require(used.add(name));Expression expr=new Expression(local[2],gd);require(BranchGuard066.validTokens(expr.tokens,allowed,gd));
                    localNames.add(name);localTypes.add(local[1]);localExpr.add(expr);allowed.add(name);
                }
                expression=new Expression(chain.ret,gd);require(BranchGuard066.validTokens(expression.tokens,allowed,gd));
                return;
            }
            if(branch!=null){
                branchLeft=new Expression(branch[0],gd);branchOp=branch[1];branchRight=new Expression(branch[2],gd);branchYes=new Expression(branch[3],gd);expression=new Expression(branch[4],gd);fallback=null;
                Set<String> allowed=new HashSet<>(params);
                for(Expression ex:Arrays.asList(branchLeft,branchRight,branchYes,expression))require(BranchGuard066.validTokens(ex.tokens,allowed,gd));
                return;
            }
            branchLeft=null;branchRight=null;branchYes=null;branchOp=null;
            Matcher guard=Pattern.compile("(-?(?:0|[1-9][0-9]{0,5})) if ("+NAME+") == 0 else ("+NAME+") / ("+NAME+")").matcher(body.group(1));
            if(guard.matches()){
                require(params.size()==2&&params.get(0).equals(guard.group(3))
                        &&params.get(1).equals(guard.group(2))&&params.get(1).equals(guard.group(4)));
                fallback=Integer.valueOf(guard.group(1));
                expression=new Expression(guard.group(3)+" / "+guard.group(4),gd);
            } else {
                fallback=null;
                expression=new Expression(body.group(1),gd);
            }
        }
        boolean branchTaken(double[] example)throws IOException{
            require(branchOp!=null&&example.length==params.size()+1);
            Map<String,NumberValue> scope=new HashMap<>();
            for(int i=0;i<params.size();i++)scope.put(params.get(i),new NumberValue(example[i],gd&&"int".equals(types.get(i))));
            return BranchGuard066.compare(branchLeft.evaluate(scope).v,branchOp,branchRight.evaluate(scope).v);
        }
        double call(double[] example)throws IOException {
            require(example.length==params.size()+1);
            Map<String,NumberValue> scope=new HashMap<>();
            for(int i=0;i<params.size();i++)scope.put(params.get(i),new NumberValue(example[i],gd&&"int".equals(types.get(i))));
            if(fallback!=null&&example[1]==0)return fallback;
            for(int i=0;i<localNames.size();i++){
                NumberValue value=localExpr.get(i).evaluate(scope);String kind=localTypes.get(i);require(!gd||!"int".equals(kind)||value.whole);
                scope.put(localNames.get(i),"float".equals(kind)?new NumberValue(value.v,false):value);
            }
            NumberValue value=(branchOp!=null&&branchTaken(example)?branchYes:expression).evaluate(scope);
            require(!gd||!"int".equals(ret)||value.whole);
            return value.v;
        }
    }
    static String fmt(double value) {
        return BigDecimal.valueOf(value).setScale(9,RoundingMode.HALF_UP).stripTrailingZeros().toPlainString().replace('.',',');
    }
    static final class Score {
        int ok;
        List<String> errors=new ArrayList<>();
    }
    static Score check(String path,String source,double[][] examples)throws IOException {
        require(safe(path)&&examples!=null&&examples.length>=1&&examples.length<=12);
        Function f=new Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));
        Score score=new Score();
        for(double[] row:examples) {
            double got,expected=row[row.length-1];
            try{got=f.call(row);}catch(ZeroDivisor e){if(f.branchOp==null&&f.localExpr.isEmpty())throw e;score.errors.add("Dzielenie przez zero w obliczeniu.");continue;}
            if(Math.abs(got-expected)<=1e-8)score.ok++;
            else score.errors.add("Dla "+fmt(row[0])+(row.length==3?" i "+fmt(row[1]):"")+" wynik "+fmt(got)+", oczekiwano "+fmt(expected)+".");
        }
        return score;
    }
    static String verify(String kind,String path,String old,String replacement)throws IOException {
        double[][] rows;
        switch(kind){
            case "alpha":rows=new double[][]{{-2,0},{.25,.25},{1,1},{3,1}};break;
            case "stock":rows=new double[][]{{8,2,6},{2,8,0},{0,1,0},{8,0,8}};break;
            case "percent":rows=new double[][]{{100,20,80},{200,10,180},{10,0,10},{10,100,0},{50,12.5,43.75}};break;
            case "mean":rows=new double[][]{{8,2,5},{10,0,5},{-8,2,-3},{1.5,2.5,2},{0,0,0}};break;
            default:throw new IOException(UNSUPPORTED);
        }
        Score before=check(path,old,rows),after=check(path,replacement,rows);
        require(!before.errors.isEmpty()&&after.errors.isEmpty());
        return " Testy wyrażenia przed zmianą "+before.ok+"/"+rows.length+", po zmianie "+after.ok+"/"+rows.length+".";
    }
    static String report(String path,String source,Request request)throws IOException {
        Score score=check(path,source,request.examples);
        StringBuilder text=new StringBuilder("patch".equals(request.kind)?"Propozycja ":"Plik ");
        text.append(path).append(". Testy wyrażenia ").append(score.ok).append("/").append(request.examples.length).append(".");
        for(int i=0;i<Math.min(3,score.errors.size());i++)text.append("\n").append(score.errors.get(i));
        return text.append("\nPoliczyłem sam wzór z return. Nie uruchamiałem projektu.").toString();
    }
}
