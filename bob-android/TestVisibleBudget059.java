package pl.localagent.ai;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.jsoup.nodes.Document;

/** Offline reader budget and document-sharing tests. */
public final class TestVisibleBudget059 {
    static final String URL = "https://example.org/docs";
    static final String HEAD = "<table><tr><th>Title</th><th>Number</th></tr>";
    static final String ROW = "<tr><td>Report</td><td>54</td></tr>";

    static void ensure(boolean ok, String detail) {
        if (!ok) throw new AssertionError(detail);
    }

    static String repeat(String value, int count) {
        return String.join("", Collections.nCopies(count, value));
    }

    static boolean completeUnicode(String text) {
        for (int i = 0; i < text.length(); i++) {
            if (Character.isHighSurrogate(text.charAt(i))) {
                if (i + 1 == text.length() || !Character.isLowSurrogate(text.charAt(++i))) return false;
            } else if (Character.isLowSurrogate(text.charAt(i))) return false;
        }
        return true;
    }

    static void quantities() throws Exception {
        String lead = repeat("Opis liniowy ", 35);
        for (String[] pair : new String[][]{
            {"1 024 PLN", "024 PLN w tym raporcie"},
            {"1 024 GB", "024 GB w tym raporcie"},
            {"− 4 GB", "4 GB w tym raporcie"},
            {"4 – 8 GB", "8 GB w tym raporcie"},
            {"4 GB / s", "Limit wynosi 4 GB"},
            {"minus 4 stopnie", "4 stopnie w tym raporcie"},
            {"1 024,5 GB", "024,5 GB w tym raporcie"},
            {"0,5 %", "Limit wynosi 0,5"},
            {"4 °C", "Limit wynosi 4"},
            {"2 345 678 PLN", "678 PLN w tym raporcie"}
        }) {
            for (int at = 310; at <= 340; ++at) {
                String prefix = lead.substring(0, at-14).trim() + " Limit wynosi ";
                String suffix = " w tym raporcie z poprzedniego pomiaru.";
                String html = "<p>" + prefix + "<b>" + pair[0].replace(" ", "&#8239;") + "</b>" + suffix + "</p>";
                List<String> rows = PublicWeb.extractPage(URL, html).documentRows;
                ensure(String.join(" ", rows).equals(prefix + pair[0] + suffix), "lost text");
                boolean complete = false;
                for (String row : rows) {
                    ensure(row.length() <= 340, "unbounded number");
                    ensure(!ResearchAudit059.contains(row, pair[1]), "verified part of amount");
                    if (row.contains(pair[0])) complete = true;
                }
                ensure(complete, "wrap within quantity");
            }
        }
        String another = "Dalej zachowany jest pełny tekst następnego opisu.";
        for (String value : new String[]{repeat("1", 400) + " PLN", "1" + repeat(" 000", 110) + " PLN"}) {
            List<String> rows = PublicWeb.extractPage(URL, "<p>" + value + " " + another + "</p>").documentRows;
            ensure(rows.equals(Collections.singletonList(another)), "numeric suffix retained");
        }
        String part = "1 024 G";
        String padding = repeat("Opis wstępny. ", 1500).substring(0, VisibleEvidence.MAX_BLOCK-part.length()-1);
        String html = "<p>" + padding + " " + part + "B wolnej pamięci.</p><p>" + another + "</p>";
        List<String> rows = PublicWeb.extractPage(URL, html).documentRows;
        ensure(!rows.toString().contains("024") && rows.contains(another), "part cut at block limit");
    }

    public static void main(String[] args) throws Exception {
        quantities();
        String html = "<title>Test docs</title><nav><a href='/next'>Continue</a></nav><main>"
            + "<h2>Section</h2><p>Long enough paragraph for testing the reader.</p>"
            + HEAD + ROW + "</table></main>";
        Document shared = VisibleEvidence.parse(html);
        VisibleEvidence.TableCapture tables = VisibleEvidence.tablesIn(shared);
        VisibleEvidence.Extraction visible = VisibleEvidence.contentIn(shared);
        PublicWeb.Page result = PublicWeb.extractPage(URL, html);
        ensure(tables.tables.equals(VisibleEvidence.captureTables(html).tables)
            && visible.rows.equals(VisibleEvidence.detailed(html).rows)
            && result.tableCapture.tables.equals(tables.tables)
            && result.documentRows.equals(visible.rows), "shared document changed results");
        ensure(result.links.size() == 1 && result.links.get(0)[0].equals("https://example.org/next")
            && visible.headings.equals(Arrays.asList("Section")), "metadata lost");
        String full = HEAD + repeat(ROW, 80) + "</table>";
        tables = PublicWeb.extractPage(URL, full).tableCapture;
        ensure(tables.tables.size() == 1 && tables.tables.get(0).size() == VisibleEvidence.MAX_ROWS_TABLE
            && tables.limited, "table row limit");
        String malformed = HEAD + repeat(ROW, 80) + "<tr><td>unmatched</td></tr></table>";
        tables = PublicWeb.extractPage(URL, malformed).tableCapture;
        ensure(tables.tables.isEmpty() && tables.skipped == 1, "late invalid table row");
        html = HEAD + "<tr><td>Report<span aria-hidden=' TRUE '>Omit</span></td><td>54</td></tr></table>";
        result = PublicWeb.extractPage(URL, html);
        ensure(result.tableCapture.tables.get(0).get(1).equals(Arrays.asList("Report", "54"))
            && !result.documentRows.toString().contains("Omit"), "hidden table text");
        String another = "Another paragraph is still available.";
        html = "<p>" + repeat("x", 300000) + "</p><p>" + another + "</p>";
        result = PublicWeb.extractPage(URL, html);
        ensure(result.documentRows.contains(another), "long block starved next paragraph");
        for (String line : result.documentRows) ensure(line.length() <= 340, "unbounded row");
        html = "<title>" + repeat("x", 179) + "📍</title>"
            + "<p>" + repeat("z", 339) + "🧭 Context after symbol.</p>"
            + HEAD + "<tr><td>" + repeat("y", 79) + "📎</td><td>54</td></tr></table>";
        result = PublicWeb.extractPage(URL, html);
        ensure(completeUnicode(result.title) && completeUnicode(result.tableCapture.tables.toString()),
            "incomplete Unicode in clipped text");
        for (String line : result.documentRows) ensure(completeUnicode(line), "incomplete Unicode row");
        ensure(result.documentRows.toString().contains("🧭"), "split symbol dropped");
        System.out.println("PASS: shared document, row and buffer caps, hidden cells, Unicode boundaries");
    }
}
