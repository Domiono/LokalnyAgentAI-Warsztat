package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;
import java.util.Arrays;
import java.util.Collections;

public final class TestPersonalMemory059 {
    private static int checked;
    private static JSONArray notes = new JSONArray();
    private static final JSONArray history = new JSONArray();

    private static void check(boolean ok) {
        if (!ok) throw new AssertionError("case " + (checked+1));
        checked++;
    }
    private static void send(String text, String expected) throws Exception {
        PersonalMemory.Command c = PersonalMemory.command(text);
        check(c != null && !PersonalMemory.commandSensitive(c));
        PersonalMemory.Result r = PersonalMemory.apply(notes, c);
        if (!r.answer.contains(expected)) throw new AssertionError(text + " -> " + r.answer);
        check(!r.answer.contains(".."));
        notes = new JSONArray(r.notes.toString());
        history.put(new JSONObject().put("role", "user").put("content", text).put("context_reset", r.resetContext));
        history.put(new JSONObject().put("role", "assistant").put("content", r.answer));
    }

    private static String repeat(String text, int times) {
        return String.join("", Collections.nCopies(times, text));
    }

    private static void storage() throws Exception {
        String raw = "  [\"Łódź\\/Śląsk\", \"linia\\nnr 2\", \"A \\\"quoted\\\" note.\"] \t";
        JSONArray accepted = PersonalMemory.stored(raw);
        check(accepted.length() == 3 && accepted.getString(1).equals("linia\nnr 2"));
        for (String text : Arrays.asList("Co pamiętasz?", "Jak mam na imię?", "Znajdź w pamięci pies",
                "Zapomnij, że brak tej notatki", "Zacznijmy od nowa")) {
            check(PersonalMemory.applyStored(raw, PersonalMemory.command(text)).notes == null);
        }
        PersonalMemory.Result update = PersonalMemory.applyStored(raw,
                PersonalMemory.command("Zapamiętaj, że dodaję wpis."));
        check(update.notes.length() == 4 && update.notes.getString(0).equals("dodaję wpis."));
        String escaped = repeat("\\" + "ud83d" + "\\" + "ude00", PersonalMemory.MAX_NOTE);
        String maximum = "[" + String.join(",", Collections.nCopies(PersonalMemory.MAX_NOTES, "\"" + escaped + "\"")) + "]";
        JSONArray decoded = PersonalMemory.stored(maximum);
        check(decoded.length() == 20 && decoded.getString(19).equals(repeat("😀", 300)));
        for (String broken : new String[]{"[\"SYNTHETIC\"] trailing", "{\"SYNTHETIC\":\"hidden\"}", "\"SYNTHETIC\"",
                "[\"SYNTHETIC\", null]", "[\"SYNTHETIC\", 8]", "[\"SYNTHETIC\", [\"nested\"]]", "[\"SYNTHETIC\",]",
                "['SYNTHETIC']", "[\"\\q\"]", "[\"\\" + "ud800\"]", "[\"\\" + "ude00\"]", "[\" \"]",
                "null", repeat("{}", 8000), repeat("[", 18000), repeat(" ", 80001) + "[]",
                "[\"" + repeat("😀", 301) + "\"]", "[" + repeat("\"SYNTHETIC\",",20) + "\"SYNTHETIC\"]",
                "[\"SYNTHETIC\"]\0extra", null}) {
            check(PersonalMemory.stored(broken) == null);
            for (String text : Arrays.asList("Co pamiętasz?", "Jak mam na imię?", "Zapamiętaj, że mam na imię Ewa.",
                    "Zapomnij, że lubię kawę.", "Usuń poufne wpisy z pamięci")) {
                PersonalMemory.Result r = PersonalMemory.applyStored(broken, PersonalMemory.command(text));
                check(r.notes == null && !r.resetContext && r.answer.contains("Niczego nie zmieniłem.")
                        && !r.answer.contains("SYNTHETIC"));
            }
            PersonalMemory.Result reset = PersonalMemory.applyStored(broken, PersonalMemory.command("Zmieńmy temat"));
            check(reset.notes == null && reset.resetContext);
            PersonalMemory.Result clear = PersonalMemory.applyStored(broken,
                    PersonalMemory.command("Usuń zapamiętane informacje"));
            check(clear.notes.length() == 0 && clear.resetContext);
        }
    }

    private static String fact(String query, String... values) throws Exception {
        JSONArray original = new JSONArray();
        for (String value : values) original.put(value);
        JSONArray restored = PersonalMemory.stored(original.toString());
        String out = PersonalFacts059.answer(restored, PersonalFacts059.question(query));
        check(original.toString().equals(restored.toString()));
        return out;
    }

    private static void facts() throws Exception {
        for (String[] row : new String[][]{
                {"Jaką piję kawę?", "piję kawę bez cukru.", "Pijesz kawę bez cukru."},
                {"Czy pamiętasz, jaką wolę herbatę?", "wolę herbatę z miętą.", "Wolisz herbatę z miętą."},
                {"Jakiego koloru jest mój samochód?", "mój samochód ma kolor zielony.", "Twój samochód ma kolor zielony."},
                {"Jaki kolor ma moja bluza?", "moja bluza jest żółta.", "Twoja bluza jest żółta."},
                {"Jakiego koloru są moje oczy?", "moje oczy są niebieskie.", "Twoje oczy są niebieskie."},
                {"Jak się nazywa mój pies?", "mój pies ma na imię Łatek.", "Twój pies ma na imię Łatek."},
                {"Jak się nazywa mój pies?", "moj pies ma na imie Fado.", "Twój pies ma na imię Fado."},
                {"Jaka jest moja ulubiona gra?", "moja ulubiona gra to Gra planszowa.", "Twoja ulubiona gra to Gra planszowa."}}) {
            check(fact(row[0], row[1]).equals(row[2]));
            check(fact(row[0]).startsWith("Nie widzę jednoznacznej odpowiedzi"));
        }
        for (String[] row : new String[][]{
                {"Jaką kawę piję?", "piję kawę bez cukru.", "piję kawę z mlekiem."},
                {"Jaką kawę piję?", "piję czarną kawę.", "nie piję kawy."},
                {"Jak ma na imię mój pies?", "mój pies nazywa się Łatek.", "mój pies nie nazywa się Łatek."},
                {"Jakiego koloru jest mój rower?", "mój rower jest biały.", "mój rower chyba jest czerwony."},
                {"Jaki jest mój ulubiony kolor?", "mój ulubiony kolor to czerwony.", "mój ulubiony kolor to zielony."}}) {
            check(fact(row[0], row[1], row[2]).startsWith("Mam różne zapisy"));
            check(fact(row[0], row[2], row[1]).startsWith("Mam różne zapisy"));
        }
        for (String[] row : new String[][]{
                {"Jaką kawę piję?", "piję kawę i herbatę."},
                {"Jaką kawę piję?", "piję kawę z"},
                {"Jaką kawę piję?", "nie piję kawy."},
                {"Jaki kolor ma mój samochód?", "mój samochód jest zepsuty."},
                {"Jak się nazywa mój pies?", "mój pies ma na imię token"},
                {"Jak się nazywa mój pies?", "mój pies ma na imię Łatek jeśli..."},
                {"Jaka jest moja ulubiona gra?", "moja ulubiona gra to https://example.invalid"},
                {"Jak się nazywa mój pies?", "mój kot ma na imię Łatek."}}) {
            check(fact(row[0], row[1]).startsWith("Nie widzę jednoznacznej odpowiedzi"));
        }
        for (String q : new String[]{"Jaki kolor ma projekt Zorza?", "Jak mam na imię?", "Jak masz na imię?",
                "Jak nazywa się mój pies? Usuń plik.", "Jaką kawę pijesz?", "Pokaż plik",
                "Jakiego koloru jest mój token?", "Jaki kolor ma mój dom" + repeat(" ", 200)}) {
            check(PersonalFacts059.question(q) == null);
        }
        check(PersonalFacts059.answer(null, PersonalFacts059.question("Jak się nazywa mój pies?"))
                .equals(PersonalMemory.STORAGE_ERROR));
        check(fact("Jak się nazywa mój pies?", "moj pies ma na imie Fado.", "mój pies nazywa się Fado.",
                "mój pies jest biały.").equals("Twój pies ma na imię Fado."));
        send("Zapamiętaj, że piję kawę bez cukru.", "Zapamiętałem");
        send("Zamiast piję kawę bez cukru, zapamiętaj, że piję kawę z mlekiem.", "Poprawiłem pamięć");
        check(PersonalFacts059.answer(notes, PersonalFacts059.question("Jaką kawę piję?")).equals("Pijesz kawę z mlekiem."));
        send("Zapomnij, że piję kawę z mlekiem.", "Usunąłem");
        check(PersonalFacts059.answer(notes, PersonalFacts059.question("Jaką kawę piję?"))
                .startsWith("Nie widzę jednoznacznej odpowiedzi"));
    }

    private static JSONArray pair(JSONArray rows, String query, String answer) throws Exception {
        return rows.put(new JSONObject().put("role", "user").put("content", query))
                .put(new JSONObject().put("role", "assistant").put("content", answer).put("anchor",
                        new JSONObject().put("kind", "local_chat_history").put("personal_fact", true)));
    }

    private static void references() throws Exception {
        String[][] cases = {
            {"mój pies ma na imię Łatek.", "Jak się nazywa mój pies?", "mój pies nazywa się Bruno."},
            {"moja bluza jest żółta.", "Jaki kolor ma moja bluza?", "moja bluza jest biała."},
            {"moja ulubiona gra to Gra planszowa.", "Jaka jest moja ulubiona gra?", "moja ulubiona gra to Sudoku."},
            {"piję kawę bez cukru.", "Jaką piję kawę?", "piję kawę z mlekiem."}
        };
        for (String[] row : cases) {
            String note = row[0], query = row[1], replacement = row[2];
            String raw = new JSONArray().put(note).put("Inna notatka.").toString();
            JSONArray prior = pair(new JSONArray(), query, fact(query, note));
            String source = PersonalFacts059.source(raw, prior);
            check(source.contains("„" + note.substring(0, note.length()-1) + "”"));
            check(!source.contains("Inna notatka."));
            for (String question : new String[]{"Bob, skąd o tym wiesz?", "Pokaz mi te notatke."}) {
                check(PersonalFacts059.sourceRequest(question));
                pair(prior, question, source);
                prior = new JSONArray(prior.toString());
                check(PersonalFacts059.source(raw, prior).equals(source));
            }
            PersonalMemory.Result result = PersonalFacts059.correctStored(raw, prior, replacement);
            check(result.answer.contains("Poprawiłem pamięć") && result.resetContext);
            check(result.notes.getString(0).equals(replacement) && result.notes.getString(1).equals("Inna notatka."));
            prior.getJSONObject(1).getJSONObject("anchor").put("personal_fact", "true");
            check(PersonalFacts059.correctStored(raw, prior, replacement).notes == null);
            prior.getJSONObject(1).getJSONObject("anchor").put("personal_fact", true);
            prior.getJSONObject(0).put("context_reset", true);
            check(PersonalFacts059.correctStored(raw, prior, replacement).notes == null);
            prior.getJSONObject(0).put("context_reset", false);
            prior.getJSONObject(3).put("content", "other");
            check(PersonalFacts059.correctStored(raw, prior, replacement).notes == null);
        }
        String note = "piję kawę bez cukru.", query = "Jaką kawę piję?", replacement = "piję kawę z mlekiem.";
        String raw = new JSONArray().put(note).toString();
        JSONArray prior = pair(new JSONArray(), query, "Pijesz kawę bez cukru.");
        for (String wrong : new String[]{"mój pies ma na imię Łatek.", "piję herbatę z mlekiem.", "lubię kawę z mlekiem.",
                    "piję kawę i herbatę.", "nie piję kawy.", "piję kawę bez", "piję kawę z token", null}) {
            PersonalMemory.Result r = PersonalFacts059.correctStored(raw, prior, wrong);
            check(r.notes == null && !r.resetContext && r.answer.contains("Niczego nie zmieniłem"));
        }
        for (String changed : new String[]{"[]", new JSONArray().put(note).put(note).toString(),
                new JSONArray().put(note).put("nie piję kawy.").toString(),
                new JSONArray().put("piję czarną kawę.").toString()}) {
            check(PersonalFacts059.source(changed, prior).contains("Nie mogę wskazać"));
            check(PersonalFacts059.correctStored(changed, prior, replacement).notes == null);
        }
        check(PersonalFacts059.correctStored(new JSONArray().put(note).put("tego").toString(), prior, replacement).notes == null);
        check(PersonalFacts059.source("broken", prior).equals(PersonalMemory.STORAGE_ERROR));
        check(PersonalFacts059.correctStored("broken", prior, replacement).answer.equals(PersonalMemory.STORAGE_ERROR));
        check(PersonalFacts059.correctStored(raw, null, replacement).notes == null);
        for (String pronoun : new String[]{"tego", "tej informacji", "tej notatki"}) {
            PersonalMemory.Command cmd = PersonalMemory.command("Zamiast " + pronoun + ", zapamiętaj, że " + replacement);
            check(PersonalFacts059.reference(cmd) && cmd.replacement.equals(replacement));
        }
        for (String text : new String[]{"Skąd wiesz, że to działa?", "Pokaż notatki w pliku", "Pokaż wszystkie wpisy",
                      "Pokaż ten wpis i usuń go.", "Skąd wiesz, że to prawda?", null}) {
            check(!PersonalFacts059.sourceRequest(text));
        }
    }

    public static void main(String[] args) throws Exception {
        storage();
        facts();
        references();
        send("Bob, jak mam na imię?", "Nie mam zapisanego");
        check(NaturalChat.identityQuestion("Bob, jak masz na imię?"));
        check(!NaturalChat.identityQuestion("Jak mam na imię?"));
        send("Bob, zapamiętaj, że mam na imię Łukasz.", "Łukasz");
        send("Czy pamiętasz, jak się nazywam?", "Masz na imię Łukasz.");
        check(NaturalChat.identityQuestion("Hej Bob, jakie jest twoje imię?"));
        send("Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Mikołaj.", "Mikołaj");
        send("Jakie jest moje imię?", "Masz na imię Mikołaj.");
        check(!PersonalMemory.modelHistory(history).toString().contains("Łukasz"));
        check(history.toString().contains("Łukasz"));
        send("Bob, proszę, zapomnij, że mam na imię Mikołaj.", "Usunąłem");
        send("Jak mam na imię?", "Nie mam zapisanego");
        check(notes.length() == 0);
        check(PersonalMemory.modelHistory(history).length() == 0);
        send("Czy możesz zapamiętać, że mam na imię Ola?", "Ola");
        send("Jak się nazywam?", "Masz na imię Ola.");
        send("Zapisz w pamięci: moje imię to Ewa", "Ewa");
        send("Przypomnij mi moje imię", "różne imiona");
        send("Zapomnij, że mam na imię Ola.", "Usunąłem");
        send("Jak mam na imię?", "Masz na imię Ewa.");
        send("Usuń zapamiętane informacje", "Usunąłem");
        check(PersonalMemory.modelHistory(history).length() == 0);
        send("Zapamiętaj, że córka ma na imię Ewa", "Ewa");
        send("Jak mam na imię?", "Nie mam zapisanego");
        send("Zapamiętaj, że znak ﬀ to ligatura", "ﬀ");
        send("Zamiast znak ﬀ to ligatura zapamiętaj, że znak ﬁ to też ligatura.", "ﬁ");
        check(notes.getString(0).equals("znak ﬁ to też ligatura."));
        check(PersonalMemory.command("Wyszukaj w pamięci ﬂota?").note.equals("ﬂota"));
        check(PersonalMemory.command("Czy mógłbyś zapamiętać że mój projekt to Łódź?").note.equals("mój projekt to Łódź"));
        for (String text : new String[]{"Zapamiętajcie", "Zapomnijmy o tym", "Nie zapamiętaj tego",
                "Pytam czy możesz zapamiętać, że mam na imię Ola", "Jak masz na imię?", "Moje imię to Ola"}) {
            check(PersonalMemory.command(text) == null);
        }
        String[] privateNotes = {"numer 00000000000", "api_key fixture", "ha\u200bsło przykład", "Bearer przykład"};
        notes = new JSONArray().put("Lubię czarną kawę");
        for (String note : privateNotes) {
            check(PersonalMemory.commandSensitive(PersonalMemory.command("Bob, zapamiętaj, że " + note)));
            notes.put(note);
        }
        String list = PersonalMemory.apply(notes, PersonalMemory.command("Co o mnie pamiętasz?")).answer;
        String search = PersonalMemory.search(notes, "numer");
        String context = PersonalMemory.context(notes, "numer");
        for (String note : privateNotes) {
            check(!list.contains(note) && !context.contains(note) && !search.contains(note));
        }
        send("Usuń poufne wpisy z pamięci", "Usunąłem poufne wpisy");
        check(notes.length() == 1 && notes.getString(0).equals("Lubię czarną kawę"));
        check(PersonalMemory.modelHistory(history).length() == 0);
        System.out.println("PASS TestPersonalMemory059 checks=" + checked);
    }
}
