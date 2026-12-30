package pl.localagent.ai;

import java.io.IOException;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Resolve a local Python traceback. Only a built-in exception name crosses to DocsLookup. */
final class TraceReference059 {
    static final String MISSING="Nie potwierdziłem wyjątku w bieżącym kodzie. Potrzebuję jednego raportu Pythona "
            +"z wierszem źródłowym i rozpoznanym typem wyjątku. Nie wysłałem zapytania.";
    static final String STALE="Raport, kod lub projekt uległ zmianie. Sprawdź log ponownie.";
    static final String NO_PRIOR="Najpierw podaj log, np. „Wyjaśnij błąd z logu blad.txt”.";
    static final String NEXT="Aby sprawdzić opis, napisz „Sprawdź ten wyjątek w dokumentacji”.";
    static final String TRACE="verified_trace059";
    static final Set<String> FOLLOW=new HashSet<>(Arrays.asList("sprawdz ten wyjatek w dokumentacji",
            "sprawdz ten blad w dokumentacji","poszukaj tego bledu w dokumentacji",
            "znajdz rozwiazanie tego bledu w dokumentacji"));
    static final Pattern START=Pattern.compile("(?:(?:prosze|bob,?) )?(?:(wyjasnij|wytlumacz|co oznacza) (?:blad|wyjatek)|"
            +"((?:znajdz|sprawdz|poszukaj|wyszukaj) (?:w dokumentacji(?: pythona)? )?"
            +"(?:rozwiazani[ae] )?(?:blad|bledu|wyjatek|wyjatku))) z (?:logu|raportu) (?:w pliku )?");
    static final Pattern TAIL=Pattern.compile("(?i)(?:^| )("+DivisionTrace059.LOG+")(?: w dokumentacji(?: pythona)?)?$");
    static final Pattern FRAME=Pattern.compile("  File \"([^\"\\r\\n]{1,400}\\.py)\", line ([1-9][0-9]{0,6}), in (?:<module>|[A-Za-z_][A-Za-z_0-9]{0,63})");
    static final Pattern END=Pattern.compile("([A-Z][A-Za-z]{1,31}Error): [^\\r\\n]{1,1024}");

    static final class Request {
        final String mode,path;
        Request(String m,String p){mode=m;path=p;}
    }
    static final class Verified {
        final DocsLookup059.Request item;
        final int line;
        final String stamp;
        Verified(DocsLookup059.Request item,int line,String stamp){this.item=item;this.line=line;this.stamp=stamp;}
        JSONObject anchor(String project,String path)throws JSONException{
            return new JSONObject().put("kind","project_read").put("scope",TRACE)
                    .put("report",path).put("stamp",stamp).put("project",project);
        }
    }
    static Request request(String text){
        if(text==null||text.length()>16000)return null;
        String t=text.trim().replaceAll("[ \\t]+"," ").replaceFirst("(?<![ .?!])[ .?!]+$","");
        String normal=ResearchPolicy.fold(t);
        if(FOLLOW.contains(normal))return new Request("follow",null);
        Matcher m=START.matcher(normal);
        if(!m.lookingAt())return null;
        Matcher tail=TAIL.matcher(t);
        Request invalid=new Request("invalid",null);
        if(!tail.find()||!ResearchPolicy.fold(t.substring(0,tail.start(1))).equals(m.group().trim()))return invalid;
        String path=tail.group(1);
        if(!safe(path))return invalid;
        if(m.group(1)!=null)return t.endsWith(path)?new Request("local",path):invalid;
        return normal.contains("w dokumentacji")?new Request("docs",path):invalid;
    }
    static boolean safe(String path){
        return path!=null&&path.matches("(?i)"+DivisionTrace059.LOG)
                &&FunctionProbe059.safe(path.substring(0,path.length()-4)+".py");
    }
    static void require(boolean valid)throws IOException{
        if(!valid)throw new IOException(MISSING);
    }
    static String read(ProjectAudit052.Reader reader,String path)throws Exception{
        String raw=TraceAudit052.text(ProjectAudit052.read(reader,path));
        require(raw.indexOf('\0')<0&&!Pattern.compile("\\r(?!\\n)").matcher(raw).find());
        return raw;
    }
    static Verified inspect(ProjectAudit052.Reader reader,List<String> files,boolean limited,String path)throws Exception{
        require(safe(path)&&!limited&&files.contains(path));
        String raw=read(reader,path);
        String[] lines=raw.replace("\r\n","\n").replaceFirst("^\\n+","").split("\n");
        require(lines.length>=4&&lines.length<=2000&&lines[0].equals(DivisionTrace059.PY));
        int frame=-1,count=0;
        Pattern other=Pattern.compile("^(?:[A-Za-z_]+Error|[A-Za-z_]*Exception):");
        for(int i=1;i<lines.length-1;i++){
            require(!DivisionTrace059.PY.equals(lines[i])&&!other.matcher(lines[i]).find());
            if(lines[i].trim().startsWith("File ")){frame=i;count++;}
        }
        Matcher end=END.matcher(lines[lines.length-1]);
        require(end.matches());
        DocsLookup059.Request item=DocsLookup059.request("Wyjaśnij "+end.group(1)+" w Pythonie");
        require(item!=null&&item.name.equals(end.group(1)));
        require(frame>=0&&count<=100&&FRAME.matcher(lines[frame]).matches()
                &&frame+1<lines.length-1&&lines[frame+1].startsWith("    "));
        for(int i=frame+2;i<lines.length-1;i++)require(lines[i].matches("[ \\t~^]+"));
        List<TraceAudit052.Location> hits=TraceAudit052.locations(lines[frame],files);
        require(hits.size()==1);
        TraceAudit052.Location hit=hits.get(0);
        require(FunctionProbe059.safe(hit.path)&&hit.path.endsWith(".py"));
        String source=read(reader,hit.path);
        String[] code=source.replace("\r\n","\n").split("\n",-1);
        String fragment=lines[frame+1].trim();
        require(hit.line>=1&&hit.line<=code.length&&!fragment.isEmpty()&&fragment.length()<=600
                &&!fragment.startsWith("#")&&fragment.equals(code[hit.line-1].trim()));
        require(raw.equals(read(reader,path))&&source.equals(read(reader,hit.path)));
        String stamp=ExampleMemory059.digest(path+"\n"+ExampleMemory059.digest(raw)+"\n"+hit.path+"\n"+ExampleMemory059.digest(source));
        return new Verified(item,hit.line,stamp);
    }
}
