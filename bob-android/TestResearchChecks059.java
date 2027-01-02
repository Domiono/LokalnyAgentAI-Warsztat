package pl.localagent.ai;

import java.util.Arrays;

final class TestResearchChecks059 {
    static String requirement(String value) {
        return "Program wymaga co najmniej " + value + " wolnej pamięci RAM.";
    }

    static String check(String... quotes) {
        return ResearchChecks059.summary(Arrays.asList(quotes));
    }

    static void ensure(boolean ok, String context) {
        if (!ok) throw new AssertionError(context);
    }

    public static void main(String[] args) {
        String q = requirement("8 GB");
        String text = check(null, q, q.replace(" ", "   "));
        ensure(text.contains("[S2] i [S3] zawierają ten sam fragment"), text);
        ensure(!text.contains("[S1]"), text);
        ensure(check("krótki", "krótki").isEmpty(), "short quote");
        String longQuote = String.join("", java.util.Collections.nCopies(10, q));
        ensure(check(longQuote, longQuote).isEmpty(), "long quote");
        ensure(check(requirement("4,5 GB"), requirement("4.50GB"), requirement("6 GB")).isEmpty(), "qualified hold");
        text = check(requirement("4,5 GB").replace("co najmniej ", ""), requirement("4.50GB").replace("co najmniej ", ""), requirement("6 GB").replace("co najmniej ", ""));
        ensure(text.contains("[S1] 4,5 GB, [S3] 6 GB"), text);
        ensure(!text.contains("[S2]") && !text.contains("Program"), text);
        for (String[] pair : new String[][] {
            {"4.50 GB", "4,5 GB"}, {"1 GB", "1024 MB"}, {"1 GB", "8 Gb"},
            {"1 000 MB", "2 000 MB"}, {"2–3 GB", "3–4 GB"},
            {"2,000 MB", "3,000 MB"}, {"2", "3"}, {"2 GB/s", "3 GB/s"}
        }) {
            text = check(requirement(pair[0]), requirement(pair[1]));
            ensure(text.isEmpty(), text);
            ensure(check(requirement(pair[0]).replace("co najmniej ", ""), requirement(pair[1]).replace("co najmniej ", "")).isEmpty(), "exact units/context");
        }
        for (String prefix : Arrays.asList("minus", "MINUS", "plus", "−", "-", "±", "∓", "≈", ">", "≤")) {
            String lead = "Łączny czas zmienił się o " + prefix + " ";
            ensure(check(lead + "3 s podczas testu.", lead + "5 s podczas testu.").isEmpty(), "signed");
        }
        ensure(check("Limit transferu wynosi teraz 3 GB / s.", "Limit transferu wynosi teraz 5 GB / s.")
            .isEmpty(), "rate");
        ensure(check(requirement("2 GB"), q.replace("najmniej", "najwyżej")).isEmpty(),
            "different scope");
        ensure(check(q, null, null, q).isEmpty(), "source cap");
        text = check(requirement("4 GB"), requirement("4 GB"), q);
        ensure(text.contains("[S1] i [S2] zawierają ten sam fragment")
            && !text.contains("Źródła różnią się podaną wartością.") && !text.contains("Ta sama wartość w różnym zapisie."), text);
        text = check(requirement("4 GB").replace("co najmniej ", ""), requirement("4 GB").replace("co najmniej ", ""), q.replace("co najmniej ", ""));
        ensure(text.contains("[S1] i [S2] zawierają ten sam fragment") && text.contains("[S1] 4 GB, [S3] 8 GB"), text);
        System.out.println("PASS: duplicate passages, conservative quantities and [S#] references");
    }
}
