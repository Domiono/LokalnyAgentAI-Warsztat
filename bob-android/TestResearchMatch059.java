package pl.localagent.ai;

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

    public static void main(String[] args) {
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
        System.out.println("PASS: 20 misleading matches rejected, 16 relevant matches retained, preview reasons");
    }
}
