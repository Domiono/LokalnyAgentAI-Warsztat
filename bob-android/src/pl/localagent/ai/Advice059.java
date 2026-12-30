package pl.localagent.ai;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;
import org.json.JSONTokener;

/**
 * Local verified lessons and reversible negative feedback. A fingerprint identifies
 * the exact task/lesson pair without retaining a second copy of the user's notes.
 * Never send job IDs, URLs, paths or opaque evidence to the model.
 */
final class Advice059 {
    static final String PREFERENCE = "muted_lessons059";
    private static final int MAX_ROWS = 50;
    private static final int MAX_MUTED = 50;
    private static final int MAX_RESULTS = 3;
    private static final Pattern KEY = Pattern.compile("[0-9a-f]{64}");
    private static final Pattern SENSITIVE = Pattern.compile(
        "(?:\\b(?:api[ _-]?key|secret|private[ _-]?key|credential|bearer|password|token|haslo|pesel|pin)\\b"
        + "|(?:gh[pousr]_|github_pat_|tvly-|sk-[a-z0-9]{10})|://[^\\s/]*@|[\\x00-\\x08\\x0b-\\x1f\\x7f])"
    );
    private static final Pattern WORD = Pattern.compile("[a-z0-9_]{2,48}");
    private static final Set<String> STOP = new HashSet<>(Arrays.asList(
        "aby", "albo", "ale", "bez", "chce", "czy", "dla", "gdzie", "jak", "jaka", "jaki",
        "jakie", "jest", "mam", "moje", "mozna", "napraw", "oraz", "podaj", "pokaz", "popraw",
        "przy", "rozwiazanie", "sie", "ten", "tego", "tym", "to", "zrob", "stworz", "wygeneruj"
    ));
    private static final Set<String> SHORT = new HashSet<>(Arrays.asList("ci", "3d", "ai", "gd"));
    private static final Map<String,String> ALIASES = new HashMap<>();
    private static final Map<String,String> SOURCES = new HashMap<>();
    private static final Map<String,String> SCOPE = new HashMap<>();
    private static final Map<String,String> PLAIN = new HashMap<>();

    private static void aliases(String canonical, String... variants) {
        for (String word : variants) ALIASES.put(word, canonical);
    }
    static {
        aliases("pbr", "tekstur", "tekstura", "teksture", "tekstury", "teksturach", "teksturom",
                "material", "materialu", "materialy", "materialow", "materialach");
        aliases("brick", "cegla", "cegle", "cegly", "ceglana", "ceglanej", "ceglane");
        aliases("wood", "drewno", "drewna", "drewnie", "drewniane", "drewnianej");
        aliases("concrete", "beton", "betonu", "betonowa", "betonowej");
        aliases("asphalt", "asfalt", "asfaltu", "asfaltowa", "asfaltowej");
        aliases("obraz", "obrazu", "obrazy", "obrazow", "zdjecie", "zdjecia", "zdjec");
        aliases("generowanie", "generowaniu", "generowania", "generowac", "generator");
        aliases("test", "testy", "testow", "testach", "testowanie", "testowaniu", "testowac");
        aliases("plik", "pliku", "pliki", "plikow", "plikach");
        aliases("blad", "bledu", "bledy", "bledow", "bledzie");
        SOURCES.put("Verified Godot resource edit","potwierdzone bajty i odwołanie zasobu Godot");
        SCOPE.put("potwierdzone bajty i odwołanie zasobu Godot","Porównano aktualne bajty z poprawką jednej jawnej ścieżki zasobu. Nie uruchomiono Godot.");
        PLAIN.put("potwierdzone bajty i odwołanie zasobu Godot","Sprawdziłem zapis i odwołanie w pliku, ale nie działanie gry.");
        SOURCES.put("Local material generator", "lokalny generator materiałów");
        SOURCES.put("GitHub Actions", "zakończony test GitHub Actions");
        SOURCES.put("GitHub Actions image report", "raport obrazu z GitHub Actions");
        SOURCES.put("Windows Sandbox guest report (user confirmed)", "potwierdzony raport Windows Sandbox");
        SCOPE.put("lokalny generator materiałów", "Lokalny generator ukończył tworzenie materiału. Ocena wyglądu wymaga obejrzenia wyniku.");
        SCOPE.put("zakończony test GitHub Actions", "Przebieg GitHub Actions zakończył się sukcesem. Zakres potwierdzenia zależy od wykonanych testów.");
        SCOPE.put("raport obrazu z GitHub Actions", "Raport potwierdza odbiór obrazu i kontrolę sumy pliku. Nie ocenia zgodności obrazu z opisem.");
        SCOPE.put("potwierdzony raport Windows Sandbox", "Użytkownik potwierdził raport z Windows Sandbox. Wniosek dotyczy tej próby.");
        PLAIN.put("lokalny generator materiałów", "Generator utworzył materiał. To nie mówi, czy podoba Ci się efekt.");
        PLAIN.put("zakończony test GitHub Actions", "Przebieg zakończył się powodzeniem. Potwierdzenie dotyczy tylko wykonanych kroków.");
        PLAIN.put("raport obrazu z GitHub Actions", "Dotarł obraz i zgadzała się suma pliku. Zgodność z opisem trzeba ocenić osobno.");
        PLAIN.put("potwierdzony raport Windows Sandbox", "Mam Twoje potwierdzenie wyniku jednej próby w Windows Sandbox.");
    }
    private static Set<String> terms(String text) {
        Set<String> result = new HashSet<>();
        Matcher m = WORD.matcher(NaturalChat.fold(text));
        while (m.find()) {
            String w = m.group();
            if (!STOP.contains(w) && (w.length() >= 3 || SHORT.contains(w))) result.add(ALIASES.getOrDefault(w, w));
        }
        return result;
    }

    private static boolean sensitive(String text) {
        return "[ukryty wpis]".equals(LearningReport056.safe(text)) || SENSITIVE.matcher(NaturalChat.fold(text)).find();
    }

    private static String canonical(String text) {
        return Normalizer.normalize(text, Normalizer.Form.NFC).replaceAll("[\\s\\p{Z}]+", " ").trim();
    }

    private static String key(String task, String lesson) throws Exception {
        return fingerprint(MessageDigest.getInstance("SHA-256"), canonical(task), canonical(lesson));
    }

    private static String fingerprint(MessageDigest sha, String task, String lesson) {
        byte[] digest = sha.digest((task + "\0" + lesson).getBytes(StandardCharsets.UTF_8));
        StringBuilder out = new StringBuilder(64);
        for (byte b : digest) out.append(Character.forDigit((b & 255) >>> 4, 16)).append(Character.forDigit(b & 15, 16));
        return out.toString();
    }

    private static Set<String> muted(String raw, JSONArray lessons) throws Exception {
        if (raw == null || raw.length() > 4000) throw new IllegalArgumentException("feedback");
        JSONTokener reader = new JSONTokener(raw);
        Object value = reader.nextValue();
        if (!(value instanceof JSONArray) || reader.nextClean() != 0) throw new IllegalArgumentException("feedback");
        JSONArray ids = (JSONArray)value;
        if (ids.length() > MAX_MUTED) throw new IllegalArgumentException("feedback");
        Set<String> result = new HashSet<>();
        for (int i = 0; i < ids.length(); i++) {
            if (!(ids.opt(i) instanceof String) || !KEY.matcher(ids.getString(i)).matches())
                throw new IllegalArgumentException("feedback");
            result.add(ids.getString(i));
        }
        if (result.isEmpty()) return result;
        // Earlier Android builds trimmed before folding nonbreaking spaces.
        // Each field could keep one leading and/or trailing space. Recover
        // these decisions even when only a clean copy of the lesson remains.
        // Reading never rewrites storage. Unknown archived keys stay muted.
        Set<String> unresolved = new HashSet<>(result);
        Map<String,String[]> labels = new LinkedHashMap<>();
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        for (int i = lessons.length()-1; i >= Math.max(0, lessons.length()-MAX_ROWS); --i) {
            JSONObject item = lessons.optJSONObject(i);
            if (!safeRow(item)) continue;
            String task = canonical(item.optString("task")), lesson = canonical(item.optString("lesson"));
            String id = fingerprint(sha, task, lesson);
            unresolved.remove(id);
            if (unresolved.isEmpty()) return result;
            labels.put(id, new String[]{task, lesson});
        }
        for (Map.Entry<String,String[]> entry : labels.entrySet()) {
            String[] pair = entry.getValue();
            for (int mask = 1; mask < 16; ++mask) {
                String task = ((mask & 1) != 0 ? " " : "") + pair[0] + ((mask & 2) != 0 ? " " : "");
                String lesson = ((mask & 4) != 0 ? " " : "") + pair[1] + ((mask & 8) != 0 ? " " : "");
                String legacy = fingerprint(sha, task, lesson);
                if (!unresolved.remove(legacy)) continue;
                result.remove(legacy);
                result.add(entry.getKey());
                if (unresolved.isEmpty()) return result;
            }
        }
        return result;
    }

    private static boolean safeRow(JSONObject row) {
        if (row == null || !(row.opt("task") instanceof String) || !(row.opt("lesson") instanceof String)) return false;
        String t = row.optString("task"), l = row.optString("lesson");
        return t.length() <= 1000 && l.length() <= 3000 && !sensitive(t) && !sensitive(l);
    }

    static JSONArray reportRows(JSONArray lessons, String raw) throws Exception {
        Set<String> excluded = muted(raw, lessons);
        JSONArray result = new JSONArray();
        for (int i = Math.max(0, lessons.length()-MAX_ROWS); i < lessons.length(); i++) {
            JSONObject row = lessons.optJSONObject(i);
            if (safeRow(row) && !excluded.contains(key(row.optString("task"), row.optString("lesson")))) result.put(row);
        }
        return result;
    }

    private static final class Entry {
        final String task, lesson, source;
        Entry(String task, String lesson, String source) {
            this.task = LearningReport056.safe(task);
            this.lesson = LearningReport056.safe(lesson);
            this.source = SOURCES.getOrDefault(source, "zapisany wynik lokalny");
        }
    }

    private static Map<String,Entry> verified(JSONArray lessons, Map<String,Set<String>> runs) throws Exception {
        Map<String,Entry> records = new LinkedHashMap<>();
        for (int i = lessons.length()-1; i >= Math.max(0, lessons.length()-MAX_ROWS); i--) {
            JSONObject row = lessons.optJSONObject(i);
            JSONObject e = row == null ? null : row.optJSONObject("evidence");
            if (e == null || !"success".equals(e.opt("result")) || !safeRow(row)) continue;
            String task = row.getString("task"), lesson = row.getString("lesson");
            String id = key(task, lesson);
            String label = e.optString("source", "");
            if (!records.containsKey(id)) records.put(id, new Entry(task, lesson, label));
            if (runs != null && records.get(id).source.equals(SOURCES.get(label))) {
                // Count distinct runs at the most recent source in memory only.
                // Do not write run IDs or repository names into the chat or model.
                boolean github = label.startsWith("GitHub Actions");
                Object token = e.opt(github ? "run_id" : "job_id");
                Object repo = github && e.has("repo") ? e.opt("repo") : "";
                if (token instanceof String && ((String)token).matches("[a-zA-Z0-9_.-]{1,128}")
                        && repo instanceof String && ((String)repo).length() <= 200) {
                    if (!runs.containsKey(id)) runs.put(id, new HashSet<>());
                    runs.get(id).add(repo + "\0" + token);
                }
            }
        }
        return records;
    }

    private static List<String> rank(Map<String,Entry> records, Set<String> muted, String query,
                                     boolean blocked, boolean strict) {
        Set<String> wanted = terms(query);
        List<String> matches = new ArrayList<>();
        if (!query.isEmpty() && wanted.isEmpty()) return matches;
        Map<String,Integer> scores = new HashMap<>();
        for (Map.Entry<String, Entry> item : records.entrySet()) {
            String key = item.getKey();
            if (muted.contains(key) != blocked) continue;
            Entry record = item.getValue();
            Set<String> title = terms(record.task), hits = terms(record.lesson);
            title.retainAll(wanted);
            hits.retainAll(wanted);
            hits.addAll(title);
            if (!wanted.isEmpty() && (hits.isEmpty() || (strict && !hits.equals(wanted)))) continue;
            matches.add(key);
            scores.put(key, hits.size() * (wanted.size()+1) + title.size());
        }
        // Stable sort preserves newest-first order for tied scores.
        Collections.sort(matches, (a, b) -> Integer.compare(scores.get(b), scores.get(a)));
        return matches.subList(0, Math.min(MAX_RESULTS, matches.size()));
    }

    static String recall(String lessons, String raw, String query) {
        if (query == null || query.trim().isEmpty() || query.length() > 8000) return "";
        try {
            JSONArray rows = new JSONArray(lessons);
            Map<String,Entry> records = verified(rows, null);
            List<String> ids = rank(records, muted(raw, rows), query, false, false);
            if (ids.isEmpty()) return "";
            JSONArray result = new JSONArray();
            for (String key : ids) {
                Entry record = records.get(key);
                result.put(new JSONObject().put("task", record.task).put("lesson", record.lesson).put("evidence",
                        new JSONObject().put("source", record.source).put("result", "success")));
            }
            return result.toString();
        } catch (Exception e) {
            // Corrupt feedback must never cause a rejected hint to reappear.
            return "";
        }
    }

    private static final Pattern LOOKUP = Pattern.compile(
        "(?:(?:pokaz|przypomnij|wyswietl) (?:mi )?(?:sprawdzone|potwierdzone) rozwiazania"
        + "|co sie sprawdzilo|co zadzialalo|jakie rozwiazania sie sprawdzily)"
        + "(?: (?:dla|do|przy|w|na temat|dotyczace|o) (.+))?");
    private static final Pattern MUTED_LOOKUP = Pattern.compile(
        "pokaz (?:odrzucone|wylaczone) rozwiazania(?: (?:dla|do|o|dotyczace) (.+))?");
    private static final Pattern ACTION = Pattern.compile("(odrzuc|nie stosuj|przywroc) rozwiazanie (?:nr )?([1-9][0-9]?)");
    private static final Pattern PROOF = Pattern.compile(
        "(?:pokaz (?:mi )?(?:dowod|potwierdzenie) (?:dla )?rozwiazania|"
        + "(?:jak|ile razy) (?:sprawdziles|sprawdzilas|zweryfikowales|zweryfikowalas) rozwiazanie)"
        + " (?:nr )?([1-9][0-9]?)");
    private static final Pattern WHY = Pattern.compile(
        "(?:a )?(?:skad wiesz,? ze (?:to |to rozwiazanie )?dziala|co potwierdza (?:ten )?test|"
        + "(?:jak|ile razy) (?:to )?(?:sprawdziles|sprawdzilas|zweryfikowales|zweryfikowalas)"
        + "(?: to| to rozwiazanie)?|pokaz potwierdzenie)");
    private static final Pattern CHOICE = Pattern.compile(
        "(?:(?:chodzi mi o|mam na mysli) )?(?:(?:nr |numer )?([1-9][0-9]?)|(pierwsze|drugie|trzecie)(?: rozwiazanie)?)");
    private static final List<String> ORDINAL = Arrays.asList("pierwsze", "drugie", "trzecie");
    private static final List<String> UNCLEAR = Arrays.asList("nie rozumiem", "nie rozumiem tego",
        "wyjasnij prosciej", "wyjasnij to prosciej", "wytlumacz prosciej", "co to znaczy", "co to znaczy w praktyce");

    static final class Request {
        final String action, query;
        final int position;
        Request(String action, String query, int position) {
            this.action = action;
            this.query = query;
            this.position = position;
        }
    }

    static Request request(String text) {
        return request(text, null);
    }

    static Request request(String text, JSONObject anchor) {
        String t = Everyday059.phrase(text);
        Matcher m = MUTED_LOOKUP.matcher(t);
        boolean blocked = m.matches();
        if (!blocked) m = LOOKUP.matcher(t);
        if (m.matches()) {
            String query = m.group(1) == null ? "" : m.group(1);
            if (!query.isEmpty() && (query.length() > 80 || sensitive(query) || terms(query).isEmpty()))
                return new Request("invalid", "", 0);
            return new Request(blocked ? "muted" : "list", query, 0);
        }
        if (t.equals("przywroc starsze odrzucone rozwiazania")) return new Request("restore_older", "", 0);
        m = ACTION.matcher(t);
        if (m.matches())
            return new Request("przywroc".equals(m.group(1)) ? "restore" : "reject", "", Integer.parseInt(m.group(2)));
        if (t.equals("to rozwiazanie nie dziala") || t.equals("odrzuc to rozwiazanie") || t.equals("nie stosuj tego rozwiazania"))
            return new Request("reject", "", 0);
        if (anchor != null && "local_chat_history".equals(anchor.opt("kind")) && anchor.has("solutions059")) {
            // A standalone number can only select evidence after an explicit question.
            if (Boolean.TRUE.equals(anchor.opt("proof_choice059"))) {
                m = CHOICE.matcher(t);
                if (m.matches()) {
                    int n = m.group(1) == null ? ORDINAL.indexOf(m.group(2))+1 : Integer.parseInt(m.group(1));
                    return new Request("proof", "", n);
                }
            }
            m = PROOF.matcher(t);
            if (m.matches()) return new Request("proof", "", Integer.parseInt(m.group(1)));
            int previous = anchor.opt("proof_position059") instanceof Integer ? anchor.optInt("proof_position059") : 0;
            if (previous < 1 || previous > MAX_RESULTS) previous = 0;
            if (UNCLEAR.contains(t)) return new Request("plain", "", previous);
            if (WHY.matcher(t).matches()) return new Request("proof", "", previous);
        }
        return null;
    }

    private static String selected(JSONObject anchor, boolean blocked, int position) {
        if (anchor == null || !"local_chat_history".equals(anchor.opt("kind"))
                || !Boolean.valueOf(blocked).equals(anchor.opt("blocked059"))) return null;
        JSONArray ids = anchor.optJSONArray("solutions059");
        if (ids == null || ids.length() < 1 || ids.length() > MAX_RESULTS) return null;
        Set<String> seen = new HashSet<>();
        for (int i = 0; i < ids.length(); i++)
            if (!(ids.opt(i) instanceof String) || !KEY.matcher(ids.optString(i)).matches() || !seen.add(ids.optString(i))) return null;
        if (position == 0 && ids.length() == 1) return ids.optString(0);
        return position >= 1 && position <= ids.length() ? ids.optString(position-1) : null;
    }

    static final class Result {
        final String answer, updated;
        final JSONObject anchor;
        Result(String answer, JSONObject anchor, String updated) {
            this.answer = answer;
            this.anchor = anchor;
            this.updated = updated;
        }
    }

    // Keep an explanation bound to the displayed, sanitized source labels.
    private static String proofSource(JSONArray ids, Map<String,Entry> records) throws Exception {
        List<String> rows = new ArrayList<>();
        for (int i = 0; i < ids.length(); ++i) {
            String id = ids.getString(i);
            rows.add(id + " " + records.get(id).source);
        }
        return key("source059", String.join(" ", rows));
    }

    private static Result proof(JSONObject anchor, int position, Map<String,Entry> records,
                                Set<String> muted, Map<String,Set<String>> runs, boolean plain) throws Exception {
        JSONObject evidence = new JSONObject().put("kind", "local_chat_history");
        boolean blocked = anchor != null && Boolean.TRUE.equals(anchor.opt("blocked059"));
        String old = "Ta lista nie jest już aktualna. Poproś o nią ponownie.";
        if (selected(anchor, blocked, 1) == null) return new Result(old, evidence, null);
        JSONArray ids = anchor.getJSONArray("solutions059");
        for (int i = 0; i < ids.length(); ++i) {
            String id = ids.getString(i);
            if (!records.containsKey(id) || muted.contains(id) != blocked) return new Result(old, evidence, null);
        }
        String scope = proofSource(ids, records);
        if (!scope.equals(anchor.opt("proof_source059"))) return new Result(old, evidence, null);
        evidence.put("solutions059", ids).put("blocked059", blocked).put("proof_source059", scope);
        String id = selected(anchor, blocked, position);
        if (id == null) {
            evidence.put("proof_choice059", true);
            return new Result("Które rozwiązanie mam objaśnić? Podaj numer z tej listy, np. „1”.", evidence, null);
        }
        int n = position == 0 ? 1 : position;
        evidence.put("proof_position059", n);
        Entry entry = records.get(id);
        String status = blocked ? "Ten wniosek jest wyłączony z podpowiedzi. " : "";
        if (plain) {
            String summary = PLAIN.getOrDefault(entry.source, "Zapis mówi o sukcesie. Nie wiem, co dokładnie sprawdzono.");
            return new Result(n + ". " + entry.task + "\n" + summary + "\n" + status
                    + "Nie uruchamiałem teraz testu.", evidence, null);
        }
        String meaning = SCOPE.getOrDefault(entry.source, "Wpis zawiera wynik „sukces”, ale nie podaje rozpoznawanego źródła.");
        int count = runs.containsKey(id) ? runs.get(id).size() : 0;
        String detail = "Nie ustalę liczby odrębnych wykonań.";
        if (count > 0) {
            String noun = count == 1 ? "odrębne wykonanie"
                    : count % 10 >= 2 && count % 10 <= 4 && !(count >= 12 && count <= 14) ? "odrębne wykonania" : "odrębnych wykonań";
            detail = "W ostatnich 50 wpisach znalazłem " + count + " " + noun + " z tego źródła.";
        }
        String answer = n + ". " + entry.task + "\n" + meaning + " " + detail
                + "\n" + status + "Nie uruchamiałem teraz testu.";
        return new Result(answer, evidence, null);
    }

    private static String olderStamp(Set<String> older) throws Exception {
        List<String> sorted = new ArrayList<>(older);
        Collections.sort(sorted);
        return key("older059", String.join(" ", sorted));
    }

    static Result apply(Request request, JSONObject anchor, JSONArray lessons, String raw) throws Exception {
        String action = request.action;
        JSONObject evidence = new JSONObject().put("kind", "local_chat_history");
        if (action.equals("invalid"))
            return new Result("Podaj krótki temat bez danych osobistych ani dostępowych, np. „Pokaż sprawdzone rozwiązania dla PBR”.", evidence, null);
        Map<String,Set<String>> runs = action.equals("proof") ? new HashMap<>() : null;
        Map<String,Entry> records = verified(lessons, runs);
        Set<String> muted = muted(raw, lessons);
        if (action.equals("proof") || action.equals("plain"))
            return proof(anchor, request.position, records, muted, runs, action.equals("plain"));
        // Never silently evict feedback to make space. The user must have seen
        // the same set of unavailable entries immediately before restoring it.
        Set<String> older = new HashSet<>();
        if ((action.equals("muted") || action.equals("restore_older")) && request.query.isEmpty()) {
            older.addAll(muted);
            older.removeAll(records.keySet());
        }
        if (action.equals("restore_older")) {
            if (older.isEmpty() || anchor == null || !"local_chat_history".equals(anchor.opt("kind"))
                    || !Boolean.TRUE.equals(anchor.opt("blocked059")) || !olderStamp(older).equals(anchor.opt("older059")))
                return new Result("Najpierw napisz „Pokaż odrzucone rozwiązania”. Niczego nie zmieniłem.", evidence, null);
            muted.removeAll(older);
            return new Result("Usunąłem starsze blokady (" + older.size() + "). Wnioski będą dostępne po ponownym potwierdzeniu. "
                    + "Pozostałe blokady zachowałem.", evidence, new JSONArray(muted).toString());
        }
        boolean blocked = action.equals("muted") || action.equals("restore");
        if (action.equals("list") || action.equals("muted")) {
            List<String> ids = rank(records, muted, request.query, blocked, true);
            if (ids.isEmpty() && older.isEmpty()) {
                if (blocked) return new Result(request.query.isEmpty() ? "Na liście nie ma odrzuconych rozwiązań."
                        : "Nie znalazłem pasujących odrzuconych rozwiązań.", evidence, null);
                return new Result("Nie mam pasujących, potwierdzonych rozwiązań w ostatnich 50 wpisach.", evidence, null);
            }
            StringBuilder lines = new StringBuilder(blocked ? "Odrzucone rozwiązania" : "Rozwiązania z potwierdzonym wynikiem");
            int number = 0;
            for (String key : ids) {
                Entry row = records.get(key);
                lines.append("\n").append(++number).append(". ").append(row.task).append(" — ").append(row.lesson)
                     .append("\nŹródło wyniku — ").append(row.source).append(".");
            }
            if (!ids.isEmpty()) {
                lines.append(blocked ? "\nAby ponownie korzystać z wniosku, napisz „Przywróć rozwiązanie 1”."
                        : "\nJeśli wniosek jest błędny, napisz „Odrzuć rozwiązanie 1” z właściwym numerem.");
                JSONArray selected = new JSONArray(ids);
                evidence.put("solutions059", selected).put("blocked059", blocked)
                        .put("proof_source059", proofSource(selected, records));
            }
            if (!older.isEmpty()) {
                lines.append("\nStarsze blokady bez dostępnego opisu w 50 ostatnich wpisach (").append(older.size())
                    .append(") nadal obowiązują. Polecenie „Przywróć starsze odrzucone rozwiązania” usuwa wszystkie te starsze blokady.");
                evidence.put("older059", olderStamp(older)).put("blocked059", true);
            }
            return new Result(lines.toString(), evidence, null);
        }
        String id = selected(anchor, blocked, request.position);
        if (id == null || !records.containsKey(id) || muted.contains(id) != blocked) {
            String next = blocked ? "Pokaż odrzucone rozwiązania" : "Pokaż sprawdzone rozwiązania";
            return new Result("Najpierw napisz „" + next + "”, a potem podaj właściwy numer. Niczego nie zmieniłem.", evidence, null);
        }
        String answer;
        if (blocked) {
            muted.remove(id);
            answer = "Przywróciłem to rozwiązanie do lokalnych podpowiedzi.";
        } else {
            if (muted.size() >= MAX_MUTED)
                return new Result("Lista odrzuceń jest pełna. Niczego nie zmieniłem. "
                        + "Napisz „Pokaż odrzucone rozwiązania”, aby zwolnić miejsce.", evidence, null);
            muted.add(id);
            answer = "Wyłączyłem to rozwiązanie z lokalnych podpowiedzi. Zachowałem wynik testu. "
                    + "Aby cofnąć decyzję, napisz „Pokaż odrzucone rozwiązania”.";
        }
        return new Result(answer, evidence, new JSONArray(muted).toString());
    }
}
