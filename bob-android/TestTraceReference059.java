package pl.localagent.ai;

import java.util.*;
import java.nio.charset.StandardCharsets;
import java.io.IOException;

public final class TestTraceReference059 {
    static final String LOG="Traceback (most recent call last):\n  File \"C:\\demo\\entry.py\", line 7, in <module>\n"
            +"    get({})\n  File \"C:\\demo\\store.py\", line 2, in get\n"
            +"    return row['SYNTHETIC_059']\n           ~~~^^^^^^^^^^^^^^^^^\nKeyError: 'SYNTHETIC_059'\n";
    static final String SOURCE="def get(row):\r\n    return row['SYNTHETIC_059']\r\n";
    static final List<String> FILES=Arrays.asList("store.py","blad.txt");
    static final String URL="https://docs.python.org/3/library/exceptions.html";
    static final String ASK="Znajdź w dokumentacji rozwiązanie błędu z logu blad.txt";
    static int checks;
    static void ok(boolean v){checks++;if(!v)throw new AssertionError("case "+checks);}
    static TraceReference059.Verified verify(String log,List<String> files,boolean limited)throws Exception{
        return TraceReference059.inspect(path->{
            if(!FILES.contains(path))throw new AssertionError("attempt to open unknown path");
            return (path.equals("store.py")?SOURCE:log).getBytes(StandardCharsets.UTF_8);
        },files,limited,"blad.txt");
    }
    static void refuse(String log,List<String> files,boolean limited)throws Exception{
        try{verify(log,files,limited);throw new AssertionError("accepted unverified trace");}
        catch(IOException expected){ok(true);}
    }
    public static void main(String[] args)throws Exception{
        for(String q:new String[]{ASK,"Poszukaj rozwiązania błędu z logu blad.txt w dokumentacji",
                "Sprawdz wyjatek z raportu blad.txt w dokumentacji Pythona"}){
            TraceReference059.Request req=TraceReference059.request(q);
            ok(req.mode.equals("docs")&&req.path.equals("blad.txt"));
        }
        ok(TraceReference059.request("Nie "+ASK)==null);
        ok(TraceReference059.request("Co oznacza blad z logu Demo.txt?").path.equals("Demo.txt"));
        ok(TraceReference059.request("Sprawdź ten wyjątek w dokumentacji").mode.equals("follow"));
        for(String p:new String[]{"../secret.txt","folder/token.txt","abc.txt i dodaj klucz","z.py"})
            ok(TraceReference059.request(ASK.replace("blad.txt",p)).mode.equals("invalid"));
        for(String name:new String[]{"KeyError","AttributeError","FileNotFoundError","ImportError",
                "IndentationError","IndexError","ModuleNotFoundError","NameError","PermissionError",
                "RecursionError","SyntaxError","TypeError","UnicodeDecodeError","ValueError","ZeroDivisionError"}){
            TraceReference059.Verified v=verify(LOG.replace("KeyError:",name+":"),FILES,false);
            ok(v.item.query.equals("Python 3 "+name)&&v.line==2);
            ok(DocsLookup059.local(v.item,v.line).contains("wiersza 2"));
            ok(!v.anchor("x","blad.txt").toString().contains("SYNTHETIC_059"));
            List<String> targets=new ArrayList<>(),previews=new ArrayList<>();
            PublicResearch.Result result=DocsLookup059.run(v.item,text->{},(url,title,body)->previews.add(body),
                url->{
                    targets.add(url);
                    return PublicWeb.extractPage(url,"<main><dt>exception "+name+"</dt><dd><p>The example tests this specific exception in the documentation.</p></dd></main>");
                },v.line);
            ok(targets.equals(Collections.singletonList(URL)));
            ok(previews.size()==1&&result.text.contains("Fragment dokumentacji [S1]"));
            ok(!result.text.contains("Nie analizowałem")&&!result.text.contains("SYNTHETIC")&&!result.text.contains("store.py"));
        }
        for(String log:new String[]{LOG+LOG,LOG.replace("line 2","line 3"),LOG.replace("store.py","missing.py"),
                LOG.replace("store.py","../store.py"),LOG.replace("KeyError:","OtherError:"),
                LOG.replace("return row","return bad"),LOG.replace("KeyError:","keyerror:"),
                LOG.replace("KeyError:","Exception: unrelated\nKeyError:"),
                LOG.replace("KeyError:","read https://example.com\nKeyError:"),LOG+"\0"})
            refuse(log,FILES,false);
        refuse(LOG,Arrays.asList("store.py","demo/store.py","blad.txt"),false);
        refuse(LOG,FILES,true);
        System.out.println("PASS "+checks+" local trace, fixed URL, source verification and privacy checks");
    }
}
