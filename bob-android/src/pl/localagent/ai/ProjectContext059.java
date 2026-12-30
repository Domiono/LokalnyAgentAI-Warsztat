package pl.localagent.ai;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;

/** Bounded navigation of one local text file. Never replays a previous command. */
final class ProjectContext059 {
    static final String SCOPE = "local_text059";
    static final int LIMIT = 80000;
    static final String MISSING = "Najpierw odczytaj plik w bieżącym projekcie, np. „Pokaż wiersze 1–10 w pliku main.py”.";
    static final String CHANGED = "Plik zmienił się od ostatniego odczytu. Podaj ponownie jego nazwę i zakres.";
    static final String FAILED = "Nie udało się odczytać projektu. Sprawdź dostęp do pliku tekstowego UTF-8 do 80 kB.";
    private static final String BAD_RANGE = "Podaj poprawny zakres do 40 wierszy.";
    private static final Pattern PREFIX = Pattern.compile(
        "(?iu)^(?:(?:hej|cze[sś][cć]|witaj)[ ,]+)?(?:bob(?:ie)?[ ,]+)?(?:prosz[eę][ ,]+)?"
        + "(?:(?:czy )?(?:mo[zż]esz|m[oó]g[lł]by[sś]|mog[lł]aby[sś]) (?:mi )?)?"
    );
    private static final Pattern VERB = Pattern.compile(
        "(?iu)^(?:poka[zż](?:a[cć])?|pokaza[cć]|odczytaj|odczyta[cć]|przeczytaj|przeczyta[cć]|wy[sś]wietl)"
        + " +(?:mi +)?(?=(?:wiersz|lini|plik ))"
    );
    private static final Pattern EXPLICIT = Pattern.compile(
        "(?iu)poka[zż] +(?:wiersz(?:e|y)?|lini(?:[eę]|i|jk[eę]|jki)) +(?:od +)?"
        + "([0-9]{1,8})(?: *(?:–|-|do) *([0-9]{1,8}))? +(?:w|z) +pliku +(.+)"
    );
    private static final String LINE = "(?:wiersz(?:e|y|u)?|lini(?:e|i|jke|jki|jek|jce))";
    private static final Pattern LINE_MATCH = Pattern.compile(LINE);
    private static final Pattern VERBS = Pattern.compile(
        "^(?:a teraz |teraz |a )?(?:(?:pokaz|pokazac|odczytaj|odczytac|przeczytaj|wyswietl) (?:mi )?)?");
    private static final Pattern RANGE = Pattern.compile("(?:(?:co jest|co widzisz) w )?(?:" + LINE + " )?(?:od )?([0-9]{1,8})"
        + "(?: *(?:–|-|do) *([0-9]{1,8}))?(?: (?:w tym|z tego) pliku)?");
    private static final Pattern NEIGHBOUR = Pattern.compile(
        "(nastepne|nastepnych|kolejne|kolejnych|poprzednie|poprzednich|pierwsze|pierwszych|ostatnie|ostatnich)"
        + "(?: ([0-9]{1,4}))?(?: (" + LINE + "))?(?: (?:w tym|z tego) pliku)?");
    private static final List<String> EXPLAIN = Arrays.asList(
        "wyjasnij ten fragment", "wyjasnij ten fragment kodu", "co robi ten kod",
        "co robi ta funkcja", "co robi ten fragment", "wytlumacz ten fragment");
    private static final List<String> UNCLEAR = Arrays.asList(
        "nie rozumiem", "nie rozumiem tego", "wyjasnij prosciej", "wyjasnij to prosciej",
        "wytlumacz prosciej", "wytlumacz to prosciej", "podaj przyklad", "pokaz przyklad");
    private static final List<String> EXAMPLE = Arrays.asList(
        "nie rozumiem tego kodu", "wyjasnij na przykladzie", "pokaz na przykladzie",
        "wytlumacz na przykladzie", "pokaz to na przykladzie");
    private static final List<String> TOOL = Arrays.asList(
        "jakiego narzedzia uzyles", "czym to zrobiles", "jak to sprawdziles",
        "jak to odczytales", "jakim narzedziem to zrobiles");
    private static final List<String> WHICH = Arrays.asList(
        "ktory to plik", "jaki to plik", "co to za plik", "z ktorego pliku to jest",
        "ktory plik czytales", "o jaki plik chodzi", "jaki zakres pokazales", "ktore wiersze pokazales");
    private static final List<String> NEXT = Arrays.asList("nastepne", "nastepnych", "kolejne", "kolejnych");

    static final class Request {
        final String action, path;
        final int start, end;
        Request(String action, String path, int start, int end) {
            this.action = action;
            this.path = path;
            this.start = start;
            this.end = end;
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

    interface Read {
        byte[] file(String path) throws Exception;
    }

    private static boolean local(JSONObject a) {
        return a != null && "project_read".equals(a.opt("kind")) && (SCOPE.equals(a.opt("scope"))
                || (a.has("located_path") && !a.has("scope")));
    }

    static Request request(String text, JSONObject anchor) {
        if (text == null || text.isEmpty() || text.length() > 600 || text.contains("\n") || text.contains("\r")) return null;
        String raw = PREFIX.matcher(text.trim()).replaceFirst("");
        if (VERB.matcher(raw).find()) {
            raw = VERB.matcher(raw).replaceFirst("pokaz ").replaceFirst("(?<![?!])[?!]+$", "");
            raw = raw.replaceFirst("(?<![.])[.]+$", "").trim().replace('„', '"').replace('”', '"').replace('“', '"');
            Matcher direct = EXPLICIT.matcher(raw);
            if (direct.matches()) {
                String path = direct.group(3).trim().replaceFirst("^[\\x22\\x27]", "").replaceFirst("[\\x22\\x27]$", "");
                int start = Integer.parseInt(direct.group(1));
                return new Request("range", path, start, direct.group(2) == null ? start : Integer.parseInt(direct.group(2)));
            }
            String[] original = ProjectReadPolicy.command(raw);
            if (original != null && "read".equals(original[0])) return new Request("read", original[1], 1, 40);
        }
        String t = Everyday059.phrase(text);
        boolean local = local(anchor);
        if (t.equals("pokaz znaleziony plik") || t.equals("odczytaj znaleziony plik") || t.equals("pokaz ten plik"))
            return new Request("read", null, 1, 40);
        if (local && EXPLAIN.contains(t)) return new Request("explain", null, 0, 0);
        if (local && SCOPE.equals(anchor.opt("scope")) && (UNCLEAR.contains(t) || EXAMPLE.contains(t))) {
            boolean hint = UNCLEAR.contains(t) && Boolean.TRUE.equals(anchor.opt("range_hint"));
            return new Request(hint ? "hint" : "example", null, 0, 0);
        }
        if (local && TOOL.contains(t)) return new Request("tool", null, 0, 0);
        if (WHICH.contains(t) && (local || t.contains("plik"))) return new Request("which", null, 0, 0);
        String body = VERBS.matcher(t).replaceFirst("");
        Matcher m = RANGE.matcher(body);
        if (m.matches() && (LINE_MATCH.matcher(body).find() || (local && body.startsWith("od ") && m.group(2) != null))) {
            int start = Integer.parseInt(m.group(1));
            return new Request("range", null, start, m.group(2) == null ? start : Integer.parseInt(m.group(2)));
        }
        m = NEIGHBOUR.matcher(body);
        if (m.matches() && (m.group(3) != null || (local && m.group(2) != null))) {
            if (!local && NEXT.contains(m.group(1))) return null; // Existing GitHub continuation.
            String action = NEXT.contains(m.group(1)) ? "next" : m.group(1).startsWith("poprzed") ? "previous"
                    : m.group(1).startsWith("pierwsz") ? "first" : "last";
            return new Request(action, null, m.group(2) == null ? -1 : Integer.parseInt(m.group(2)), 0);
        }
        return null;
    }

    private static boolean pathOk(String path) {
        if (path == null || path.isEmpty() || path.length() > 400 || path.contains(":") || path.contains("\\")) return false;
        for (int i = 0; i < path.length(); i++) if (path.charAt(i) < 32 || path.charAt(i) == 127) return false;
        for (String part : path.split("/", -1)) if (part.isEmpty() || part.startsWith(".")) return false;
        return true;
    }

    private static boolean valid(JSONObject a) {
        if (a == null || !SCOPE.equals(a.opt("scope"))) return false;
        for (String key : new String[]{"first", "last", "width", "total"})
            if (!(a.opt(key) instanceof Integer)) return false;
        int first = a.optInt("first"), last = a.optInt("last"), width = a.optInt("width"), total = a.optInt("total");
        return first >= 1 && first <= last && last <= total && total <= LIMIT
                && last-first+1 <= width && width <= 40 && a.opt("revision") instanceof String
                && a.optString("revision").matches("[a-f0-9]{64}");
    }

    private static String revision(String project, String path, byte[] raw) throws Exception {
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        sha.update((project+"\0"+path+"\0").getBytes(StandardCharsets.UTF_8));
        StringBuilder out = new StringBuilder(64);
        for (byte b : sha.digest(raw)) out.append(Character.forDigit((b & 255) >>> 4, 16)).append(Character.forDigit(b & 15, 16));
        return out.toString();
    }

    private static String describe(JSONObject a) {
        return "Ostatnio czytałem plik " + a.optString("path") + ", wiersze " + a.optInt("first")
                + "–" + a.optInt("last") + " z " + a.optInt("total") + ".";
    }

    private static Result rangeHelp(JSONObject a, String message) throws Exception {
        // The last valid page stays selected. Future reads recheck the project and revision.
        if (!valid(a)) return new Result(message, null);
        String hint = " W ostatnim odczycie numery wierszy były od 1 do " + a.optInt("total")
                + ". Napisz np. „Pokaż wiersz 1”.";
        return new Result(message + hint, new JSONObject(a.toString()).put("range_hint", true));
    }

    private static final Pattern EXPRESSION = Pattern.compile(
        "return +([A-Za-z_][A-Za-z0-9_]{0,40}) *([+*/-]) *([A-Za-z_][A-Za-z0-9_]{0,40})");
    private static final Pattern DEFINITION = Pattern.compile(
        "(?:async +)?(?:def|func) +([A-Za-z_][A-Za-z0-9_]{0,40})\\([^)]{0,120}\\) *:.*");
    private static final Pattern UNSUITABLE = Pattern.compile(
        "(?i)(?:^|_)(?:password|passwd|haslo|secret|token|key|credential|true|false|none|null|self)(?:_|$)");

    private static String example(int line, Matcher expr) {
        // Fixed positive numbers only. Never evaluate the file's expression.
        String left = expr.group(1), op = expr.group(2), right = expr.group(3);
        int b = left.equals(right) ? 6 : 3;
        String inputs = left.equals(right) ? left + " = 6" : left + " = 6 i " + right + " = 3";
        String symbol = op.equals("*") ? "×" : op.equals("/") ? "÷" : op.equals("-") ? "−" : op;
        int value = op.equals("+") ? 6+b : op.equals("-") ? 6-b : op.equals("*") ? 6*b : 6/b;
        return "Wiersz " + line + ". Przyjmijmy " + inputs + ". Wtedy 6 " + symbol + " " + b + " = " + value + ".";
    }

    private static String explain(JSONObject a, String[] lines, boolean simplified) {
        List<String> facts = new ArrayList<>();
        facts.add(describe(a));
        String path = a.optString("path").toLowerCase(Locale.ROOT);
        if (path.endsWith(".py") || path.endsWith(".gd")) {
            for (int n = a.optInt("first"); n <= a.optInt("last"); n++) {
                String raw = lines[n-1];
                if (raw.length() > 180 || !ProjectReadPolicy.scrub(raw).equals(raw)) continue;
                Matcher func = DEFINITION.matcher(raw.trim());
                Matcher expr = EXPRESSION.matcher(raw.trim());
                if (!simplified && func.matches()) {
                    facts.add("Wiersz " + n + " wygląda na definicję funkcji " + func.group(1) + ".");
                } else if (expr.matches() && !UNSUITABLE.matcher(expr.group(1)).find()
                        && !UNSUITABLE.matcher(expr.group(3)).find()) {
                    if (simplified) {
                        facts.add(example(n, expr));
                    } else {
                        String op = expr.group(2);
                        String noun = op.equals("+") ? "sumę" : op.equals("-") ? "różnicę" : op.equals("*") ? "iloczyn" : "iloraz";
                        facts.add("Dla liczb wyrażenie z wiersza " + n + " oblicza " + noun + " wartości " + expr.group(1) + " i " + expr.group(3) + ".");
                    }
                }
                if (facts.size() == 5) break;
            }
        }
        if (simplified && facts.size() == 1)
            facts.add("Nie widzę tu prostego działania na dwóch liczbach. Wskaż wiersz ze zwracanym wyrażeniem.");
        else if (facts.size() == 1)
            facts.add("W tym fragmencie nie rozpoznałem prostej definicji funkcji ani zwracanego wyrażenia.");
        facts.add("Nie uruchamiałem kodu.");
        return String.join("\n", facts);
    }

    static Result run(Request cmd, JSONObject a, String project, Read read) throws Exception {
        String action = cmd.action, path = cmd.path;
        int start = cmd.start, end = cmd.end, width;
        boolean prior = path == null;
        if (prior) {
            if (!local(a) || !project.equals(a.opt("project"))) return new Result(MISSING, null);
            if (SCOPE.equals(a.opt("scope"))) {
                if (!valid(a) || !(a.opt("path") instanceof String)) return new Result(MISSING, null);
                path = a.getString("path");
            } else if ((action.equals("read") || action.equals("range")) && a.opt("located_path") instanceof String) {
                path = a.getString("located_path");
            } else return new Result(MISSING, null);
        }
        if (!pathOk(path)) return new Result(prior ? MISSING : FAILED, null);
        if (prior && Boolean.TRUE.equals(a.opt("range_hint"))) {
            a = new JSONObject(a.toString());
            a.remove("range_hint");
        }
        if (action.equals("hint")) return rangeHelp(a, BAD_RANGE);
        if (action.equals("read") || action.equals("range")) {
            if (start < 1 || start > end || end-start >= 40) return rangeHelp(prior ? a : null, BAD_RANGE);
            width = end-start+1;
        } else if (action.equals("which")) {
            return new Result(describe(a), a);
        } else if (action.equals("tool")) {
            return new Result("Użyłem lokalnego podglądu pliku. Znam ścieżkę i zakres odczytu. "
                    + "Przed kolejnym odczytem porównam wersję pliku. Nie zapisywałem zmian.", a);
        } else {
            width = start == -1 || action.equals("explain") || action.equals("example") ? a.optInt("width") : start;
            if (width < 1 || width > 40) return rangeHelp(a, BAD_RANGE);
        }

        // Obtain exactly one bounded snapshot through the application's SAF reader.
        byte[] bytes = read.file(path);
        if (bytes == null || bytes.length > LIMIT) return new Result(FAILED, null);
        String digest = revision(project, path, bytes);
        if (prior && SCOPE.equals(a.opt("scope")) && !digest.equals(a.opt("revision"))) return new Result(CHANGED, null);
        String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();
        if (prior && SCOPE.equals(a.opt("scope"))) {
            String[] lines = text.split("\\r\\n|\\n|\\r", -1);
            int total = lines.length - (lines[lines.length-1].isEmpty() ? 1 : 0);
            if (total != a.optInt("total")) return new Result(MISSING, null);
            if (action.equals("explain") || action.equals("example"))
                return new Result(explain(a, lines, action.equals("example")), a);
            if (action.equals("next")) {
                start = a.optInt("last")+1;
                if (start > total) return new Result("To już koniec odczytanego pliku.", a);
                end = Math.min(start+width-1, total);
            } else if (action.equals("previous")) {
                end = a.optInt("first")-1;
                if (end < 1) return new Result("To już początek odczytanego pliku.", a);
                start = Math.max(1, end-width+1);
            } else if (action.equals("first")) {
                start = 1;
                end = Math.min(width, total);
            } else if (action.equals("last")) {
                end = total;
                start = Math.max(1, end-width+1);
            }
        }
        ProjectReadPolicy.Slice page = ProjectReadPolicy.render(path, text, start, end,
                action.equals("read"), action.equals("previous") || action.equals("last"));
        if (prior && SCOPE.equals(a.opt("scope")) && page.total > 0 && start > page.total && page.first == 0)
            return rangeHelp(a, "Nie ma takiego wiersza w tym pliku.");
        if (page.first == 0) return new Result(page.answer, null);
        JSONObject details = new JSONObject().put("kind", "project_read").put("scope", SCOPE).put("project", project)
                .put("path", path).put("first", page.first).put("last", page.last).put("width", width)
                .put("total", page.total).put("revision", digest);
        return new Result(page.answer, details);
    }
}
