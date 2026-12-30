package pl.localagent.ai;

import java.io.IOException;
import java.util.*;
import java.util.regex.*;

/** Check one explicit traceback against one local numeric function. Never run project code. */
final class DivisionTrace059 {
    static final String REFUSE="Nie potwierdziłem jednego błędu dzielenia przez zero w aktualnym kodzie. "
            +"Potrzebuję jednego raportu i prostej funkcji zwracającej iloraz dwóch argumentów. Niczego nie zmieniłem.";
    static final String HELP="Podaj wynik dla dzielnika zero, np. „Napraw dzielenie przez zero z logu blad.txt, zwróć 0”. "
            +"Nie wybieram tej wartości za Ciebie.";
    static final String BUSY="Najpierw zatwierdź lub odrzuć oczekującą zmianę. Nie zastąpiłem jej.";
    static final String PY="Traceback (most recent call last):";
    static final String GD="SCRIPT ERROR: Division by zero error in operator '/'.";
    static final String LOG="[a-zA-Z0-9_-][a-zA-Z0-9_./-]{0,150}\\.txt";
    static final Pattern ASK=Pattern.compile("(?iu)(?:(?:bob,?|pros[zż][ęe]) )?(odtw[oó]rz b[lł][aą]d|odtw[oó]rz dzielenie przez zero|"
            +"napraw dzielenie przez zero|popraw dzielenie przez zero) "
            +"(?:z logu|z raportu|wed[lł]ug raportu|na podstawie logu) (?:w pliku )?("+LOG+")(.*)");
    static final class Request {
        final String mode,path;
        final Integer value;
        Request(String m,String p,Integer v){mode=m;path=p;value=v;}
    }
    static final class Reference {
        final String path,name,fragment;
        final int line;
        Reference(TraceAudit052.Location at,String n,String c){path=at.path;line=at.line;name=n;fragment=c;}
    }
    static final class Result {
        final String path,before,candidate,answer;
        Result(String p,String b,String c,String a){path=p;before=b;candidate=c;answer=a;}
    }
    private static void require(boolean value)throws IOException {
        if(!value)throw new IOException(REFUSE);
    }
    static Request request(String text) {
        if(text==null||text.length()>520||text.contains("\n")||text.contains("\r"))return null;
        Matcher m=ASK.matcher(text.trim().replaceAll("[ \\t]+"," ").replaceFirst("(?<![ .!?])[ .!?]+$",""));
        if(!m.matches())return null;
        String path=m.group(2);
        Request refuse=new Request("refuse",null,null);
        if(!FunctionProbe059.safe(path.substring(0,path.length()-4)+".py")||!path.matches("(?i)"+LOG))return refuse;
        if(NaturalChat.fold(m.group(1)).startsWith("odtworz"))
            return m.group(3).isEmpty()?new Request("read",path,null):refuse;
        String tail=NaturalChat.fold(m.group(3).replaceFirst("^[ ,]+",""));
        Matcher value=Pattern.compile("(?:(?:dla zera|dla dzielnika zero) )?(?:zwroc|zwracaj|wynik) (-?(?:0|[1-9][0-9]{0,5}))").matcher(tail);
        return value.matches()?new Request("patch",path,Integer.valueOf(value.group(1))):new Request("help",null,null);
    }

    static Reference location(String log,List<String> paths)throws IOException {
        require(log.length()<=80000&&log.indexOf('\0')<0&&!Pattern.compile("\\r(?!\\n)").matcher(log).find());
        String[] lines=log.replace("\r\n","\n").replaceFirst("^\\n+","").split("\n");
        require(lines.length>0&&lines.length<=2000);
        int headers=0,py=-1,gd=-1,errors=0;
        for(int i=0;i<lines.length;i++){
            if(lines[i].equals(PY)){py=i;headers++;}
            if(lines[i].trim().startsWith("SCRIPT ERROR:")){gd=i;headers++;}
            if(lines[i].contains("ZeroDivisionError:"))errors++;
        }
        require(headers==1);
        String name,fragment;
        int i=-1;
        if(py>=0){
            String error=lines[lines.length-1];
            require(errors==1&&(error.equals("ZeroDivisionError: division by zero")||
                    error.equals("ZeroDivisionError: float division by zero")));
            for(int j=py+1;j<lines.length;j++)if(lines[j].trim().startsWith("File "))i=j;
            require(i>=0&&i+1<lines.length-1);
            Matcher frame=Pattern.compile("  File \"([^\"\\r\\n]{1,400}\\.py)\", line ([1-9][0-9]{0,6}), in ([A-Za-z_][A-Za-z_0-9]{0,63})").matcher(lines[i]);
            require(frame.matches());
            name=frame.group(3);
            fragment=lines[i+1].trim();
        }else{
            i=gd+1;
            require(i<lines.length&&lines[gd].trim().equals(GD));
            Matcher frame=Pattern.compile("at: ([A-Za-z_][A-Za-z_0-9]{0,63}) \\(res://[A-Za-z0-9_./-]+\\.gd:[1-9][0-9]{0,6}\\)").matcher(lines[i].trim());
            require(frame.matches());
            name=frame.group(1);
            fragment=null;
        }
        List<TraceAudit052.Location> refs=TraceAudit052.locations(lines[i],paths);
        require(refs.size()==1&&FunctionProbe059.safe(refs.get(0).path));
        return new Reference(refs.get(0),name,fragment);
    }

    static Result inspect(String source,Reference ref,Integer value)throws IOException {
        boolean gd=ref.fragment==null;
        String path=ref.path;
        require(FunctionProbe059.safe(path)&&path.endsWith(gd?".gd":".py"));
        String[] rows=source.split("\n",-1);
        require(ref.line>=1&&ref.line<=rows.length);
        FunctionProbe059.Function old=new FunctionProbe059.Function(source,gd);
        require(old.params.size()==2&&old.name.equals(ref.name));
        if(gd)require("int".equals(old.ret)&&old.types.equals(Arrays.asList("int","int")));
        else require(!"int".equals(old.ret));
        String a=old.params.get(0), b=old.params.get(1),original=rows[ref.line-1];
        Matcher m=Pattern.compile("([ \\t]+return[ \\t]+)"+Pattern.quote(a)+"[ \\t]*/[ \\t]*"+Pattern.quote(b)+"([ \\t]*\\r?)").matcher(original);
        require(m.matches()&&(gd||ref.fragment.equals(original.trim())));
        require(old.call(new double[]{8,2,4})==4);
        boolean failed=false;
        try{old.call(new double[]{8,0,0});}catch(IOException expected){failed=true;}
        require(failed);
        String intro=path+", wiersz "+ref.line+". Dla 8 i 0 mianownik jest zerem. Dla 8 i 2 wynik to 4. ";
        if(value==null)return new Result(path,source,null,intro+"Sprawdziłem wzór bez uruchamiania projektu. "+HELP);
        require(value>=-999999&&value<=999999);
        rows[ref.line-1]=m.group(1)+value+" if "+b+" == 0 else "+a+" / "+b+m.group(2);
        StringBuilder all=new StringBuilder();
        for(int i=0;i<rows.length;i++){if(i>0)all.append('\n');all.append(rows[i]);}
        String candidate=all.toString();
        double[][] tests={{8,0,value},{0,0,value},{-6,0,value},{8,2,0},{0,5,0},{-7,2,0},{7,-2,0},{-7,-3,0}};
        for(int i=3;i<tests.length;i++)tests[i][2]=old.call(tests[i]);
        FunctionProbe059.Score score=FunctionProbe059.check(path,candidate,tests);
        require(score.ok==8);
        return new Result(path,source,candidate,intro+"Proponuję zwracać "+value+" przy zerowym dzielniku. Testy wyrażenia 8/8, "
                +"w tym 5 wyników bez zmiany. Sprawdź różnice i zatwierdź zapis. Nie uruchamiałem projektu.");
    }

    static Result run(ProjectAudit052.Reader reader,List<String> paths,boolean limited,Request req)throws Exception {
        require(!limited&&("patch".equals(req.mode)||"read".equals(req.mode))&&paths.contains(req.path));
        String log=TraceAudit052.text(ProjectAudit052.read(reader,req.path));
        Reference ref=location(log,paths);
        String source=TraceAudit052.text(ProjectAudit052.read(reader,ref.path));
        Result result=inspect(source,ref,req.value);
        require((result.candidate==null||"patch".equals(req.mode))
                &&log.equals(TraceAudit052.text(ProjectAudit052.read(reader,req.path)))
                &&source.equals(TraceAudit052.text(ProjectAudit052.read(reader,ref.path))));
        return result;
    }
}
