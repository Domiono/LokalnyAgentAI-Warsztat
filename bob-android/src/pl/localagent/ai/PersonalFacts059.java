package pl.localagent.ai;

import java.text.Normalizer;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONArray;
import org.json.JSONObject;

/** Tightly scoped answers and user-initiated corrections of saved statements. */
final class PersonalFacts059 {
    static final class Question {
        final String kind, subject, verb;
        Question(String kind, String subject, String verb) {
            this.kind = kind;
            this.subject = subject;
            this.verb = verb;
        }
    }

    private static final Pattern PREFIX = Pattern.compile(
        "^(?:(?:hej|czesc|witaj|bob|bobie|prosze|a|wiec)[, ]+){0,5}"
        + "(?:(?:(?:czy )?(?:pamietasz|wiesz)|powiedz mi|przypomnij mi|przypomnisz mi)[, ]+)?");
    private static final String WORD = "[a-z]{2,30}(?:-[a-z]{2,30})?";
    private static final Pattern TOKEN = Pattern.compile(WORD + "|[wz]");
    private static final Pattern RELATED = Pattern.compile("[a-z]+(?:-[a-z]+)?");
    private static final String OWN = "(?:moj|moja|moje|moi) ";
    private static final Pattern NAME = Pattern.compile(
        "(?:jak (?:sie nazywa|nazywa sie|ma na imie)|jakie imie ma) (" + OWN + WORD + ")");
    private static final Pattern COLOR = Pattern.compile(
        "(?:jakiego koloru (?:jest|sa)|jaki kolor (?:ma|maja)|jaki (?:ma|maja) kolor) (" + OWN + WORD + ")");
    private static final Pattern FAVORITE = Pattern.compile(
        "(?:jaki|jaka|jakie|kto|co) (?:jest|to) (" + OWN + "ulubion[yae] " + WORD + ")");
    private static final Pattern HABIT = Pattern.compile("(?:jaki|jaka|jakie) (" + WORD + ") (" + WORD + ")");
    private static final Pattern COLOR_WORD = Pattern.compile(
        "(?:(?:jasno|ciemno)?(?:bial|czarn|szar|zielon|niebieski?|czerwon|zolt|pomaranczow|"
        + "fioletow|rozow|turkusow|granatow|brazow|bezow|srebrn|zlot|bordow|kremow)[yaei])");
    private static final Map<String,String> PERSON = new HashMap<>();
    private static final Map<String,String> VERBS = new HashMap<>();
    static {
        PERSON.put("moj", "Twój");
        PERSON.put("moja", "Twoja");
        PERSON.put("moje", "Twoje");
        PERSON.put("moi", "Twoi");
        VERBS.put("pije", "Pijesz");
        VERBS.put("jem", "Jesz");
        VERBS.put("lubie", "Lubisz");
        VERBS.put("wole", "Wolisz");
        VERBS.put("wybieram", "Wybierasz");
    }
    private static final Set<String> UNCERTAIN = new HashSet<>(Arrays.asList((
        "nie ani i oraz albo lub ale zamiast chyba moze czasem czasami gdyby gdy jesli dawniej kiedys "
        + "poprzednio juz raczej poprzedni byly moj moja moje mnie sobie mojego mojej "
        + "twoj twoja twoje uzyj uruchom wykonaj wyslij zapisz zapomnij zapamietaj usun").split(" ")));
    private static final String CONFLICT = "Mam różne zapisy pasujące do pytania. Napisz „Co pamiętasz?”, żeby je sprawdzić. "
        + "Nie zmieniłem żadnego wpisu.";
    private static final String MISSING = "Nie widzę jednoznacznej odpowiedzi w zapisanych informacjach. "
        + "Napisz „Co pamiętasz?”, żeby je sprawdzić.";
    private static final Pattern SOURCE = Pattern.compile(
        "(?:skad (?:to |o tym )?wiesz|skad (?:to )?pamietasz|pokaz (?:mi )?(?:te notatke|ten wpis|wpis z pamieci)|"
        + "na jakiej notatce sie oparles|ktora notatke wykorzystales)");
    private static final String NO_SOURCE =
        "Nie mogę wskazać jednej aktualnej notatki. Napisz „Co pamiętasz?”, żeby sprawdzić wpisy.";
    private static final String NO_EDIT = "Nie wiem, który wpis poprawić. Niczego nie zmieniłem. "
        + "Podaj obie informacje w formie „Zamiast …, zapamiętaj, że …”.";
    private static final Set<String> REFERENCES = new HashSet<>(Arrays.asList("tego", "tej informacji", "tej notatki"));

    static Question question(String text) {
        if (text == null || text.isEmpty() || text.length() > 160) return null;
        String t = NaturalChat.fold(text).replaceAll("[\\s\\p{Z}]+", " ").replaceFirst("(?<![ .!?])[ .!?]+$", "");
        t = PREFIX.matcher(t).replaceFirst("");
        if (PersonalMemory.sensitive(t)) return null;
        Matcher m = NAME.matcher(t);
        if (m.matches()) return new Question("name", m.group(1), "");
        m = COLOR.matcher(t);
        if (m.matches()) return new Question("color", m.group(1), "");
        m = FAVORITE.matcher(t);
        if (m.matches()) return new Question("favorite", m.group(1), "");
        m = HABIT.matcher(t);
        if (!m.matches()) return null;
        String a = m.group(1), b = m.group(2);
        if (VERBS.containsKey(a) == VERBS.containsKey(b)) return null;
        return VERBS.containsKey(a) ? new Question("habit", b, a) : new Question("habit", a, b);
    }

    private static Question sourceQuestion(String text) {
        Question q = question(text);
        if (q != null) return q;
        PersonalMemory.Command own = PersonalMemory.command(text);
        return own != null && "user_name".equals(own.action) ? new Question("self_name", "", "") : null;
    }

    private static String match(Question q, String raw) {
        if ("self_name".equals(q.kind)) {
            String name = PersonalMemory.nameNote(raw);
            return name == null ? null : "Masz na imię " + name + ".";
        }
        // Keep the original spelling, including accents. Never take character
        // offsets from folded text because a ligature may have expanded.
        String clean = Normalizer.normalize(raw, Normalizer.Form.NFC)
                .replaceAll("[\\s\\p{Z}]+", " ").trim().replaceFirst("[.]$", "");
        String[] words = clean.split(" ");
        if (words.length < 3 || words.length > 8) return null;
        String[] tokens = new String[words.length];
        for (int i = 0; i < words.length; i++) {
            tokens[i] = NaturalChat.fold(words[i]);
            if (!TOKEN.matcher(tokens[i]).matches()) return null;
        }
        int last = words.length - 1;
        if ("habit".equals(q.kind)) {
            if (!tokens[0].equals(q.verb) || (!tokens[1].equals(q.subject) && !tokens[last].equals(q.subject))) return null;
            int count = 0;
            for (int i = 1; i < tokens.length; ++i) {
                if (UNCERTAIN.contains(tokens[i])) return null;
                if (tokens[i].equals(q.subject)) ++count;
            }
            if (count != 1 || Arrays.asList("bez", "z", "w", "ze", "na", "do").contains(tokens[last])) return null;
            words[0] = VERBS.get(q.verb);
        } else {
            String[] subject = q.subject.split(" ");
            int n = subject.length;
            if (n >= words.length) return null;
            for (int i = 0; i < n; ++i) if (!subject[i].equals(tokens[i])) return null;
            for (int i = n; i <= last; ++i) if (UNCERTAIN.contains(tokens[i])) return null;
            String connector = String.join(" ", Arrays.copyOfRange(tokens, n, last));
            if ("name".equals(q.kind)) {
                if (tokens[last].length() < 2) return null;
                if (connector.equals("ma na imie")) {
                    words[n] = "ma";
                    words[n+1] = "na";
                    words[n+2] = "imię";
                } else if (connector.equals("nazywa sie")) {
                    words[n] = "nazywa";
                    words[n+1] = "się";
                } else return null;
            } else if ("color".equals(q.kind)) {
                if (!Arrays.asList("ma kolor", "jest koloru", "jest", "sa").contains(connector)
                        || !COLOR_WORD.matcher(tokens[last]).matches()) return null;
            } else if ("favorite".equals(q.kind)) {
                if (words.length-n < 2 || words.length-n > 5 || !tokens[n].equals("to")
                        || tokens[last].length() < 2) return null;
            } else return null;
            words[0] = PERSON.get(subject[0]);
        }
        return String.join(" ", words) + ".";
    }

    private static boolean related(Question q, String note) {
        // A partial match is a veto only. It never supplies the answer.
        Matcher words = RELATED.matcher(NaturalChat.fold(note));
        if ("habit".equals(q.kind)) {
            boolean verb = false, subject = false;
            int n = q.subject.length() - 1;
            while (words.find()) {
                String w = words.group();
                verb |= w.equals(q.verb);
                // Polish negation can change the case, e.g. kawę -> kawy.
                subject |= w.equals(q.subject) || (n >= 3 && w.length() == n+1
                        && "aeioy".indexOf(q.subject.charAt(n)) >= 0
                        && "aeiouy".indexOf(w.charAt(n)) >= 0 && w.regionMatches(0, q.subject, 0, n));
            }
            return verb && subject;
        }
        StringBuilder text = new StringBuilder(" ");
        boolean signal = "favorite".equals(q.kind);
        while (words.find()) {
            String w = words.group();
            text.append(w).append(' ');
            if ("name".equals(q.kind)) signal |= w.startsWith("imie") || w.startsWith("imion") || w.startsWith("nazyw");
            if ("color".equals(q.kind)) signal |= w.startsWith("kolor") || COLOR_WORD.matcher(w).matches();
        }
        return signal && text.indexOf(" " + q.subject + " ") >= 0;
    }

    static String answer(JSONArray notes, Question q) {
        if (q == null) return null;
        if (notes == null || notes.length() > PersonalMemory.MAX_NOTES) return PersonalMemory.STORAGE_ERROR;
        if ("self_name".equals(q.kind)) {
            for (int i = 0; i < notes.length(); ++i) {
                if (!(notes.opt(i) instanceof String)) return PersonalMemory.STORAGE_ERROR;
                String note = notes.optString(i);
                if (note.isEmpty() || note.codePointCount(0, note.length()) > PersonalMemory.MAX_NOTE) return PersonalMemory.STORAGE_ERROR;
            }
            return PersonalMemory.apply(notes, new PersonalMemory.Command("user_name", "")).answer;
        }
        Map<String,String> candidates = new LinkedHashMap<>();
        boolean ambiguous = false;
        for (int i = 0; i < notes.length(); ++i) {
            if (!(notes.opt(i) instanceof String)) return PersonalMemory.STORAGE_ERROR;
            String note = notes.optString(i);
            if (note.isEmpty() || note.codePointCount(0, note.length()) > PersonalMemory.MAX_NOTE) {
                return PersonalMemory.STORAGE_ERROR;
            }
            if (PersonalMemory.sensitive(note)) continue;
            String result = match(q, note);
            if (result == null) {
                if (related(q, note)) ambiguous = true;
                continue;
            }
            String key = NaturalChat.fold(q.kind.equals("name") || q.kind.equals("color")
                    ? result.substring(result.lastIndexOf(' ') + 1) : result);
            if (!candidates.containsKey(key)) candidates.put(key, result);
        }
        if (candidates.size() > 1 || (!candidates.isEmpty() && ambiguous)) return CONFLICT;
        return candidates.isEmpty() ? MISSING : candidates.values().iterator().next();
    }

    static boolean sourceRequest(String text) {
        if (text == null || text.isEmpty() || text.length() > 160) return false;
        String clean = NaturalChat.fold(text).replaceAll("[\\s\\p{Z}]+", " ").replaceFirst("(?<![ .!?])[ .!?]+$", "");
        return SOURCE.matcher(PREFIX.matcher(clean).replaceFirst("")).matches();
    }

    static boolean reference(PersonalMemory.Command cmd) {
        return cmd != null && "correct".equals(cmd.action) && cmd.note != null
                && REFERENCES.contains(PersonalMemory.normalize(cmd.note));
    }

    static boolean marked(JSONObject anchor) {
        return anchor != null && "local_chat_history".equals(anchor.opt("kind"))
                && Boolean.TRUE.equals(anchor.opt("personal_fact"));
    }

    private static String citation(String note) {
        String clean = Normalizer.normalize(note, Normalizer.Form.NFC)
                .replaceAll("[\\s\\p{Z}]+", " ").trim().replaceFirst("[.]$", "");
        return "Skorzystałem z Twojej notatki „" + clean + "”. Nie sprawdzałem tej informacji w internecie.";
    }

    private static final class Matched {
        final Question question;
        final String note;
        Matched(Question question, String note) { this.question = question; this.note = note; }
    }

    // At most the fact request and two direct references to its source.
    // Revalidate the answer and every citation against one current note.
    private static Matched uniqueSource(JSONArray notes, JSONArray history) {
        if (notes == null || notes.length() == 0 || history == null) return null;
        String cited = null;
        for (int stop = history.length(); stop >= 2 && stop > history.length()-6; stop -= 2) {
            JSONObject user = history.optJSONObject(stop-2), reply = history.optJSONObject(stop-1);
            if (user == null || reply == null || !"user".equals(user.opt("role"))
                    || !"assistant".equals(reply.opt("role")) || !marked(reply.optJSONObject("anchor"))
                    || user.optBoolean("context_reset") || reply.optBoolean("context_reset")
                    || !(user.opt("content") instanceof String) || !(reply.opt("content") instanceof String)) return null;
            String text = user.optString("content"), displayed = reply.optString("content");
            if (sourceRequest(text)) {
                if (cited != null && !cited.equals(displayed)) return null;
                cited = displayed;
                continue;
            }
            Question q = sourceQuestion(text);
            if (q == null || !displayed.equals(answer(notes, q))) return null;
            String found = null;
            for (int i = 0; i < notes.length(); i++) {
                String note = notes.optString(i);
                if (PersonalMemory.sensitive(note)) continue;
                String result = match(q, note);
                if (result == null) continue;
                if (found != null || !result.equals(displayed)) return null;
                found = note;
            }
            if (found == null || (cited != null && !cited.equals(citation(found)))) return null;
            return new Matched(q, found);
        }
        return null;
    }

    static String source(String raw, JSONArray history) {
        JSONArray notes = PersonalMemory.stored(raw);
        if (notes == null) return PersonalMemory.STORAGE_ERROR;
        Matched match = uniqueSource(notes, history);
        return match == null ? NO_SOURCE : citation(match.note);
    }

    static PersonalMemory.Result correctStored(String raw, JSONArray history, String replacement) {
        JSONArray notes = PersonalMemory.stored(raw);
        if (notes == null) return new PersonalMemory.Result(null, PersonalMemory.STORAGE_ERROR);
        Matched found = uniqueSource(notes, history);
        if (found == null || replacement == null || replacement.isEmpty()
                || replacement.codePointCount(0, replacement.length()) > PersonalMemory.MAX_NOTE
                || PersonalMemory.sensitive(replacement) || match(found.question, replacement) == null)
            return new PersonalMemory.Result(null, NO_EDIT);
        for (int i = 0; i < notes.length(); ++i) {
            if (REFERENCES.contains(PersonalMemory.normalize(notes.optString(i))))
                return new PersonalMemory.Result(null, NO_EDIT);
        }
        return PersonalMemory.applyStored(raw, new PersonalMemory.Command("correct", found.note, replacement));
    }
}
