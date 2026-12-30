package pl.localagent.ai;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONObject;

public final class TestResearchTrace059 {
    static final String GOOD = "Program wymaga co najmniej 4 GB wolnej pamięci RAM.";
    static final String OTHER = "Bez związku z zapytaniem pozostaje ten obcy akapit.";
    static final String ROOT = "https://example.org";
    static final String FIRST = ROOT + "/a", SECOND = ROOT + "/b", THIRD = ROOT + "/c";

    static class Fixture {
        final List<String> seen = new ArrayList<>(), events = new ArrayList<>(), previews = new ArrayList<>();
        final PublicResearch.Result r;

        Fixture(List<String> urls, PublicResearch.Reader read, Set<String> excluded) throws Exception {
            JSONArray rows = new JSONArray();
            for (String url : urls) rows.put(new JSONObject().put("url", url));
            JSONObject found = new JSONObject().put("links", rows);
            r = PublicResearch.readResults("program RAM", "program RAM", found, events::add,
                    (u,t,b) -> previews.add(b), excluded, u -> { seen.add(u); return read.read(u); });
        }

        Fixture(List<String> urls, PublicResearch.Reader read) throws Exception {
            this(urls, read, Collections.emptySet());
        }
    }

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    static PublicWeb.Page page(String address, String body) throws IOException {
        return PublicWeb.extractPage(address, "<p>" + body + "</p>");
    }

    static void addresses()throws Exception {
        for(String url:Arrays.asList(ROOT, ROOT + "/", "https://Example.org:443/manual",
                ROOT + "/Procent%20i%20%25", ROOT + "/Rozdzia%C5%82", ROOT + "/File%3AWood",
                ROOT + "/folder/file-v1.2.html", ROOT + "/%40types/x")) {
            ensure(PublicResearch.resourceKey(url)!=null, "valid public address excluded");
        }
        for(String url:Arrays.asList("https://@example.org/", "https://:x@example.org", ROOT + ":",
                ROOT + ":0443/", " " + ROOT, ROOT + "?", ROOT + "#", ROOT + "/bad\tpath",
                ROOT + "/control%00", ROOT + "/control%0A", ROOT + "/control%7f", ROOT + "/path%C2%80",
                ROOT + "/path%ZZ", ROOT + "/path%", ROOT + "/path%F0", ROOT + "/path%252E",
                ROOT + "/path%E2%80%AE", ROOT + "/login", ROOT + "/%6cogin", ROOT + "/admin",
                ROOT + "/path%3Fquery", ROOT + "/path%23fragment")) {
            ensure(PublicResearch.resourceKey(url)==null, "ambiguous public address");
        }
        String both="Porownaj strony " + ROOT + " i https://ExAMple.org:443/ na temat program RAM";
        ensure(DirectCompare055.requested(both)[0].isEmpty(), "same resource accepted as two sources");
        String distinct="Porownaj strony " + FIRST + " i " + ROOT + "/A na temat program RAM";
        ensure(FIRST.equals(DirectCompare055.requested(distinct)[0]), "path case lost");
        PublicWeb.Page page=PublicWeb.extractPage(FIRST, "<p>"+GOOD+"</p>"+
            "<a href='/a&#x0a;b'>bad</a><a href='/b%00'>bad</a><a href='/b'>good</a>");
        ensure(page.links.size()==1&&SECOND.equals(page.links.get(0)[0]), "ambiguous links");
    }

    public static void main(String[] args) throws Exception {
        addresses();
        List<String> urls = Arrays.asList(FIRST, SECOND, THIRD);
        Fixture f = new Fixture(urls, u -> {
            if (u.equals(FIRST)) throw new IOException("Private failure");
            return page(u, u.equals(SECOND) ? OTHER : GOOD);
        });
        ensure(f.seen.equals(urls) && f.previews.size()==2, "wrong request count");
        ensure(f.previews.get(0).contains("Próba 2/3 · pominięto")
                && !f.previews.get(0).contains(OTHER), "unrelated text in preview");
        ensure(f.previews.get(1).contains("Próba 3/3 · źródło [S1]")
                && f.previews.get(1).contains(GOOD), "wrong preview reference");
        ensure(f.r.links.length()==1 && f.r.text.contains("[S1] " + THIRD), "wrong link");
        ensure(!f.r.text.contains("Private failure") && !f.events.toString().contains("Private failure"),
                "internal error message");
        ensure(!f.r.readSources.toString().contains("Próba"), "metadata persisted in quote");

        Fixture title = new Fixture(Arrays.asList(FIRST),
                u -> PublicWeb.extractPage(u, "<title>Program RAM</title>"));
        ensure(title.previews.get(0).contains("Brak tekstu do porównania")
                && title.r.links.length()==0 && !title.r.text.contains("[S1]"), "title-only read");

        Fixture canonical = new Fixture(
                Arrays.asList(ROOT, "https://Example.org:443/", ROOT + "/", FIRST, ROOT + "/A"),
                u -> page(u, GOOD));
        ensure(canonical.seen.equals(Arrays.asList(ROOT,FIRST,ROOT + "/A")), "URL identity");
        ensure(canonical.r.links.getString(0).equals(ROOT)
                && canonical.r.links.getString(2).equals(ROOT + "/A"), "original URL");

        Fixture redirect = new Fixture(Arrays.asList(FIRST,SECOND), u -> page(SECOND,GOOD));
        ensure(redirect.seen.equals(Arrays.asList(FIRST)) && redirect.r.links.length()==1
                && redirect.r.links.getString(0).equals(SECOND), "reread redirect");
        Fixture duplicate = new Fixture(Arrays.asList(FIRST,SECOND), u -> page(THIRD,GOOD));
        ensure(duplicate.r.links.length()==1 && duplicate.previews.size()==1
                && duplicate.r.text.contains("powtórzona strona 1"), "duplicate redirect");

        Fixture prior = new Fixture(Arrays.asList(ROOT), u -> {throw new AssertionError("read again");},
                Collections.singleton("https://Example.org:443/"));
        ensure(prior.r.links.length()==0 && prior.r.text.contains("Nie pobierałem"), "known address");
        Fixture wrong = new Fixture(Arrays.asList(FIRST), u -> page("https://example.net/", GOOD));
        ensure(wrong.previews.isEmpty() && wrong.r.links.length()==0
                && !wrong.r.text.contains(GOOD), "unexpected host");
        System.out.println("PASS: preview source labels, URL identity and redirect handling");
    }
}
