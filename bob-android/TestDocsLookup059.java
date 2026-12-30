package pl.localagent.ai;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public final class TestDocsLookup059 {
    static final String LIBRARY = "https://docs.python.org/3/library/exceptions.html";
    static final String BUILTINS = "https://docs.python.org/3/builtins/exceptions.html";
    static final String DESCRIPTION = "A requested key in a mapping cannot be found in this test example.";
    static final String[] NAMES = {"AttributeError","FileNotFoundError","ImportError","IndentationError",
        "IndexError","KeyError","ModuleNotFoundError","NameError","PermissionError","RecursionError",
        "SyntaxError","TypeError","UnicodeDecodeError","ValueError","ZeroDivisionError"};

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    static PublicWeb.Page sample(String name, String url) throws Exception {
        String html = "<title>Test</title><main><p>Unrelated introduction about KeyError, not the definition.</p>"
            + "<dt>exception <strong>" + name + "</strong> ¶</dt>"
            + "<dd><p hidden>Do not use hidden page content as evidence.</p>"
            + "<p>" + DESCRIPTION + "</p></dd></main>";
        return PublicWeb.extractPage(url, html);
    }

    public static void main(String[] args) throws Exception {
        for (String[] row : new String[][] {
            {"Co oznacza błąd KeyError w Pythonie?", "Python 3 KeyError"},
            {"Jak naprawić TypeError w Pythonie 3.12?", "Python 3.12 TypeError"},
            {"Proszę sprawdź w dokumentacji Pythona 3.10 wyjątek IndexError.", "Python 3.10 IndexError"},
            {"Sprawdz ModuleNotFoundError w dokumentacji Pythona", "Python 3 ModuleNotFoundError"}
        }) {
            DocsLookup059.Request req = DocsLookup059.request(row[0]);
            ensure(req != null && req.query.equals(row[1]), row[0]);
        }
        for (String input : new String[]{
            "Co oznacza KeyError?", "Nie sprawdzaj KeyError w dokumentacji Pythona",
            "Sprawdz nieznanyblad w dokumentacji Pythona", "Napraw projekt test.py",
            "Co oznacza KeyError w Pythonie? token: prywatny",
            "Co oznacza ValueError w Pythonie 3.12/private",
            "Jak naprawić KeyError w Pythonie\nTraceback (most recent call last):",
            "Co oznacza błąd KeyError w Pythonie 3.12.1?", "Co oznacza TypeError w JavaScript?", null
        }) ensure(DocsLookup059.request(input) == null, input);
        DocsLookup059.Request item = DocsLookup059.request("Co oznacza KeyError w Pythonie?");
        for (String url : Arrays.asList(LIBRARY, BUILTINS)) {
            List<String> seen = new ArrayList<>(), preview = new ArrayList<>(), progress = new ArrayList<>();
            PublicResearch.Result r = DocsLookup059.run(item, progress::add,
                    (u,t,b) -> preview.add(u + ":" + t + ":" + b),
                    target -> { seen.add(target); return sample("KeyError", url); });
            ensure(seen.equals(Arrays.asList(LIBRARY)), "unexpected request");
            ensure(r.links.length() == 1 && r.links.getString(0).equals(url), "single link");
            ensure(r.text.contains("[S1] " + url) && r.text.contains("Wskazówka lokalna")
                && r.text.contains(DESCRIPTION) && !r.text.contains("Unrelated")
                && !r.text.contains("hidden"), "missing evidence");
            ensure(preview.equals(Arrays.asList(url + ":Python 3 KeyError:" + DESCRIPTION)), "preview");
            ensure(progress.size() == 2, "progress");
            ensure(r.readSources.getJSONObject(0).getJSONArray("excerpts").length() == 2, "saved");
        }
        DocsLookup059.Request v = DocsLookup059.request("Jak naprawić KeyError w Pythonie 3.12?");
        for (PublicWeb.Page wrong : Arrays.asList(sample("KeyError", LIBRARY),
                sample("KeyError","https://docs.python.org/3.12/reference/other.html"),
                sample("ValueError","https://docs.python.org/3.12/library/exceptions.html"),
                sample("KeyError","https://docs.example.org/3.12/library/exceptions.html"))) {
            PublicResearch.Result r = DocsLookup059.run(v,m->{},(u,t,b)->{},u->wrong);
            ensure(r.links.length() == 0 && !r.text.contains("[S1]"), "invalid source");
        }
        PublicResearch.Result failure = DocsLookup059.run(item,m->{},(u,t,b)->{},u->{
            throw new IOException("private diagnostic");
        });
        ensure(failure.links.length()==0 && failure.text.contains("Wskazówka lokalna")
            && !failure.text.contains("private diagnostic"), "failure");
        List<String> late=new ArrayList<>(Collections.nCopies(299,"intro"));
        late.add("exception KeyError ¶");
        late.add(DESCRIPTION);
        ensure(DocsLookup059.passage(late, "KeyError").isEmpty(), "row limit");
        for (String name : NAMES) {
            DocsLookup059.Request req = DocsLookup059.request("Co oznacza błąd " + name + " w Pythonie?");
            PublicResearch.Result r = DocsLookup059.run(req,m->{},(u,t,b)->{},u->sample(name, BUILTINS));
            ensure(r.links.length() == 1, name);
        }
        System.out.println("PASS: Python docs, 15 exceptions, visible definition, exact host/version, offline fallback");
    }
}
