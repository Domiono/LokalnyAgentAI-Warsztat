package pl.localagent.ai;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Word limits for locally generated text only. Never executes or truncates a draft. */
final class WritingCheck059 {
    static final int RETRY_WORDS = 30, RETRY_QUERY = 1200, RETRY_DRAFT = 600, MAX_DISPLAY = 8000;

    static final class Limit {
        final int words;
        final boolean maximum;
        Limit(int words, boolean maximum) {
            this.words = words;
            this.maximum = maximum;
        }
        boolean accepts(int n) { return maximum ? n > 0 && n <= words : n == words; }
        String target() { return (maximum ? "najwyżej " : "dokładnie ") + amount(words); }
    }

    interface Generator {
        String write(JSONObject payload) throws Exception;
    }

    private static final Map<String, Integer> NUMBERS = new LinkedHashMap<>();
    static {
        String[] forms = {
            "jedno jeden jednym jednego", "dwa dwie dwoch", "trzy trzech", "cztery czterech",
            "piec pieciu", "szesc szesciu", "siedem siedmiu", "osiem osmiu",
            "dziewiec dziewieciu", "dziesiec dziesieciu", "jedenascie jedenastu",
            "dwanascie dwunastu", "trzynascie trzynastu", "czternascie czternastu",
            "pietnascie pietnastu", "szesnascie szesnastu", "siedemnascie siedemnastu",
            "osiemnascie osiemnastu", "dziewietnascie dziewietnastu", "dwadziescia dwudziestu"
        };
        for (int i = 0; i < forms.length; i++) {
            for (String word : forms[i].split(" ")) NUMBERS.put(word, i + 1);
        }
    }

    private static final String NUMBER = "(?:[1-9][0-9]{0,2}|" + String.join("|", NUMBERS.keySet()) + ")";
    private static final String MAXIMUM = "(?:do|maksymalnie|maks\\.?|max\\.?|co najwyzej|najwyzej|nie wiecej niz|limit(?: to)?)";
    private static final String EXACT = "(?:dokladnie|tylko|w|na|ma miec|napisz|uloz|odpowiedz|uzyj|uzywajac|podaj)";
    private static final Pattern REQUEST = Pattern.compile(
        "(?:^|[ ,.!?])(?:(?:w |na )?(" + MAXIMUM + ") |(?:w |na )?" + EXACT + " )?"
        + "(" + NUMBER + ") (?:slowach|slow|slowa|slowie|slowo)(?=$|[ ,.!?])");
    private static final Pattern QUOTED = Pattern.compile(
        "„[^”]*”|“[^”]*”|«[^»]*»|\"[^\"]*\"|\\x60[^\\x60]*\\x60");
    private static final Pattern AMBIGUOUS = Pattern.compile(
        "(?:^|[ ,.!?])(?:od " + NUMBER + " do|(?:mniej|wiecej) niz|co najmniej|minimum|okolo|"
        + "w przyblizeniu|pod tytulem|zatytulowan[a-z]*|kazd[a-z]*|nie (?:pisz|w|na|uzywaj|dokladnie)|zamiast|lub|albo)(?:[ ,.!?]|$)");

    static String amount(int n) {
        int unit = n % 10, last = n % 100;
        boolean few = unit >= 2 && unit <= 4 && !(last >= 12 && last <= 14);
        return n + (n == 1 ? " słowo" : few ? " słowa" : " słów");
    }

    static Limit request(String text) {
        if (text == null || text.isEmpty() || text.length() > MAX_DISPLAY) return null;
        // Count instructions only, excluding quotes and source text after a colon.
        text = text.replaceFirst("(?iu)\\blimit\\s*:\\s*", "limit ");
        int colon = text.indexOf(':');
        String command = colon < 0 ? text : text.substring(0, colon);
        String clean = NaturalChat.fold(QUOTED.matcher(command).replaceAll(" ")).replaceAll("\\s+", " ");
        clean = clean.replaceFirst("\\((" + NUMBER + " (?:slow|slowa|slowo))\\)([.!?]*)$", ". $1$2");
        clean = clean.replaceFirst("^(?:(?:a|teraz|bob|bobie|prosze)[ ,]+){1,4}", "");
        if (AMBIGUOUS.matcher(clean.replace("nie wiecej niz", "maksymalnie")).find()) return null;
        Limit found = null;
        Matcher match = REQUEST.matcher(clean);
        while (match.find()) {
            String prefix = clean.substring(match.start(), match.start(2));
            if (prefix.matches("[ ,.!?]*")) {
                String prior = clean.substring(0, match.start()).trim();
                if ((!prior.isEmpty() && ".?!–—".indexOf(prior.charAt(prior.length()-1)) < 0)
                        || !clean.substring(match.end()).matches("[ .!?]*")) continue;
            }
            String raw = match.group(2);
            int n = NUMBERS.containsKey(raw) ? NUMBERS.get(raw) : Integer.parseInt(raw);
            boolean maximum = match.group(1) != null;
            if (found != null && (found.words != n || found.maximum != maximum)) return null;
            found = new Limit(n, maximum);
        }
        return found;
    }

    private static boolean word(int code) {
        int type = Character.getType(code);
        return Character.isLetterOrDigit(code) || type == Character.LETTER_NUMBER || type == Character.OTHER_NUMBER;
    }

    /** Keep composed/decomposed letters, e-mail and 3,14 as single words. */
    static int count(String text) {
        int total = 0;
        boolean active = false;
        for (int i = 0; i < text.length();) {
            int c = text.codePointAt(i), type = Character.getType(c), end = i + Character.charCount(c);
            if (word(c)) {
                if (!active) total++;
                active = true;
            } else if (active && (type == Character.NON_SPACING_MARK || type == Character.ENCLOSING_MARK
                    || type == Character.COMBINING_SPACING_MARK)) {
                // A combining mark belongs to the preceding word.
            } else if (active && end < text.length() && "-‐‑'’".indexOf(c) >= 0 && word(text.codePointAt(end))) {
                // Internal hyphen or apostrophe.
            } else if (active && end < text.length() && (c == '.' || c == ',')
                    && Character.isDigit(text.codePointBefore(i)) && Character.isDigit(text.codePointAt(end))) {
                // Decimal separator.
            } else {
                active = false;
            }
            i = end;
        }
        return total;
    }

    static String instruction(Limit limit) {
        return " Użytkownik prosi o tekst twórczy. Napisz po polsku " + limit.target()
                + ". Podaj tylko gotowy tekst, bez tytułu, numerowania i komentarza.";
    }

    private static JSONObject message(String role, String content) throws JSONException {
        return new JSONObject().put("role", role).put("content", content);
    }

    static JSONArray correction(Limit limit, String query, String draft, int actual) throws JSONException {
        String edit = (actual < limit.words ? "Dodaj " : "Usuń ") + amount(Math.abs(limit.words - actual)) + ". ";
        return new JSONArray().put(message("system", "Jesteś redaktorem. Popraw długość tekstu, zachowując temat i styl. "
                + "Podaj tylko gotowy tekst, bez tytułu i komentarza."))
                .put(message("user", query)).put(message("assistant", draft))
                .put(message("user", "Tekst ma " + amount(actual) + ". " + edit + "Napisz " + limit.target() + "."));
    }

    static String checked(String query, JSONObject payload, Generator model) throws Exception {
        Limit limit = request(query);
        String draft = model.write(payload);
        if (limit == null) return draft;
        if (draft == null || draft.trim().isEmpty()) throw new IOException("Model nie zwrócił gotowego tekstu.");
        if (draft.length() > MAX_DISPLAY) return "Odpowiedź była za długa, żeby pokazać ją w całości. Nie przycinam tekstu.";
        int actual = count(draft);
        if (limit.accepts(actual)) return draft;
        String best = draft;
        int size = actual;
        if (limit.words <= RETRY_WORDS && query.length() <= RETRY_QUERY && draft.length() <= RETRY_DRAFT
                && !Thread.currentThread().isInterrupted()) {
            try {
                JSONObject retry = new JSONObject().put("model", payload.optString("model", "local"))
                        .put("temperature", 0.65).put("max_tokens", Math.max(64, limit.words * 5 + 24))
                        .put("messages", correction(limit, query, draft, actual));
                String revised = model.write(retry);
                if (revised != null && !revised.trim().isEmpty() && revised.length() <= MAX_DISPLAY) {
                    int n = count(revised);
                    if (limit.accepts(n)) return revised;
                    if (n > 0 && (size == 0 || Math.abs(n-limit.words) < Math.abs(size-limit.words))) {
                        best = revised;
                        size = n;
                    }
                }
            } catch (InterruptedException stopped) {
                Thread.currentThread().interrupt();
                throw stopped;
            } catch (Exception unavailable) {
                // The first complete draft remains available. Do not retry again.
            }
        }
        String notice = "Nie dotrzymałem limitu. Miało być " + limit.target() + ". Tekst ma " + amount(size) + ".";
        String response = notice + "\n\n" + best;
        return size > 0 && response.length() <= MAX_DISPLAY ? response : notice;
    }
}
