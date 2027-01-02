package pl.localagent.ai;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONObject;

/** Offline. Uses a real page extractor and never opens a network connection. */
public final class TestResearchAudit059 {
    static final String FOUR = "Program wymaga co najmniej 4 GB wolnej pamięci RAM.";
    static final String EIGHT = FOUR.replace("4 GB", "8 GB");
    static final String TITLE = FOUR.replace("4 GB", "99 GB");
    static final String DESCRIPTION = FOUR.replace("4 GB", "75 GB");
    static final String REVIEW = "Oceń wiarygodność źródeł.";
    static final String A = "https://example.org/a", B = "https://www.example.org/b";
    static final long TIME = 1700000000000L;

    static void ensure(boolean ok, String detail) {
        if (!ok) throw new AssertionError(detail);
    }

    static JSONObject sample(String... urls) throws Exception {
        JSONArray rows = new JSONArray(), links = new JSONArray();
        for (String url : urls) {
            rows.put(new JSONObject().put("kind", "web").put("url", url)
                .put("read_at_epoch_ms", TIME)
                .put("excerpts", new JSONArray().put(TITLE).put(rows.length() == 1 ? EIGHT : FOUR))
                .put("citation_indexes", new JSONArray().put(1)));
            links.put(url);
        }
        PublicResearch.Result r = new PublicResearch.Result("Test", links, rows);
        return ResearchMore054.anchor("program RAM", r, Collections.emptySet(), 1);
    }

    static ResearchAudit059.Result answer(JSONObject a, String prompt) {
        ResearchAudit059.Request item = ResearchAudit059.request(prompt);
        ensure(item != null, "Prompt not handled");
        return ResearchAudit059.result(a, item);
    }

    static String check(JSONObject a, int n, String quote) {
        return answer(a, "Sprawdź cytat S" + n + ": " + quote).answer;
    }

    static void languageAndLiterals() throws Exception {
        JSONObject saved = sample(A, B);
        for (String prompt : Arrays.asList("Czy te źródła są niezależne?", REVIEW,
                "Prosze sprawdz niezaleznosc zapisanych zrodel", "Czy mogę ufać tym źródłom?")) {
            ensure(ResearchAudit059.request(prompt).index < 0, prompt);
        }
        for (String input : Arrays.asList("Sprawdź w źródle S2: tekst", "Nie sprawdzaj cytatu",
                "Znajdź cytat w internecie", "Porównaj źródła pod kątem RAM",
                "Oceń wiarygodność strony example.org", "Sprawdź źródło S2")) {
            ensure(ResearchAudit059.request(input) == null, input);
        }
        ensure(check(null, 1, FOUR).contains("Potrzebuję odpowiedzi"), "context");
        for (String quote : Arrays.asList(FOUR, "„" + FOUR + "”", "\"Program wymaga co najmniej 4 GB\"",
                Normalizer.normalize(FOUR, Normalizer.Form.NFD), FOUR.replace(" ", "\u00a0 \n"))) {
            ensure(check(saved, 1, quote).contains("Znalazłem ten cytat"), "must match literal");
        }
        for (String quote : Arrays.asList(FOUR.toLowerCase(java.util.Locale.ROOT),
                FOUR.replace("ę", "e"), FOUR.replace(".", "!"), "Program wymaga .* GB",
                "Program wymaga [...] GB", "wymaga co najmni")) {
            ensure(check(saved, 1, quote).contains("Nie znalazłem"), "false match");
        }
        ResearchAudit059.Request item = ResearchAudit059.request(
            "Zweryfikuj cytat ze źródła [S1]: «" + FOUR + "»");
        ensure(item.index == 1 && item.quote.equals(FOUR) && !item.history().contains(FOUR), "history");
        ensure(check(saved, 2, FOUR).contains("Ten sam tekst znalazłem w [S1]"), "wrong source");
        ensure(check(saved, 1, TITLE).contains("Nie znalazłem"), "metadata");
        ensure(check(saved, 3, FOUR).contains("nie ma takiego źródła"), "missing source");
        String quote = "4 GB wolnej pamięci";
        for (String prefix : Arrays.asList("1", "-", "−", "+", "1,", "1.", "1/", "_", "x", "𐐀")) {
            ensure(!ResearchAudit059.contains(prefix + quote, quote), "split amount");
            ensure(ResearchAudit059.contains(prefix + quote + " / " + quote, quote), "second occurrence");
        }
        for (String suffix : Arrays.asList("0", ".5", ",5", "/8", "a", "_", "\u0301")) {
            ensure(!ResearchAudit059.contains("co najmniej 4" + suffix, "co najmniej 4"), "split suffix");
        }
        for (String prompt : Arrays.asList("Sprawdz cytat", "Sprawdz cytat S0: abc",
                "Sprawdz cytat S10: " + FOUR, "Sprawdz cytat S1: 4 GB",
                "Sprawdz cytat S1: " + String.join("", Collections.nCopies(8, FOUR)),
                "Sprawdz cytat S1: Program \u202ewymaga odczytu")) {
            ensure(answer(saved, prompt).answer.contains("12–350"), "malformed quote");
        }
    }

    static void quantityBoundaries() throws Exception {
        for (String[] pair : new String[][]{
            {"Limit wynosi ±4 GB wolnej pamięci.", "4 GB wolnej pamięci"},
            {"Limit wynosi − 4 GB wolnej pamięci.", "4 GB wolnej pamięci"},
            {"Wynik to minus 4 stopnie w styczniu.", "4 stopnie w styczniu"},
            {"Limit transferu wynosi 4 GB/s.", "Limit transferu wynosi 4 GB"},
            {"Limit wynosi 4 GB/s.", "Limit wynosi 4 GB"},
            {"Koszt zakupu wynosi 1 024 PLN.", "Koszt zakupu wynosi 1"},
            {"Limit wynosi 1 024 GB wolnej pamięci.", "024 GB wolnej pamięci"},
            {"Limit wynosi 1’024 GB wolnej pamięci.", "024 GB wolnej pamięci"},
            {"Limit wynosi 1'024 GB wolnej pamięci.", "024 GB wolnej pamięci"},
            {"Wskaźnik wynosi .4 procent dziennie.", "4 procent dziennie"},
            {"Prognoza zakłada 4–8 GB.", "Prognoza zakłada 4"},
            {"Prognoza zakłada 4–8 GB wolnej pamięci.", "8 GB wolnej pamięci"},
            {"Obciążenie wzrosło do 4% dziennie.", "Obciążenie wzrosło do 4"},
            {"Prognoza zakłada 4 – 8 GB.", "Prognoza zakłada 4"},
            {"Prognoza zakłada 4 – 8 GB wolnej pamięci.", "8 GB wolnej pamięci"},
            {"Pojemność wynosi 4.5 GB.", "Pojemność wynosi 4."},
            {"Pojemność wynosi 4,5 GB.", "Pojemność wynosi 4,"},
            {"Limit transferu wynosi 4 GB / s.", "Limit transferu wynosi 4 GB"},
            {"Wskaźnik wynosi ,4 procent dziennie.", "4 procent dziennie"},
            {"Temperatura spadła do −4°C.", "Temperatura spadła do −4"},
            {"Czas reakcji ≤ 4 sekundy w każdej próbie.", "4 sekundy w każdej próbie"},
        }) {
            ensure(!ResearchAudit059.contains(pair[0], pair[1]), "split value " + pair[1]);
            ensure(ResearchAudit059.contains(pair[0] + " Dalej: " + pair[1], pair[1]), "later literal");
        }
        for (String[] pair : new String[][]{
            {"Limit wynosi ±4 GB wolnej pamięci.", "±4 GB wolnej pamięci"},
            {"Wynik to minus 4 stopnie w styczniu.", "minus 4 stopnie w styczniu"},
            {"Limit transferu wynosi 4 GB/s.", "Limit transferu wynosi 4 GB/s"},
            {"Limit transferu wynosi 4 GB / s.", "Limit transferu wynosi 4 GB / s"},
            {"Koszt zakupu wynosi 1 024 PLN.", "Koszt zakupu wynosi 1 024"},
            {"Limit wynosi 1’024 GB wolnej pamięci.", "1’024 GB wolnej pamięci"},
            {"Prognoza zakłada 4 – 8 GB wolnej pamięci.", "4 – 8 GB wolnej pamięci"},
            {"Obciążenie wzrosło do 4% dziennie.", "Obciążenie wzrosło do 4%"},
            {"Limit wynosi 4. Dalsza część opisu.", "Limit wynosi 4."},
            {"Wartość wynosi 4, nie pięć.", "Wartość wynosi 4"},
            {"Obecnie 4 GB wolnej pamięci.", "4 GB wolnej pamięci"},
        }) {
            ensure(ResearchAudit059.contains(pair[0], pair[1]), "full value " + pair[1]);
        }
        JSONObject saved = sample(A,B);
        saved.getJSONArray("read_sources").getJSONObject(0).getJSONArray("excerpts")
            .put(1, "Koszt zakupu wynosi 1\u202f024 PLN.");
        ensure(check(saved, 1, "Koszt zakupu wynosi 1").contains("Nie znalazłem"), "narrow space");
        ensure(check(saved, 1, "Koszt zakupu wynosi 1 024 PLN").contains("Znalazłem ten cytat"),
            "normalized group");
    }

    static void integrityAndBundles() throws Exception {
        JSONObject a = sample(A, B);
        String original = a.toString();
        String review = answer(a, REVIEW).answer;
        ensure(original.equals(a.toString()) && review.contains("jednej witryny")
               && !review.contains("Źródła różnią się podaną wartością.") && !review.contains("Ta sama wartość w różnym zapisie.") && review.contains("UTC")
               && !review.contains("99 GB"), "scope, timestamp, count");
        String pairReview = answer(a, "Porównaj źródła S1 i S2").answer;
        ensure(pairReview.contains(FOUR) && pairReview.contains(EIGHT) && pairReview.contains("Nie mogę rozstrzygnąć"), "qualified citations");
        ensure(answer(sample(A, "https://example.net/a"), REVIEW).answer.contains("wspólnego wydawcę"),
               "different hosts not necessarily independent");
        JSONObject row = a.getJSONArray("read_sources").getJSONObject(0);
        for (String bad : Arrays.asList("[]", "[true]", "[false]", "[0.0]", "[\"1\"]", "[-1]",
                "[2]", "[1,1]", "[0,1,2]", "[4294967297]")) {
            row.put("citation_indexes", new JSONArray(bad));
            ensure(ResearchAudit059.quoted(row).isEmpty()
                    && check(a, 1, FOUR).contains("Brakuje oznaczeń"), "bad metadata");
        }
        row.put("citation_indexes", new JSONArray("[0,1]"))
           .put("excerpts", new JSONArray().put("Program wymaga co najmniej").put("4 GB wolnej pamięci RAM."));
        ensure(check(a, 1, FOUR).contains("Nie znalazłem"), "crossed a row");
        row.put("excerpts", new JSONArray(Collections.nCopies(33, FOUR)));
        ensure(ResearchAudit059.quoted(row).isEmpty(), "row limit");
        for (String key : Arrays.asList("url", "kind", "shape", "https://www.example.org:443/b",
                "https://example.org/login", "https://example.org/\na", "http://example.org/a")) {
            a = sample(A, B);
            row = a.getJSONArray("read_sources").getJSONObject(0);
            if (key.equals("url")) row.put("url", "https://example.com/wrong");
            else if (key.equals("kind")) row.put("kind", "search");
            else if (key.equals("shape")) a.getJSONArray("sources").put(A);
            else { row.put("url", key); a.getJSONArray("sources").put(0, key); }
            ResearchAudit059.Result result = answer(a, REVIEW);
            ensure(result.anchor == null && !result.answer.contains("https://"), "invalid map");
        }
        String[] names = new String[9];
        for (int i = 0; i < names.length; i++) names[i] = "https://example.org/page" + i;
        a = sample(names);
        ensure(answer(a, REVIEW).anchor == null, "normal limit");
        a = ResearchBundle054.combine(a).evidence;
        ensure(check(a, 9, FOUR).contains("Znalazłem ten cytat")
               && check(a, 9, TITLE).contains("Nie znalazłem"), "bundle ordinals");
        a.put("research_bundle", "true");
        ensure(answer(a, REVIEW).anchor == null, "bundle flag type");
        a.put("research_bundle", true);
        for (int i = 1; i < 8; ++i) a.getJSONArray("read_sources").getJSONObject(i).remove("citation_indexes");
        ensure(answer(a, REVIEW).answer.contains("[S1] i [S9]"), "no renumbering");
    }

    static void extractedEvidence() throws Exception {
        String html = "<title>" + TITLE + "</title><meta name='description' content='" + DESCRIPTION
            + "'><h1>" + TITLE + "</h1><p hidden>" + EIGHT + "</p><p>" + FOUR + "</p>";
        JSONArray matches = new JSONArray().put(new JSONObject().put("url", A).put("snippet", EIGHT));
        JSONObject found = new JSONObject().put("links", matches);
        List<String> reads = new ArrayList<>();
        PublicResearch.Result r = PublicResearch.readResults("program RAM", "program RAM", found,
            m->{}, (u,t,b)->{}, Collections.emptySet(), url->{
                reads.add(url);
                return PublicWeb.extractPage(url, html);
            });
        JSONObject saved = ResearchMore054.anchor("program RAM", r, Collections.emptySet(), 1);
        for (JSONObject context : Arrays.asList(saved, ResearchBundle054.combine(saved).evidence)) {
            ensure(check(context, 1, FOUR).contains("Znalazłem ten cytat"), "missing body");
            for (String ignored : Arrays.asList(DESCRIPTION, TITLE, EIGHT))
                ensure(check(context, 1, ignored).contains("Nie znalazłem"), "wrong evidence");
            ensure(answer(context, REVIEW).answer.contains("jeden odczyt"), "single source");
        }
        ensure(reads.size() == 1, "unexpected read");
        DocsLookup059.Request request = DocsLookup059.request("Co oznacza błąd KeyError w Pythonie?");
        String text = "A requested key in a mapping cannot be found in this test example.";
        r = DocsLookup059.run(request, m->{}, (u,t,b)->{}, url -> PublicWeb.extractPage(url,
            "<dt>exception KeyError ¶</dt><dd><p>" + text + "</p></dd>"));
        saved = ResearchMore054.anchor(request.query, r, Collections.emptySet(), 1);
        ensure(check(saved, 1, text).contains("Znalazłem ten cytat"), "docs body");
        ensure(check(saved, 1, "exception KeyError").contains("Nie znalazłem"), "signature not proof");
        ensure(check(ResearchBundle054.combine(saved).evidence, 1, text).contains("Znalazłem ten cytat"),
            "resumed docs");
    }

    static void moreParagraphs() throws Exception {
        String extra = "Po instalacji aplikacja potrzebuje 7 GB przestrzeni na dysku.";
        String heading = extra.replace("7 GB", "88 GB");
        String html = "<title>" + TITLE + "</title><meta name='description' content='" + DESCRIPTION
            + "'><h1>" + heading + "</h1><p>" + FOUR + "</p><p hidden>" + EIGHT + "</p><p>" + extra + "</p>";
        JSONObject found = new JSONObject().put("links", new JSONArray()
            .put(new JSONObject().put("url", A).put("snippet", EIGHT)));
        PublicResearch.Result result = PublicResearch.readResults("program RAM", "program RAM", found,
            m->{}, (u,t,b)->{}, Collections.emptySet(), url -> PublicWeb.extractPage(url, html));
        JSONObject saved = ResearchMore054.anchor("program RAM", result, Collections.emptySet(), 1);
        String[] quotes = {FOUR, extra, EIGHT, DESCRIPTION, heading, TITLE};
        int[] amounts = {4, 7, 8, 75, 88, 99};
        for (JSONObject context : Arrays.asList(saved, ResearchBundle054.combine(saved).evidence)) {
            JSONObject row = context.getJSONArray("read_sources").getJSONObject(0);
            ensure(ResearchAudit059.quoted(row).equals(Collections.singletonList(FOUR)), "primary");
            ensure(ResearchAudit059.passages(row).equals(Arrays.asList(FOUR, extra)), "paragraphs");
            for (int i = 0; i < quotes.length; i++) {
                String query = amounts[i] + " GB";
                boolean expected = i < 2;
                String comparison = ResearchCompare053.result(context, query);
                String single = ResearchSource052.result(context,
                    ResearchSource052.request("Znajdź w źródle S1 " + query));
                ensure(comparison.contains(quotes[i]) == expected, "comparison " + query);
                ensure(single.contains(quotes[i]) == expected, "single " + query);
                ensure(check(context, 1, quotes[i]).contains("Znalazłem ten cytat") == expected,
                    "verification " + query);
            }
        }
        JSONObject row = sample(A).getJSONArray("read_sources").getJSONObject(0);
        row.getJSONArray("excerpts").put(EIGHT);
        for (String invalid : Arrays.asList("[]", "[1,'2']", "[1,true]", "[1,2.0]", "[1,3]",
                "[2,1]", "[2]", "[1,2,2]", "[-1,1,2]", "[1,2,3,4]")) {
            row.put("body_indexes", new JSONArray(invalid));
            ensure(ResearchAudit059.passages(row).equals(Collections.singletonList(FOUR)), invalid);
        }
        row.put("body_indexes", new JSONArray("[1,2]"));
        ensure(ResearchAudit059.passages(row).equals(Arrays.asList(FOUR, EIGHT)), "indexed extras");
        row.remove("citation_indexes");
        ensure(ResearchAudit059.passages(row).isEmpty(), "missing primary indexes");
    }

    static void pairRequests() throws Exception {
        for (String prompt : Arrays.asList("Porównaj wiarygodność źródeł S2 i S1", "Porównaj źródła [S2] z [S1]",
                "Zestaw zapisane źródła S2 i S1", "Czy S2 oraz S1 mówią to samo?",
                "Czy źródła S2 i S1 są niezależne?", "Prosze ocen zgodnosc S2 i S1")) {
            ResearchAudit059.Request item = ResearchAudit059.request(prompt);
            ensure(item.first == 2 && item.second == 1 && item.history().contains("S2 i S1"), "pair");
        }
        for (String prompt : Arrays.asList("Porównaj wyniki 2 i 1", "Porównaj S2 z S1",
                "Porównaj źródła pod kątem RAM", "Czy S2 i S1?", "Nie porównuj źródeł S2 i S1",
                "Porównaj wiarygodność S2 i S1: tekst")) {
            ensure(ResearchAudit059.request(prompt) == null, "wrong task");
        }
        for (String value : Arrays.asList("S0", "S10", "S01", "[S99]"))
            ensure(answer(sample(A, B), "Porównaj źródła S2 i " + value).answer.contains("Podaj dwa różne numery"),
                   "bad ordinal");
        ensure(answer(sample(A, B), "Porównaj źródła S2 i S9").answer.contains("nie ma obu wskazanych"), "missing");
        ensure(answer(null, "Porównaj źródła S2 i S1").answer.contains("Potrzebuję odpowiedzi"), "context");

        String[] names = new String[9];
        for (int i = 0; i < names.length; ++i) names[i] = "https://example.org/page" + (i + 1);
        JSONObject saved = ResearchBundle054.combine(sample(names)).evidence;
        String snapshot = saved.toString();
        for (int i = 1; i <= 9; ++i) for (int j = 1; j <= 9; ++j) {
            String prompt = "Czy źródła [S" + i + "] i S" + j + " się zgadzają?";
            ResearchAudit059.Result outcome = answer(saved, prompt);
            String text = outcome.answer;
            ensure(outcome.anchor == saved, "lost context");
            if (i == j) {
                ensure(text.contains("Podaj dwa różne numery") && !text.contains("https:"), "same source twice");
                continue;
            }
            ensure(text.contains("źródła [S" + i + "] i [S" + j + "]"), "changed source order");
            List<String> urls = new ArrayList<>();
            for (String line : text.split("\n")) if (line.contains("https://")) urls.add(line);
            ensure(urls.equals(Arrays.asList("[S" + i + "] " + names[i-1],
                                             "[S" + j + "] " + names[j-1])), "url sequence");
            ensure(!text.contains(TITLE) && text.split("UTC", -1).length == 3, "metadata");
            ensure(i == 2 || j == 2 ? text.contains(FOUR) && text.contains(EIGHT) && text.contains("Nie mogę rozstrzygnąć") && !text.contains("Źródła różnią się podaną wartością.") && !text.contains("Ta sama wartość w różnym zapisie.")
                                     : text.contains("ten sam fragment"), "wrong comparison");
        }
        ensure(saved.toString().equals(snapshot), "mutated capture");
    }

    static void compareTwoCitations() throws Exception {
        JSONObject saved = sample(A, "https://example.net/b");
        JSONObject a = saved.getJSONArray("read_sources").getJSONObject(0);
        JSONObject b = saved.getJSONArray("read_sources").getJSONObject(1);
        String shared = "Wersja stacjonarna wymaga łącza z dostępem do sieci.";
        for (JSONObject row : Arrays.asList(a, b)) {
            row.put("excerpts", new JSONArray().put(TITLE).put(shared).put(row == a ? FOUR : EIGHT));
            row.put("citation_indexes", new JSONArray().put(1).put(2));
        }
        String prompt = "Porównaj wiarygodność S2 i S1";
        String text = answer(saved, prompt).answer;
        ensure(text.contains(FOUR) && text.contains(EIGHT) && text.contains("ten sam fragment") && !text.contains("Źródła różnią się podaną wartością."), "qualified second citation");
        String exact4=FOUR.replace("co najmniej ", ""),exact8=EIGHT.replace("co najmniej ", "");
        a.getJSONArray("excerpts").put(2,exact4);b.getJSONArray("excerpts").put(2,exact8);
        text=answer(saved,prompt).answer;
        for (String part : Arrays.asList("wspólnego wydawcę", "[S2] 8 GB, [S1] 4 GB", "ten sam fragment", exact8, exact4))
            ensure(text.contains(part), "second citation or ordinal");
        b.getJSONArray("excerpts").put(2, exact4.replace("4 GB", "4,00 GB"));
        text = answer(saved, prompt).answer;
        ensure(text.contains("Ta sama wartość w różnym zapisie") && !text.contains("różnią się"), "format");
        b.getJSONArray("excerpts").put(2, exact8).put(1, exact4);
        text = answer(saved, prompt).answer;
        ensure(text.contains("kilka wartości") && !text.contains("różnią się"), "ambiguous amount");
        a.put("citation_indexes", new JSONArray().put(1));
        b.put("citation_indexes", new JSONArray().put(2));
        ensure(answer(saved, prompt).answer.contains("Nie mogę rozstrzygnąć"), "unrelated");
        b.remove("citation_indexes");
        text = answer(saved, prompt).answer;
        ensure(text.contains("Brakuje oznaczeń") && !text.contains(EIGHT) && !text.contains(FOUR)
            && !text.contains(exact4) && !text.contains(exact8) && !text.contains(TITLE), "unmarked or metadata");
        b.put("url", "https://example.net/another");
        ensure(!answer(saved, prompt).answer.contains("https:"), "mismatched URL");
    }

    public static void main(String[] args) throws Exception {
        languageAndLiterals();
        quantityBoundaries();
        pairRequests();
        compareTwoCitations();
        integrityAndBundles();
        extractedEvidence();
        moreParagraphs();
        System.out.println("PASS: literal quotations, boundaries, source integrity, local audit and nine-source bundle");
    }
}
