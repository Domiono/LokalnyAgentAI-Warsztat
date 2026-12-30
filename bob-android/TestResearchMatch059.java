package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public final class TestResearchMatch059 {
    static final String[][] BAD = {
        {"TypeError", "TypeErase"},
        {"KeyError", "KeyErase"},
        {"ValueError", "ValueEdit"},
        {"IndexError", "Indexing"},
        {"ModuleNotFoundError", "Modules"},
        {"Python KeyError", "Python"},
        {"PermissionError", "PermissionDenied"},
        {"FileNotFoundError", "FileNotice"},
        {"GLB Godot", "Godot"},
        {"glTF Blender", "Blender"},
        {"RGB24", "RGB248"},
        {"Godot4", "Godot5"},
        {"fotografia", "fototerapia"},
        {"programowanie", "programista"},
        {"generacja", "generator"},
        {"sygnatura", "sygnalizacja"},
        {"konwersja", "konwersacja"},
        {"Windows", "windowless"},
        {"renderowanie", "rendering"},
        {"modelowanie", "modelarz"},
    };
    static final String[][] GOOD = {
        {"fotosyntezy", "fotosynteza"},
        {"program", "programu"},
        {"teksturowanie", "teksturowanie"},
        {"tekstury", "tekstura"},
        {"sprawdzenie", "sprawdzeniu"},
        {"python", "Pythonie"},
        {"GLB glTF", "glTF"},
        {"Python TypeError", "TypeError"},
        {"materialy", "materiałów"},
        {"program", "programem"},
        {"eksport", "eksportu"},
        {"silnik", "silnikiem"},
        {"format", "formaty"},
        {"modele", "modeli"},
        {"texture", "textures"},
        {"folder", "folderach"},
    };

    static String sentence(String name) {
        return "W artykule pojawia się nazwa " + name + " i szereg innych informacji.";
    }

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    static final String URL = "https://example.org/a";

    static String[] responses(String query, String... words) throws Exception {
        List<String> rows = Arrays.asList(words);
        JSONObject row = new JSONObject().put("kind", "web").put("url", URL)
            .put("excerpts", new JSONArray(rows));
        JSONObject anchor = new JSONObject().put("kind", "research")
            .put("sources", new JSONArray().put(URL)).put("read_sources", new JSONArray().put(row));
        return new String[]{
            PageEvidence.result(URL, rows, query),
            PageEvidence.historySearch(Collections.singletonList(new GroundedEvidence.Source(URL, rows)), query).text,
            ResearchCompare053.result(anchor, query)
        };
    }

    static void saved(String query, String word, boolean found) throws Exception {
        String phrase = sentence(word);
        for (String answer : responses(query, phrase)) {
            ensure(answer.contains(phrase) == found, query + " in " + word);
        }
    }

    static void localEvidence() throws Exception {
        for (String[] pair : BAD) saved(pair[0], pair[1], false);
        for (String[] pair : GOOD) if (!pair[0].contains(" ")) saved(pair[0], pair[1], true);
        for (String wrong : Arrays.asList("14 GB", "-4 GB", "−4 GB", "0.4 GB", "4.1 GB", "1 004 GB",
                "4 aplikacje wymagają 8 GB", "4 GB/s", "±4 GB")) {
            saved("4 GB", wrong, false);
        }
        saved("4 GB", "4GB", true);
        saved("Godot 4.2", "Godot 4.1", false);
        saved("Godot 4.2", "Godot 4.2.1", false);
        for (String query : Arrays.asList("4 GB", "Godot 4.2", "3,5 GB", "1 024 GB", "−8 stopni")) {
            saved(query, query, true);
        }
        String partial = "Opis programu do tworzenia grafiki.";
        String exact = "Ten program zajmuje dużo pamięci RAM.";
        String other = "Pojemność karty RAM jest mniejsza.";
        String[] result = responses("program RAM", partial, exact, other);
        for (int i : new int[]{0, 2}) {
            ensure(result[i].contains(exact) && !result[i].contains(partial), "full match");
        }
        result = responses("program RAM", partial, other);
        ensure(result[0].contains("częściowe dopasowania"), "partial page");
        ensure(result[1].contains(partial) && result[1].contains(other), "history pair");
        ensure(result[2].contains("Brak fragmentu zawierającego wszystkie hasła"), "separate rows");
        for (String answer : responses("alfa beta gama delta omega palma rower miasto dziewiąty",
                "alfa beta gama delta omega palma rower miasto")) {
            ensure(answer.contains("najwyżej osiem"), "dropped final term");
        }
        String[] rows = {"alfa beta gama delta", "alfa beta omega", "gama delta tau"};
        String preview = responses("alfa beta gama delta omega tau", rows)[1];
        ensure(preview.contains(rows[1]) && preview.contains(rows[2]) && !preview.contains(rows[0]),
               "pair does not cover terms");
        preview = responses("alfa beta gama", "alfa", "beta", "gama")[1];
        ensure(preview.contains("2/3 haseł"), "truncated preview");
    }

    public static void main(String[] args) throws Exception {
        localEvidence();
        for (String[] pair : BAD) {
            ensure(ResearchPolicy.rank(Arrays.asList(sentence(pair[1])),pair[0]).isEmpty(), pair[0]);
        }
        for (String[] pair : GOOD) {
            String actual = sentence(pair[1]);
            ensure(ResearchPolicy.rank(Arrays.asList(actual),pair[0]).equals(Arrays.asList(actual)), pair[0]);
        }
        String exact = "Ten program wymaga czterech GB RAM.";
        String partial = "Długi opis programu bez żadnych szczegółów technicznych lub danych.";
        ensure(ResearchPolicy.rank(Arrays.asList(partial,exact),"program RAM").equals(Arrays.asList(exact)),
            "more complete short match");
        ensure(ResearchPolicy.rank(Arrays.asList(sentence("co to jest")),"co to jest").isEmpty(), "stopwords");
        List<String> late=new ArrayList<>(Collections.nCopies(300,""));
        late.add(sentence("Python"));
        ensure(ResearchPolicy.rank(late,"Python").isEmpty(), "row limit");
        ensure(ResearchPolicy.reason("program RAM",sentence("program RAM"),false)
            .contains("Pasują wszystkie hasła (2/2)"), "full coverage");
        ensure(ResearchPolicy.reason("program RAM",sentence("RAM"),false)
            .contains("Pasuje część haseł (1/2)"), "partial coverage");
        ensure(ResearchPolicy.reason("program",sentence("programie"),false)
            .contains("zbliżone formy słów (1)"), "similar word");
        ensure(ResearchPolicy.reason("grafika",sentence("grafika"),true)
            .contains("początek definicji"), "definition");
        ResearchPreviewTrace trace=new ResearchPreviewTrace();
        ensure(trace.caption(false,"Otwieram: example.org").contains("example.org"), "live host");
        ensure(!trace.caption(true,"Otwieram: example.org").contains("example.org"), "no duplicate status");
        trace.pause();
        ensure(!trace.caption(false,"Otwieram: example.org").contains("example.org"), "pause");
        trace.reset();
        ensure(trace.caption(false,null).equals("Podgląd pracy"), "reset");
        System.out.println("PASS: 20 misleading matches rejected, 16 relevant matches retained, saved comparisons, numbers, preview coverage");
    }
}
