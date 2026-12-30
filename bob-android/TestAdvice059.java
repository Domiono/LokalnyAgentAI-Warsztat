package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;

public final class TestAdvice059 {
    private static String raw = "[]";
    private static JSONObject anchor;
    private static final JSONArray lessons = new JSONArray();
    private static int checked;
    private static void check(boolean ok) {
        if (!ok) throw new AssertionError("case " + (checked+1));
        checked++;
    }
    private static void add(String task, String lesson) throws Exception {
        lessons.put(new JSONObject().put("task", task).put("lesson", lesson)
            .put("evidence", new JSONObject().put("result","success").put("source","Local material generator")
            .put("job_id", "opaque-private-id")));
    }
    private static String send(String text, String expected) throws Exception {
        Advice059.Request request = Advice059.request(text, anchor);
        check(request != null);
        Advice059.Result result = Advice059.apply(request, anchor, lessons, raw);
        if (!result.answer.contains(expected)) throw new AssertionError(text + " -> " + result.answer);
        if (result.updated != null) raw = result.updated;
        anchor = new JSONObject(result.anchor.toString());
        check(!result.answer.contains("opaque-private-id"));
        check(!anchor.toString().contains("opaque-private-id"));
        return result.answer;
    }
    private static String recall(String query) {
        return Advice059.recall(lessons.toString(), raw, query);
    }

    private static void evidence(String source, Object job) throws Exception {
        lessons.put(new JSONObject().put("task", "Regresja projektu").put("lesson", "Zachowaj prawidłowy wynik.")
            .put("evidence", new JSONObject().put("result","success").put("source", source)
                    .put("job_id", job).put("run_id", job).put("repo", "opaque-private-id/repo")));
    }

    private static void verifyEvidence() throws Exception {
        check(Advice059.request("Skąd wiesz, że to działa?") == null);
        check(Advice059.request("Skąd wiesz, że to działa?", new JSONObject().put("kind", "web")) == null);
        check(Advice059.request("Skąd wiesz, że to działa?", new JSONObject().put("kind", "local_chat_history")) == null);
        evidence("Local material generator", "opaque-private-id");
        send("Pokaż sprawdzone rozwiązania dla regresja", "lokalny generator materiałów");
        evidence("GitHub Actions", "opaque-private-id");
        send("Skąd wiesz, że to działa?", "nie jest już aktualna");
        evidence("GitHub Actions", "opaque-private-id");
        evidence("GitHub Actions", "opaque-private-id-2");
        evidence("GitHub Actions", new JSONArray());
        send("Pokaż sprawdzone rozwiązania dla regresja", "Regresja projektu");
        String result = send("Ile razy sprawdziłeś rozwiązanie 1?", "2 odrębne wykonania");
        check(result.contains("Przebieg GitHub Actions"));
        send("Wyjaśnij prościej", "Potwierdzenie dotyczy tylko wykonanych kroków.");
        check(!recall("regresja").contains("opaque-private-id"));
        String[] source = {"Windows Sandbox guest report (user confirmed)", "GitHub Actions image report",
                "nieznane opaque-private-id"};
        String[] expected = {"potwierdził raport z Windows Sandbox", "odbiór obrazu i kontrolę sumy pliku",
                "Nie ustalę liczby odrębnych wykonań"};
        for (int i = 0; i < source.length; i++) {
            evidence(source[i], "opaque-private-id");
            send("Pokaż sprawdzone rozwiązania dla regresja", "Regresja projektu");
            send("Pokaż potwierdzenie rozwiązania nr 1", expected[i]);
        }
        for (int i = 0; i < 50; i++) add("Test " + i, "Wynik testu");
        send("Pokaż potwierdzenie rozwiązania 1", "nie jest już aktualna");
        send("Odrzuć rozwiązanie 1", "Niczego nie zmieniłem");
    }

    private static void nonbreakingSpaces() throws Exception {
        JSONArray original = new JSONArray();
        JSONObject evidence = new JSONObject().put("result","success").put("source","Local material generator");
        original.put(new JSONObject().put("task", "Zadanie PBR").put("lesson", "Poprawna próba.").put("evidence", evidence));
        String listing = "Pokaż sprawdzone rozwiązania";
        String canonical = null;
        for (int mask = 0; mask < 16; ++mask) {
            String task = ((mask & 1) != 0 ? "\u00a0" : "") + "Zadanie PBR" + ((mask & 2) != 0 ? "\u202f" : "");
            String lesson = ((mask & 4) != 0 ? "\u202f" : "") + "Poprawna próba." + ((mask & 8) != 0 ? "\u00a0" : "");
            JSONArray copy = new JSONArray().put(new JSONObject().put("task", task).put("lesson", lesson).put("evidence", evidence));
            Advice059.Result view = Advice059.apply(Advice059.request(listing), null, copy, "[]");
            String disabled = Advice059.apply(Advice059.request("Odrzuć rozwiązanie 1"), view.anchor, copy, "[]").updated;
            if (mask == 0) canonical = disabled;
            check(disabled != null && disabled.equals(canonical));
            check(Advice059.recall(original.toString(), disabled, "PBR").isEmpty());
            check(Advice059.recall(copy.toString(), canonical, "PBR").isEmpty());
        }
        // Existing Android decisions with a leading task space, both fields
        // padded, or only a trailing lesson space. Only the clean copy remains.
        for (String id : new String[]{"8562217cbd36b873c75c25a48dc644b306586eb78ed2f63efcb828133a96173a",
                "07e2bf49b7459dd8ef475f6ae3876ccd44e3051b99fa59642452a190915d0ad5",
                "e38c6f2ce65333193954111eda439572a370ae5eac99dcddef30575db1c9a65e"}) {
            String old = new JSONArray().put(id).toString();
            check(Advice059.recall(original.toString(), old, "PBR").isEmpty());
            check(Advice059.reportRows(original, old).length() == 0);
            Advice059.Result blocked = Advice059.apply(Advice059.request("Pokaż odrzucone rozwiązania"), null, original, old);
            check(blocked.updated == null && blocked.answer.contains("Zadanie PBR"));
            Advice059.Result restore = Advice059.apply(Advice059.request("Przywróć rozwiązanie 1"), blocked.anchor, original, old);
            check("[]".equals(restore.updated));
        }
    }

    private static void invisibleMarks() throws Exception {
        JSONArray rows = new JSONArray();
        for (String marker : new String[]{"sekret", "klucz-api", "klucz_api", "ha\u200bsło", "to\u200cken",
                "QA@exam\u200bple.invalid", "QA@exam\nple.invalid", "klucz\u202fAPI", "numer\u00a0karty"}) {
            String value = marker + " QA_MARKER";
            check(LearningReport056.safe(value).equals("[ukryty wpis]"));
            check(LearningReport056.safe(new String(new char[250]).replace((char)0,'x') + " " + value)
                    .equals("[ukryty wpis]"));
            for (String field : new String[]{"task", "lesson"}) {
                rows.put(new JSONObject().put("task", "Wynik testu").put("lesson", "Wynik testu").put(field, value)
                        .put("evidence", new JSONObject().put("result","success").put("source","Local material generator")));
            }
        }
        check(Advice059.recall(rows.toString(), "[]", "testu").isEmpty());
        check(Advice059.reportRows(rows, "[]").length() == 0);
        check(!LearningReport056.report(rows, "").contains("QA_MARKER"));
        check(LearningReport056.safe("\u202f").equals("[ukryty wpis]"));
        check(LearningReport056.safe("\u00a0Zażółć  gęślą").equals("Zażółć gęślą"));
        String prefix = new String(new char[178]).replace((char)0,'x');
        check(LearningReport056.safe(prefix + "x🏁").equals(prefix + "x"));
        check(LearningReport056.safe(prefix + "🏁").equals(prefix + "🏁"));
    }

    private static void capacity() throws Exception {
        raw = "[]";
        String restore = "Przywróć starsze odrzucone rozwiązania";
        String listing = "Pokaż odrzucone rozwiązania";
        // Fill the preference through real decisions. Pass one synthetic row
        // at a time to keep this test lightweight on the emulator.
        for (int i = 0; i < 50; i++) {
            add("Podpowiedź numer" + i, "Wynik testu");
            JSONArray one = new JSONArray().put(lessons.get(lessons.length() - 1));
            Advice059.Result view = Advice059.apply(Advice059.request("Pokaż sprawdzone rozwiązania"), null, one, raw);
            raw = Advice059.apply(Advice059.request("Odrzuć rozwiązanie 1"), view.anchor, one, raw).updated;
        }
        String initial = raw;
        check(new JSONArray(initial).length() == 50);
        add("Nowe zadanie", "Wynik testu");
        send("Pokaż sprawdzone rozwiązania", "Nowe zadanie");
        send("Odrzuć rozwiązanie 1", "Lista odrzuceń jest pełna.");
        check(raw.equals(initial));
        send(restore, "Niczego nie zmieniłem");
        send(listing, "(1) nadal obowiązują");
        add("Podpowiedź numer0", "Wynik testu");
        send(restore, "Niczego nie zmieniłem");
        check(recall("numer0").isEmpty());
        send(listing + " dla numer0", "numer0");
        send(restore, "Niczego nie zmieniłem");
        check(raw.equals(initial));
        send(listing, "Starsze blokady");
        send(restore, "Usunąłem starsze blokady (1).");
        send(restore, "Niczego nie zmieniłem");
        check(new JSONArray(raw).length() == 49);
        add("Podpowiedź numer1", "Wynik testu");
        check(recall("numer1").contains("Podpowiedź numer1"));
        check(recall("numer0").isEmpty());
        send(listing + " dla numer0", "numer0");
        send("Przywróć rozwiązanie 1", "Przywróciłem");
        check(recall("numer0").contains("Podpowiedź numer0"));
    }

    public static void main(String[] args) throws Exception {
        invisibleMarks();
        nonbreakingSpaces();
        String good = "Sprawdzony lokalny generator: cztery mapy, rozdzielczość 256.";
        add("Materiał PBR brick", good);
        add("Materiał PBR brick", good);
        check(new JSONArray(recall("Jak zrobić teksturę cegły?")).length() == 1);
        send("Odrzuć rozwiązanie 1", "Niczego nie zmieniłem");
        String report = send("Co się sprawdziło przy generowaniu tekstur?", "1. Materiał PBR brick");
        check(!report.contains("2. Materiał"));
        check(report.contains("lokalny generator materiałów"));
        check(send("Skąd wiesz, że to działa?", "1 odrębne wykonanie").contains("Nie uruchamiałem teraz testu."));
        send("To rozwiązanie nie działa.", "Wyłączyłem");
        check(!raw.contains("PBR") && !raw.contains("generator"));
        add("Materiał PBR brick", good);
        check(recall("tekstury").isEmpty());
        send("Pokaż sprawdzone rozwiązania dla PBR", "Nie mam pasujących");
        check(Advice059.reportRows(lessons, raw).length() == 0);
        send("Pokaż odrzucone rozwiązania", "Odrzucone rozwiązania");
        send("Jak to sprawdziłeś?", "wyłączony z podpowiedzi");
        send("Nie rozumiem", "wyłączony z podpowiedzi");
        check(recall("PBR").isEmpty());
        send("Przywróć rozwiązanie 1", "Przywróciłem");
        check(new JSONArray(recall("PBR")).length() == 1);
        check(lessons.length() == 3);
        add("Materiał PBR wood", good);
        send("Pokaż sprawdzone rozwiązania", "PBR wood");
        send("To rozwiązanie nie działa", "Niczego nie zmieniłem");
        send("Pokaż sprawdzone rozwiązania", "PBR wood");
        send("Przywróć rozwiązanie 1", "Niczego nie zmieniłem");
        send("Pokaż sprawdzone rozwiązania", "PBR wood");
        send("Odrzuć rozwiązanie 3", "Niczego nie zmieniłem");
        send("Pokaż sprawdzone rozwiązania", "PBR wood");
        check(Advice059.request("2", anchor) == null && Advice059.request("Drugie", anchor) == null);
        send("Nie rozumiem.", "Podaj numer");
        check(Boolean.TRUE.equals(anchor.opt("proof_choice059")));
        for (String invalid : new String[]{"2 i 3", "2, przywróć", "Drugie i odrzuć je", "2.5", "2 kg", "1 + 1", "Pierwsze dwa"})
            check(Advice059.request(invalid, anchor) == null);
        check(Advice059.request("2", new JSONObject(anchor.toString()).put("proof_choice059", "true")) == null);
        check(Advice059.request("2", new JSONObject(anchor.toString()).put("kind", "web")) == null);
        for (String question : new String[]{"2", "Numer 2", "Drugie", "Drugie rozwiązanie", "Mam na myśli drugie.", "Chodzi mi o nr 2."}) {
            Advice059.Request choice = Advice059.request(question, anchor);
            check(choice != null && choice.action.equals("proof") && choice.position == 2);
        }
        send("Trzecie", "Które rozwiązanie");
        send("Co potwierdza test?", "Które rozwiązanie");
        send("Pokaż dowód dla rozwiązania nr 3", "Które rozwiązanie");
        String oldMuted = raw;
        add("Materiał PBR asphalt", good);
        send("Chodzi mi o drugie.", "2. Materiał PBR brick");
        check(anchor.optInt("proof_position059") == 2 && !anchor.has("proof_choice059"));
        check(Advice059.request("1", anchor) == null);
        String plain = send("Co to znaczy w praktyce?", "2. Materiał PBR brick");
        check(plain.contains("Generator utworzył materiał.") && !plain.contains("PBR wood"));
        send("Ile razy to sprawdziłeś?", "2. Materiał PBR brick");
        check(raw.equals(oldMuted));
        send("Jak sprawdziłeś rozwiązanie 2?", "2. Materiał PBR brick");
        send("Odrzuć rozwiązanie 2", "Wyłączyłem");
        check(!recall("PBR").contains("brick"));
        send("Pokaż odrzucone rozwiązania", "brick");
        send("Przywróć rozwiązanie nr 1", "Przywróciłem");
        add("Materiał PBR concrete", good);
        add("Materiał PBR wood", "dane contact@example.invalid");
        add("Materiał PBR wood", "opis pod koniec Bearer test");
        lessons.put(new JSONObject().put("task", "Materiał PBR cegły").put("lesson", "ręczny wniosek"));
        lessons.put(new JSONObject().put("task", "Materiał PBR cegły").put("lesson", "nieudany test")
                .put("evidence", new JSONObject().put("result","failed")));
        lessons.put("invalid");
        JSONArray result = new JSONArray(recall("Tekstura cegły"));
        check(result.length() == 3);
        check(result.getJSONObject(0).getString("task").equals("Materiał PBR brick"));
        check(result.getJSONObject(1).getString("task").equals("Materiał PBR concrete"));
        check(!result.toString().contains("opaque-private-id"));
        check(!result.toString().contains("ręczny"));
        check(!result.toString().contains("example.invalid"));
        for (String query : new String[]{"PR","PBRx","success","job_id","jak i dla"}) check(recall(query).isEmpty());
        send("Pokaż sprawdzone rozwiązania dla PBR kosmos", "Nie mam pasujących");
        check(!send("Pokaż sprawdzone rozwiązania dla tekstury cegły", "PBR brick").contains("PBR wood"));
        send("Pokaż sprawdzone rozwiązania dla qa@example.invalid", "Podaj krótki temat");
        for (String bad : new String[]{"{", "{}", "[\"invalid\"]", "[1]", "[] trailing"}) {
            raw = bad;
            check(recall("PBR").isEmpty());
        }
        raw = "[]";
        verifyEvidence();
        check(recall("PBR").isEmpty());
        check(new JSONArray(recall("test")).length() == 3);
        capacity();
        System.out.println("PASS TestAdvice059 checks=" + checked);
    }
}
