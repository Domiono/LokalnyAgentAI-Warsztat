package pl.localagent.ai;

import java.io.IOException;
import java.util.Arrays;

public final class TestResearchRead059 {
    static final String URL = "https://example.org/bob-a";
    static final String TEXT = "Program wymaga co najmniej 4 GB wolnej pamięci RAM.";
    static final String BAD = "BŁĄD. Program wymaga co najmniej 99 GB wolnej pamięci RAM.";

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    static void inlineText() throws Exception {
        for (String[] pair : new String[][]{
            {"Błąd <code>Key<b>Er</b>ror</code> pojawia się przy braku klucza.",
             "Błąd KeyError pojawia się przy braku klucza."},
            {"Program wymaga <strong>4</strong>,<em>5</em>&nbsp;<b>GB</b> wolnej pamięci.",
             "Program wymaga 4,5 GB wolnej pamięci."},
            {"Wskaźnik wyniósł <b>−</b><i>8</i><span>%</span> podczas próby.",
             "Wskaźnik wyniósł −8% podczas próby."},
            {"Po zmianie limit wynosi <span>1</span>&#8239;<span>024</span> PLN.",
             "Po zmianie limit wynosi 1 024 PLN."},
            {"W dokumentacji użyto <code>path</code>.<code>join</code>(<i>name</i>).",
             "W dokumentacji użyto path.join(name)."},
            {"Błąd dotyczy <strong>klucza</strong> <i>albo</i>\n\t  nazwy <b>pliku</b>.",
             "Błąd dotyczy klucza albo nazwy pliku."},
            {"Nazwa produktu to <span>Plik</span><span>2026</span> oraz <span>Plik</span> <b>2027</b>.",
             "Nazwa produktu to Plik2026 oraz Plik 2027."},
            {"Czy <i>użytkownik</i> ma prawa do odczytu <kbd>plików</kbd>?",
             "Czy użytkownik ma prawa do odczytu plików?"},
        }) {
            PublicWeb.Page page = PublicWeb.extractPage(URL, "<p>" + pair[0] + "</p>");
            ensure(page.body.equals(Arrays.asList(pair[1])), "incorrect spaces " + page.body);
        }
        PublicWeb.Page page = PublicWeb.extractPage(URL, "<h1>Key<b>Error</b></h1><p>" + TEXT
            + "</p><a href='/valid'>Słow<b>nik</b><br>Python</a>");
        ensure(page.excerpts.contains("KeyError"), "heading formatting");
        ensure(page.links.size() == 1 && "Słownik Python".equals(page.links.get(0)[1]), "link label");
    }

    public static void main(String[] args) throws Exception {
        inlineText();
        PublicWeb.Page page = PublicWeb.extractPage(URL, "<p>" + TEXT + "</p>");
        ensure(page.body.equals(Arrays.asList(TEXT)), "missing first paragraph: " + page.body);
        for (String attr : Arrays.asList("hidden", "aria-hidden='true'",
                "style='display: none'", "style='visibility: hidden'")) {
            String secret = "<div " + attr + "><a href='/bad'>BŁĄD</a><p>" + BAD + "</p></div>";
            page = PublicWeb.extractPage(URL, "<title>QA</title>" + secret + "<p>" + TEXT + "</p>");
            ensure(page.body.equals(Arrays.asList(TEXT)), attr + ": " + page.body);
            ensure(!page.text.contains("BŁĄD") && !page.excerpts.toString().contains("BŁĄD")
                && page.links.isEmpty(), attr + ": " + page.text);
            page = PublicWeb.extractPage(URL, "<title>QA</title>" + secret);
            ensure(page.body.isEmpty() && !page.text.contains("BŁĄD"), attr + ": hidden fallback");
        }
        page = PublicWeb.extractPage(URL, "<title>QA</title><h2>" + BAD + "</h2><p>" + TEXT + "</p>");
        ensure(page.body.equals(Arrays.asList(TEXT)), "headings are not evidence: " + page.body);
        page = PublicWeb.extractPage(URL, "<main><div>" + TEXT + "</div></main>"
            + "<a href='/valid'>Valid link</a><script>" + BAD + "</script>");
        ensure(page.links.size() == 1 && page.links.get(0)[0].endsWith("/valid"), "same origin");
        ensure(page.body.equals(Arrays.asList(TEXT)) && !page.text.contains("BŁĄD"), "visible main");
        try {
            PublicWeb.extractPage(URL, "<p hidden>" + BAD + "</p>");
            throw new AssertionError("hidden-only page");
        } catch (IOException expected) {}
        System.out.println("PASS: titleless page, hidden content and links, heading vs actual paragraph");
    }
}
