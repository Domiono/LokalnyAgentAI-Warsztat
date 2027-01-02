package pl.localagent.ai;

import java.net.URI;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Review saved source links and check literal passages. No page reads or LLM calls. */
final class ResearchAudit059 {
    static final class Request {
        final int index; // -1 for an audit, 0 for an invalid quote request.
        final String quote;
        final int first, second;
        Request(int index, String quote) {
            this.index = index;
            this.quote = quote;
            this.first = this.second = -1;
        }
        Request(int first, int second) {
            this.index = -1;
            this.quote = "";
            this.first = first;
            this.second = second;
        }
        String history() {
            if (first == 0 || second == 0) return "Porównaj wiarygodność dwóch źródeł.";
            if (first > 0) return "Porównaj wiarygodność źródeł S" + first + " i S" + second + ".";
            if (index < 0) return "Oceń wiarygodność źródeł.";
            // A pasted passage may itself contain page instructions. Keep it
            // out of the conversation history passed to a model on later turns.
            String label = index > 0 ? " S" + index : "";
            return "Sprawdź cytat" + label + " (treść pomijam w historii).";
        }
    }

    static final class Result {
        final String answer;
        final JSONObject anchor;
        Result(String answer, JSONObject anchor) {
            this.answer = answer;
            this.anchor = anchor;
        }
    }

    private static final Pattern REVIEW = Pattern.compile(
        "(?:(?:prosze|teraz) )?(?:(?:ocen|sprawdz) (?:wiarygodnosc|niezaleznosc) "
        + "(?:tych |zapisanych |odczytanych )?zrodel|"
        + "czy (?:te )?zrodla sa (?:wiarygodne|niezalezne)|czy moge ufac tym zrodlom)");
    private static final String NUMBER = "(s[0-9]{1,2}|\\[s[0-9]{1,2}\\])";
    private static final String TWO = NUMBER + " (?:i|oraz|z) " + NUMBER;
    private static final Pattern PAIR = Pattern.compile(
        "(?:(?:prosze|teraz) )?(?:(?:(?:ocen|sprawdz|porownaj) (?:wiarygodnosc|niezaleznosc|zgodnosc) "
        + "(?:zrodel )?|(?:porownaj|zestaw) (?:zapisane |odczytane )?zrodla )" + TWO
        + "|czy (?:zrodla )?" + TWO + " (?:sie zgadzaja|zgadzaja sie|mowia to samo|"
        + "sa (?:niezalezne|wiarygodne|zgodne)))");
    private static final String PREFIX = "(?:(?:prosze|teraz) )?(?:sprawdz|zweryfikuj) cytat";
    private static final Pattern START = Pattern.compile("^" + PREFIX + "\\b");
    private static final Pattern QUOTE = Pattern.compile(PREFIX
        + " (?:w zrodle |ze zrodla )?(?:s([1-9])|\\[s([1-9])\\])");
    private static final Pattern SPACE = Pattern.compile("[\\s\\p{Z}]+");
    private static final String USAGE =
        "Wpisz np. „Sprawdź cytat S1: Program wymaga co najmniej 4 GB”. "
        + "Podaj 12–350 znaków z jednego fragmentu. Zachowaj wielkość liter, polskie znaki i interpunkcję.";

    static String literal(Object raw) {
        if (!(raw instanceof String) || ((String)raw).length() > 2048) return "";
        String text = SPACE.matcher(Normalizer.normalize((String)raw, Normalizer.Form.NFC))
            .replaceAll(" ").trim();
        int length = text.codePointCount(0, text.length());
        if (length < 12 || length > 350 || text.indexOf(' ') < 0) return "";
        boolean hasWord = false;
        for (int i = 0; i < text.length();) {
            int cp = text.codePointAt(i), type = Character.getType(cp);
            if (type == Character.CONTROL || type == Character.FORMAT || type == Character.SURROGATE)
                return "";
            if (Character.isLetterOrDigit(cp)) hasWord = true;
            i += Character.charCount(cp);
        }
        return hasWord ? text : "";
    }

    private static int number(String value) {
        String label = value.replace("[", "").replace("]", "");
        return label.length() == 2 ? label.charAt(1) - '0' : 0;
    }

    static Request request(String text) {
        if (text == null) return null;
        text = text.trim();
        int sep = text.indexOf(':');
        String head = SPACE.matcher(NaturalChat.fold(sep < 0 ? text : text.substring(0, sep)))
            .replaceAll(" ").replaceFirst("(?<![ .!?])[ .!?]+$", "");
        if (sep < 0 && REVIEW.matcher(head).matches()) return new Request(-1, "");
        if (sep < 0) {
            Matcher pair = PAIR.matcher(head);
            if (pair.matches()) {
                int offset = pair.group(1) != null ? 1 : 3;
                return new Request(number(pair.group(offset)), number(pair.group(offset+1)));
            }
        }
        if (!START.matcher(head).find()) return null;
        Matcher match = QUOTE.matcher(head);
        if (sep < 0 || !match.matches()) return new Request(0, "");
        String body = text.substring(sep + 1).trim();
        if (body.length() >= 2) {
            int at = "\"„“«".indexOf(body.charAt(0));
            if (at >= 0 && body.charAt(body.length() - 1) == "\"””»".charAt(at))
                body = body.substring(1, body.length() - 1);
        }
        String number = match.group(1) != null ? match.group(1) : match.group(2);
        return new Request(Integer.parseInt(number), literal(body));
    }

    /** Other saved excerpts may be titles, headings or metadata. */
    static List<String> quoted(JSONObject row) {
        if (row == null || !"web".equals(row.opt("kind"))) return Collections.emptyList();
        JSONArray parts = row.optJSONArray("excerpts"), indexes = row.optJSONArray("citation_indexes");
        if (parts == null || parts.length() < 1 || parts.length() > 32
                || indexes == null || indexes.length() < 1 || indexes.length() > 3)
            return Collections.emptyList();
        List<String> selected = new ArrayList<>();
        int previous = -1;
        for (int i = 0; i < indexes.length(); i++) {
            Object value = indexes.opt(i);
            if (!(value instanceof Integer || value instanceof Long)) return Collections.emptyList();
            long index = ((Number)value).longValue();
            if (index < 0 || index >= parts.length() || index == previous) return Collections.emptyList();
            String line = literal(parts.opt((int)index));
            if (line.isEmpty()) return Collections.emptyList();
            previous = (int)index;
            selected.add(line);
        }
        return selected;
    }

    /** Body paragraphs for follow-up queries. Never promote unindexed metadata. */
    static List<String> passages(JSONObject row) {
        List<String> primary = quoted(row);
        if (primary.isEmpty() || !row.has("body_indexes")) return primary;
        JSONArray indexes = row.optJSONArray("body_indexes"), parts = row.optJSONArray("excerpts");
        JSONArray cited = row.optJSONArray("citation_indexes");
        if (indexes == null || indexes.length() < 1 || indexes.length() > parts.length()) return primary;
        int previous = -1;
        Set<Integer> seen = new HashSet<>();
        List<String> all = new ArrayList<>(primary);
        for (int i = 0; i < indexes.length(); i++) {
            Object value = indexes.opt(i);
            if (!(value instanceof Integer || value instanceof Long)) return primary;
            long index = ((Number)value).longValue();
            if (index <= previous || index >= parts.length()) return primary;
            previous = (int)index;
            seen.add(previous);
            String line = literal(parts.opt(previous));
            if (!line.isEmpty() && !all.contains(line)) all.add(line);
        }
        for (int i = 0; i < cited.length(); i++) {
            if (!seen.contains(cited.optInt(i))) return primary;
        }
        return all;
    }

    static final class Source {
        final String host;
        final JSONObject row;
        final List<String> parts;
        Source(String host, JSONObject row) {
            this.host = host;
            this.row = row;
            this.parts = passages(row);
        }
    }

    static List<Source> sources(JSONObject anchor) {
        if (anchor == null || !"research".equals(anchor.opt("kind"))) return Collections.emptyList();
        JSONArray urls = anchor.optJSONArray("sources"), rows = anchor.optJSONArray("read_sources");
        int limit = Boolean.TRUE.equals(anchor.opt("research_bundle")) ? 9 : 3;
        if (urls == null || rows == null || urls.length() != rows.length()
                || urls.length() < 1 || urls.length() > limit) return Collections.emptyList();
        for (int i = 0; i < urls.length(); ++i) {
            Object url = urls.opt(i);
            if (!(url instanceof String) || ((String)url).length() > 800
                    || !((String)url).matches("https://[A-Za-z0-9._~%:/-]+"))
                return Collections.emptyList();
        }
        if (SourceLinks053.verified(anchor).size() != urls.length()) return Collections.emptyList();
        Set<String> seen = new HashSet<>();
        List<Source> result = new ArrayList<>();
        for (int i = 0; i < urls.length(); ++i) {
            URI url = URI.create(urls.optString(i));
            String host = url.getHost().toLowerCase(Locale.ROOT);
            String path = url.getRawPath();
            if (!seen.add(host + (path == null || path.isEmpty() ? "/" : path)))
                return Collections.emptyList();
            result.add(new Source(host.replaceFirst("^www\\.", ""), rows.optJSONObject(i)));
        }
        return result;
    }

    private static final Pattern RANGE = Pattern.compile(" ?[-–—] ?[0-9]");
    private static final Pattern RATIO = Pattern.compile(" ?[/⁄∕] ?[a-zA-Z]");
    private static final Pattern WITH_UNIT = Pattern.compile("[0-9] ?[a-zA-Z]{1,5}$");

    private static boolean joined(String text, int at, boolean left) {
        if (left ? at == 0 : at == text.length()) return false;
        int inner = left ? text.codePointAt(at) : text.codePointBefore(at);
        int outer = left ? text.codePointBefore(at) : text.codePointAt(at);
        int type = Character.getType(outer);
        if ((Character.isLetterOrDigit(inner) || inner == '_')
                && (Character.isLetterOrDigit(outer) || outer == '_' || type == Character.NON_SPACING_MARK
                    || type == Character.COMBINING_SPACING_MARK || type == Character.ENCLOSING_MARK)) return true;
        int beyond = left ? at - Character.charCount(outer) : at + Character.charCount(outer);
        int farther = left ? (beyond > 0 ? text.codePointBefore(beyond) : -1)
                           : (beyond < text.length() ? text.codePointAt(beyond) : -1);
        // Do not turn a transfer rate into a storage quantity.
        if (Character.isLetterOrDigit(inner) && "/⁄∕".indexOf(outer) >= 0
                && Character.isLetterOrDigit(farther)) return true;
        if (!left && Character.isLetter(inner) && RATIO.matcher(text).region(at, text.length()).lookingAt()
                && WITH_UNIT.matcher(text).region(0, at).find()) return true;
        if (Character.isDigit(inner)) {
            if (left && (".,".indexOf(outer) >= 0 || ResearchChecks059.modified(text.substring(0, at))))
                return true;
            if (!left && ("%‰‱°".indexOf(outer) >= 0
                    || (outer == ' ' && "%‰‱°".indexOf(farther) >= 0)
                    || RANGE.matcher(text).region(at, text.length()).lookingAt())) return true;
            if (".,:/ '’–—-".indexOf(outer) >= 0 && Character.isDigit(farther)) return true;
        }
        // A quote ending in "4." inside "4.5" would still split a number.
        if (".,:/".indexOf(inner) >= 0 && Character.isDigit(outer)) {
            if (left && at + 1 < text.length()) return Character.isDigit(text.codePointAt(at + 1));
            if (!left && at > 1) return Character.isDigit(text.codePointBefore(at - 1));
        }
        return false;
    }

    static boolean contains(String text, String quote) {
        if (quote.isEmpty()) return false;
        for (int i = text.indexOf(quote); i >= 0; i = text.indexOf(quote, i + 1)) {
            if (!joined(text, i, true) && !joined(text, i + quote.length(), false)) return true;
        }
        return false;
    }

    private static String review(List<Source> sources) {
        Set<String> hosts = new HashSet<>();
        List<String> quotes = new ArrayList<>();
        for (Source source : sources) {
            hosts.add(source.host);
            quotes.add(source.parts.isEmpty() ? null : source.parts.get(0));
        }
        StringBuilder out = new StringBuilder();
        if (sources.size() == 1) out.append("Mam jeden odczyt. Brakuje drugiego źródła do porównania.");
        else if (hosts.size() == 1) out.append(
            "Wszystkie odczyty pochodzą z jednej witryny. Brakuje niezależnego potwierdzenia.");
        else out.append("Widzę więcej niż jedną domenę. Te witryny mogą mieć wspólnego wydawcę.");
        String flags = ResearchChecks059.summary(quotes, true).trim();
        if (!flags.isEmpty()) out.append("\n").append(flags);
        for (int i = 0; i < sources.size(); ++i) {
            Source source = sources.get(i);
            out.append("\n[S").append(i + 1).append("] ").append(source.host)
                .append(" • ").append(CaptureTime053.label(source.row));
        }
        if (quotes.contains(null)) out.append(
            "\nW części zapisów brak oznaczeń cytatów. Pominąłem je przy porównaniu treści.");
        return out.append("\nCzas odczytu nie określa daty publikacji. Sprawdź autora, datę i źródło danych."
                + " Korzystam tylko z zapisanych odczytów.").toString();
    }

    private static void appendCitation(StringBuilder out, int index, Source source, List<String> lines) {
        out.append("\n[S").append(index).append("] ").append(source.row.optString("url"))
            .append("\n").append(CaptureTime053.label(source.row));
        for (String line : lines) out.append("\n• „").append(line).append("”");
    }

    private static String comparePair(List<Source> sources, int first, int second) {
        if (first == second || first < 1 || first > 9 || second < 1 || second > 9)
            return "Podaj dwa różne numery od S1 do S9, np. „Porównaj wiarygodność S1 i S2”.";
        if (Math.max(first, second) > sources.size())
            return "W ostatnim zestawieniu nie ma obu wskazanych źródeł. Sprawdź ich numery.";
        Source a = sources.get(first-1), b = sources.get(second-1);
        List<String> left = quoted(a.row), right = quoted(b.row);
        StringBuilder out = new StringBuilder("Porównuję zapisane źródła [S").append(first)
            .append("] i [S").append(second).append("] bez pobierania stron.\n");
        out.append(a.host.equals(b.host)
            ? "Obie strony pochodzą z jednej witryny. Brakuje niezależnego potwierdzenia."
            : "Nazwy domen są różne. Witryny mogą mieć wspólnego wydawcę.");
        String table=TableComparison075.report(first,a.row,second,b.row);
        out.append("\n").append(left.isEmpty() || right.isEmpty()
            ? table.isEmpty() ? "Brakuje oznaczeń cytatów. Nie porównuję treści na podstawie tytułów lub opisów."
                : "Nie ma cytatów z akapitów. Korzystam tylko z zapisanych tabel."
            : ResearchChecks059.pairSummary(first, left, second, right));
        if(!table.isEmpty())out.append("\n").append(table);
        appendCitation(out, first, a, left);
        appendCitation(out, second, b, right);
        return out.append("\nCzas odczytu nie określa daty publikacji. Sprawdź autora i pochodzenie danych.")
            .toString();
    }

    /** An explicit summary can reopen earlier rounds, without treating them as current. */
    private static boolean onlyPrevious(JSONObject anchor) {
        if (anchor == null || !"research".equals(anchor.opt("kind")) || anchor.has("research_bundle")
                || anchor.has("research_direct") || !(anchor.opt("research_query") instanceof String))
            return false;
        JSONArray links = anchor.optJSONArray("sources"), current = anchor.optJSONArray("read_sources");
        JSONArray rows = anchor.optJSONArray("research_all");
        Object turn = anchor.opt("research_round");
        if (links == null || links.length() != 0 || current == null || current.length() != 0
                || rows == null || rows.length() < 1 || !(turn instanceof Integer || turn instanceof Long))
            return false;
        long n = ((Number)turn).longValue();
        if ((n != 2 && n != 3) || rows.length() > (n == 2 ? 3 : 9)) return false;
        try {
            PublicSearchPolicy.check(anchor.getString("research_query"));
            // All previously seen URLs must still match each earlier citation, in order.
            List<Source> previous = sources(new JSONObject().put("kind", "research")
                .put("research_bundle", true).put("sources", anchor.optJSONArray("research_seen"))
                .put("read_sources", rows));
            for (Source source : previous) if (source.parts.isEmpty()) return false;
            return !previous.isEmpty();
        } catch (org.json.JSONException | java.io.IOException invalid) {
            return false;
        }
    }

    static Result result(JSONObject anchor, Request item) {
        List<Source> sources = sources(anchor);
        JSONObject keep = !sources.isEmpty() || onlyPrevious(anchor) ? anchor : null;
        if (item.index >= 0 && item.quote.isEmpty()) return new Result(USAGE, keep);
        if (sources.isEmpty() && keep != null) return new Result(
            "W ostatnim kroku nie było nowego odczytu. Wcześniejsze fragmenty są nadal zapisane. "
            + "Napisz „Podsumuj wszystkie znalezione źródła”, aby zobaczyć ich numery.", keep);
        if (sources.isEmpty()) return new Result(
            "Potrzebuję odpowiedzi z potwierdzonymi odczytami [S#]. Najpierw porównaj dwie strony.", null);
        if (item.first >= 0) return new Result(comparePair(sources, item.first, item.second), keep);
        int i = item.index;
        if (i < 0) return new Result(review(sources), keep);
        if (i < 1 || i > sources.size()) return new Result(
            "W ostatnim zestawieniu nie ma takiego źródła.", keep);
        Source selected = sources.get(i - 1);
        if (selected.parts.isEmpty()) return new Result(
            "Brakuje oznaczeń cytatów w tym zapisie. Nie mogę sprawdzić go dosłownie.", keep);
        boolean found = false;
        List<String> others = new ArrayList<>();
        for (int n = 1; n <= sources.size(); ++n) {
            for (String part : sources.get(n - 1).parts) {
                if (!contains(part, item.quote)) continue;
                if (i == n) found = true;
                else others.add("[S" + n + "]");
                break;
            }
        }
        String lead = found
            ? "Znalazłem ten cytat w zapisanym fragmencie [S" + i + "] z " + selected.host + ".\n"
                + CaptureTime053.label(selected.row)
                + "\nZgodność tekstu nie potwierdza prawdziwości informacji."
            : "Nie znalazłem tego cytatu w zapisanych fragmentach [S" + i + "]. "
                + "Na stronie może być więcej treści.";
        if (!others.isEmpty()) lead += "\nTen sam tekst znalazłem w " + String.join(", ", others) + ".";
        return new Result(lead + "\nSprawdziłem zapis bez ponownego pobierania stron.", keep);
    }
}
