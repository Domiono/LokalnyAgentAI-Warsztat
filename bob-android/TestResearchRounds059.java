package pl.localagent.ai;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONObject;

/** Real extractors on controlled addresses, no connection or device storage. */
public final class TestResearchRounds059 {
    static final String QUERY = "program RAM";
    static final String META = "Program wymaga 99 GB wolnej pamięci RAM według samego nagłówka.";
    static final String ADDRESS = "https://example.org/strona-";

    static String sentence(int number) {
        return "Program wymaga " + number + " GB wolnej pamięci RAM podczas pracy.";
    }

    static JSONObject page(int... numbers) throws Exception {
        JSONArray rows = new JSONArray();
        for (int n : numbers) {
            rows.put(new JSONObject().put("url", ADDRESS + n).put("snippet", META)
                .put("label", "Pozycja " + n));
        }
        return new JSONObject().put("kind", "search").put("query", QUERY)
            .put("provider", "fixture").put("links", rows);
    }

    static void ensure(boolean ok, String detail) {
        if (!ok) throw new AssertionError(detail);
    }

    static void sources(JSONObject anchor, int[] expected, List<Long> times) throws Exception {
        List<SourceLinks053.Link> links = SourceLinks053.verified(anchor);
        ensure(links.size() == expected.length, "visible source count");
        JSONArray rows = anchor.getJSONArray("read_sources");
        ensure(rows.length() == expected.length, "saved source count");
        for (int index = 0; index < expected.length; index++) {
            int n = expected[index];
            JSONObject row = rows.getJSONObject(index);
            SourceLinks053.Link link = links.get(index);
            ensure(link.number == index+1 && link.url.equals(ADDRESS + n), "source order");
            ensure(ResearchAudit059.quoted(row).equals(Collections.singletonList(sentence(n))), "citation text");
            if (times != null) ensure(times.get(index) == row.getLong("read_at_epoch_ms"), "time changed");
            for (String quote : Arrays.asList(sentence(n), META, sentence(n + 1))) {
                ResearchAudit059.Request query = ResearchAudit059.request(
                    "Sprawdź cytat S" + (index + 1) + ": " + quote);
                ResearchAudit059.Result answer = ResearchAudit059.result(anchor, query);
                ensure(answer.anchor == anchor, "lost context");
                ensure(answer.answer.contains(quote.equals(sentence(n)) ?
                    "Znalazłem ten cytat" : "Nie znalazłem tego cytatu"), "incorrect citation");
            }
        }
    }

    static void priorOnly(JSONObject exhausted) throws Exception {
        String snapshot = exhausted.toString();
        for (String prompt : Arrays.asList("Czy źródła S3 i S1 się zgadzają?", "Sprawdź cytat S1: " + sentence(3))) {
            ResearchAudit059.Result result = ResearchAudit059.result(exhausted, ResearchAudit059.request(prompt));
            ensure(result.anchor == exhausted && snapshot.equals(exhausted.toString()), "lost prior rounds");
            ensure(result.answer.contains("nie było nowego odczytu")
                && result.answer.contains("Podsumuj wszystkie znalezione źródła")
                && !result.answer.contains("https:") && !result.answer.contains("GB")
                && SourceLinks053.verified(exhausted).isEmpty(), "older source presented as new");
        }
        ResearchAudit059.Request review = ResearchAudit059.request("Oceń wiarygodność źródeł");
        JSONObject first = new JSONObject(snapshot).put("research_round", 2);
        for (String key : Arrays.asList("research_all", "research_seen")) {
            JSONArray previous = exhausted.getJSONArray(key);
            first.put(key, new JSONArray().put(previous.get(0)).put(previous.get(1)).put(previous.get(2)));
        }
        ensure(ResearchAudit059.result(first, review).anchor == first, "empty second round");
        for (Object[] change : new Object[][]{
                {"research_round", 1}, {"research_round", 2}, {"research_round", 3.0},
                {"research_query", null}, {"research_query", "password test"},
                {"research_bundle", true}, {"research_direct", new JSONArray()},
                {"research_seen", new JSONArray().put(ADDRESS + 1)}, {"sources", null},
                {"read_sources", new JSONArray().put(new JSONObject())}, {"research_all", new JSONArray()}}) {
            JSONObject invalid = new JSONObject(snapshot).put((String)change[0], change[1]);
            ensure(ResearchAudit059.result(invalid, review).anchor == null, "kept malformed prior data");
        }
        JSONObject bad = new JSONObject(first.toString());
        bad.getJSONArray("research_all").getJSONObject(0).remove("citation_indexes");
        ensure(ResearchAudit059.result(bad, review).anchor == null, "kept unmarked prior excerpts");
    }

    public static void main(String[] args) throws Exception {
        int[] chosen = ResearchSelect059.request("Przeczytaj wyniki 3, 1 i 2");
        JSONObject first = ResearchSelect059.saved(page(1,2,3,4,5), chosen);
        JSONObject[] pages = {first, page(1,3,4,5,6), page(2,6,7,8,9)};
        int[][] parts = {{3,1,2}, {4,5,6}, {7,8,9}};
        int[] all = {3,1,2,4,5,6,7,8,9};
        JSONObject anchor = null;
        List<Integer> reads = new ArrayList<>();
        List<Long> times = new ArrayList<>();
        for (int i = 0; i < pages.length; i++) {
            Set<String> seen = anchor == null ? Collections.emptySet() : ResearchMore054.saved(anchor).seen;
            PublicResearch.Result result = PublicResearch.readResults(QUERY, QUERY, pages[i],
                s -> {}, (u,t,p) -> {}, seen, url -> {
                    int n = Integer.parseInt(url.substring(ADDRESS.length()));
                    reads.add(n);
                    String html = "<title>" + META + "</title><p>" + sentence(n) + "</p>";
                    String encoding = new String[]{"UTF-8", "windows-1250", "ISO-8859-2"}[n % 3];
                    return PublicWeb.extractDocument(url, html.getBytes(encoding), "text/html; charset=" + encoding);
                });
            anchor = ResearchMore054.anchor(QUERY, result, seen, i + 1,
                anchor == null ? null : anchor.getJSONArray("research_all"));
            // Simulate persistence in the app's JSON history.
            anchor = new JSONObject(anchor.toString());
            sources(anchor, parts[i], null);
            ResearchAudit059.Result pair = ResearchAudit059.result(anchor,
                ResearchAudit059.request("Czy źródła S3 i S1 się zgadzają?"));
            ensure(pair.anchor == anchor && !pair.answer.contains(META)
                && pair.answer.contains("[S3] " + parts[i][2] + " GB, [S1] " + parts[i][0] + " GB"),
                "comparison from wrong round");
            ensure(ResearchMore054.saved(anchor).round == i + 1, "round number");
            ensure(anchor.getJSONArray("research_all").length() == (i+1)*3, "missing older sources");
            for (int j = 0; j < 3; j++) {
                int n = parts[i][j];
                times.add(result.readSources.getJSONObject(j).getLong("read_at_epoch_ms"));
                String prefix = "[S" + (j + 1) + "] ";
                ensure(result.text.contains(prefix + ADDRESS + n), "answer link");
                ensure(result.text.contains(prefix + "„" + sentence(n) + "”"), "answer quote");
            }
        }
        ensure(reads.equals(Arrays.asList(3,1,2,4,5,6,7,8,9)), "repeated or different read");
        ResearchMore054.Prior prior = ResearchMore054.saved(anchor);
        ensure(prior.round == ResearchMore054.MAX_ROUNDS, "incorrect round limit");
        JSONObject exhausted = ResearchMore054.anchor(QUERY,
            new PublicResearch.Result("", new JSONArray(), new JSONArray()), prior.seen, prior.round,
            anchor.getJSONArray("research_all"));
        ensure(exhausted.getJSONArray("read_sources").length() == 0, "stale source from last round");
        priorOnly(exhausted);
        JSONArray history = new JSONArray().put(new JSONObject().put("role", "assistant")
            .put("anchor", exhausted));
        for (ResearchBundle054.Result summary : Arrays.asList(
                ResearchBundle054.combine(exhausted), ResearchResume054.latest(history))) {
            sources(summary.evidence, all, times);
            ResearchAudit059.Result pair = ResearchAudit059.result(summary.evidence,
                ResearchAudit059.request("Porównaj wiarygodność S9 i S1"));
            ensure(pair.anchor == summary.evidence && pair.answer.contains("[S9] 9 GB, [S1] 3 GB")
                && pair.answer.contains("[S1] " + ADDRESS + "3"), "comparison after restore");
            String report = ResearchExport054.report(summary.evidence);
            ensure(!summary.text.contains(META), "included metadata");
            for (int i = 0; i < all.length; i++) {
                String link = "[S" + (i + 1) + "] " + ADDRESS + all[i];
                ensure(summary.text.contains(link) && report.contains(link), "manifest order");
                ensure(!report.contains(sentence(all[i])), "unexpected stored page body");
            }
            ensure(ResearchSource052.result(summary.evidence,
                ResearchSource052.request("Pokaż odczyt źródła S9")).contains(sentence(9)), "S9");
        }
        JSONObject file = new JSONObject().put("kind", "project_read").put("scope", "public_file058")
            .put("repo", "o/r").put("path", "test.py").put("width", 2).put("total", 4)
            .put("last", 2).put("sha", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa");
        String[] range = GithubFile058.nextRange(file);
        ensure(range != null && range.length == 5 && range[2].equals("3") && range[3].equals("4"),
               "unrelated code pagination");
        file.put("last", 4);
        history.put(new JSONObject().put("role", "assistant")
            .put("content", "3: [S2] " + META).put("anchor", file));
        ensure(SourceLinks053.verified(file).isEmpty(), "stale source links in file");
        ensure(ResearchAudit059.result(file, new ResearchAudit059.Request(1, META)).anchor == null,
               "unrelated code cited as a source");
        sources(ResearchResume054.latest(history).evidence, all, times);
        System.out.println("PASS research rounds 3x3, retained citation mappings, excluded stale rows, restore and export");
    }
}
