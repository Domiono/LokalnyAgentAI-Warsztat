package pl.localagent.ai;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Exact Python exception lookup. Never send a traceback or a free-form query. */
final class DocsLookup059 {
    private static final Map<String, String> HINTS = new HashMap<>();
    private static final Map<String, String> NAMES = new HashMap<>();
    static {
        HINTS.put("AttributeError", "Sprawdź typ obiektu i pisownię atrybutu. Ustal, czy obiekt nie ma wartości None.");
        HINTS.put("FileNotFoundError", "Sprawdź katalog roboczy i ścieżkę do pliku. Zwróć uwagę na wielkość liter.");
        HINTS.put("ImportError", "Sprawdź nazwę importowanego obiektu i wersję biblioteki. Wyklucz import cykliczny.");
        HINTS.put("IndentationError", "Sprawdź poziom wcięcia w podanym wierszu i początek poprzedniego bloku.");
        HINTS.put("IndexError", "Porównaj indeks z długością sekwencji. Sprawdź też przypadek pustej listy.");
        HINTS.put("KeyError", "Sprawdź obecność i typ klucza. Użyj get() tylko wtedy, gdy brak wartości jest dozwolony.");
        HINTS.put("ModuleNotFoundError", "Porównaj interpreter uruchamiający program z tym, w którym zainstalowano pakiet.");
        HINTS.put("NameError", "Sprawdź pisownię nazwy oraz to, czy została zdefiniowana w bieżącym zakresie przed użyciem.");
        HINTS.put("PermissionError", "Sprawdź, czy aplikacja ma prawo do tej operacji w wybranym katalogu.");
        HINTS.put("RecursionError", "Sprawdź warunek zakończenia i to, czy kolejne wywołania przybliżają program do tego warunku.");
        HINTS.put("SyntaxError", "Sprawdź nawiasy, cudzysłowy i dwukropek także w wierszu poprzedzającym zgłoszenie.");
        HINTS.put("TypeError", "Porównaj typy i liczbę przekazanych argumentów z wymaganiami funkcji lub operatora.");
        HINTS.put("UnicodeDecodeError", "Ustal kodowanie danych wejściowych i użyj go przy odczycie pliku.");
        HINTS.put("ValueError", "Sprawdź format i zakres wartości przed przekazaniem jej do funkcji.");
        HINTS.put("ZeroDivisionError", "Sprawdź wartość dzielnika i określ, jak program ma obsłużyć zero.");
        for (String name : HINTS.keySet()) NAMES.put(name.toLowerCase(Locale.ROOT), name);
    }
    private static final String VERSION = "(?: (3(?:\\.[0-9]{1,2})?))?";
    private static final String NAME = "(?:(?:blad|wyjatek) )?([a-z]{5,32})";
    private static final String FIND = "(?:sprawdz|znajdz|wyszukaj|poszukaj)(?: mi)? ";
    private static final String DOCS = "w dokumentacji python(?:a)?" + VERSION;
    private static final Pattern EXPLAIN = Pattern.compile(
        "(?:co oznacza|co to(?: jest)?|jak naprawic|jak rozwiazac|wyjasnij|wytlumacz)"
        + "(?: mi)? " + NAME + " w python(?:ie)?" + VERSION);
    private static final Pattern BEFORE = Pattern.compile(FIND + DOCS + " " + NAME);
    private static final Pattern AFTER = Pattern.compile(FIND + NAME + " " + DOCS);

    static final class Request {
        final String name, version, query;
        private Request(String name, String version) {
            this.name = name;
            this.version = version == null ? "3" : version;
            this.query = "Python " + this.version + " " + name;
        }
    }

    static Request request(String text) {
        if (text == null || text.length() > 160) return null;
        String t = ResearchPolicy.fold(text).replaceAll("\\s+", " ")
            .replaceFirst("(?<![ .!?])[ .!?]+$", "").replaceFirst("^prosze ", "");
        Matcher m = EXPLAIN.matcher(t);
        if (!m.matches()) m = AFTER.matcher(t);
        String name, version;
        if (m.matches()) {
            name = m.group(1);
            version = m.group(2);
        } else {
            m = BEFORE.matcher(t);
            if (!m.matches()) return null;
            name = m.group(2);
            version = m.group(1);
        }
        return NAMES.containsKey(name) ? new Request(NAMES.get(name), version) : null;
    }

    static List<String> passage(List<String> rows, String name) {
        Pattern pattern = Pattern.compile("exception\\s+" + Pattern.quote(name)
            + "(?:\\s*\\([^)]{0,100}\\))?\\s*¶?");
        for (int i = 0; i + 1 < Math.min(300, rows.size()); ++i) {
            String row = rows.get(i);
            if (row == null || row.length() > 180 || !pattern.matcher(row.trim()).matches()) continue;
            String body = rows.get(i + 1);
            if (body != null && body.length() >= 25 && body.length() <= 350
                    && body.split("\\s+", 5).length >= 5 && !body.startsWith("exception ")) {
                return Arrays.asList(row, body);
            }
        }
        return Collections.emptyList();
    }

    static PublicResearch.Result run(Request item, PublicResearch.Progress progress,
                                     PublicResearch.Preview preview) throws Exception {
        return run(item, progress, preview, PublicWeb::readPage);
    }

    static PublicResearch.Result run(Request item, PublicResearch.Progress progress,
                                     PublicResearch.Preview preview, PublicResearch.Reader reader) throws Exception {
        return run(item,progress,preview,reader,0);
    }

    static String local(Request item,int line) {
        if(line<0||line>9999999)throw new IllegalArgumentException("Niepoprawny numer wiersza.");
        String context=line==0?"Nie analizowałem plików projektu.":
                "Potwierdziłem zgodność wiersza "+line+" z raportem. Nie uruchamiałem projektu. Treść raportu i plików pozostała lokalnie.";
        return item.query + "\nWskazówka lokalna. " + HINTS.get(item.name) + "\n"+context;
    }

    static PublicResearch.Result run(Request item, PublicResearch.Progress progress,
                                     PublicResearch.Preview preview, PublicResearch.Reader reader,
                                     int verifiedLine) throws Exception {
        String root = "https://docs.python.org/" + item.version + "/";
        String url = root + "library/exceptions.html";
        String hint = local(item,verifiedLine);
        progress.report("Sprawdzam opis wyjątku w docs.python.org…");
        PublicWeb.Page page;
        List<String> rows;
        try {
            ResearchStop059.check();
            page = reader.read(url);
            ResearchStop059.check();
            if (!url.equals(page.url) && !(root + "builtins/exceptions.html").equals(page.url))
                throw new IllegalArgumentException("Inna wersja lub dokument.");
            rows = passage(page.documentRows, item.name);
            if (rows.isEmpty()) throw new IllegalArgumentException("Brak opisu.");
        } catch (Exception unavailable) {
            ResearchStop059.check();
            progress.report("Nie potwierdziłem wpisu w dokumentacji.");
            return new PublicResearch.Result(
                hint + "\nNie udało mi się potwierdzić opisu w dokumentacji (" + PublicWeb.issue(unavailable) + ")." + ResearchResume054.HINT,
                new JSONArray(), new JSONArray());
        }
        JSONObject source = new JSONObject().put("kind", "web").put("url", page.url)
            .put("excerpts", new JSONArray(rows)).put("citation_indexes", new JSONArray().put(1))
            .put("read_at_epoch_ms", CaptureTime053.now());
        progress.report("Odczytano: docs.python.org");
        preview.show(page.url, item.query, rows.get(1));
        String answer = hint + "\nFragment dokumentacji [S1] „" + rows.get(1)
            + "”\n[S1] " + page.url;
        return new PublicResearch.Result(answer, new JSONArray().put(page.url), new JSONArray().put(source));
    }
}
