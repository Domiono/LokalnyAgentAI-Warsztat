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

    public static void main(String[] args) throws Exception {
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
