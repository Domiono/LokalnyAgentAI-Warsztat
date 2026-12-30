package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;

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

    public static void main(String[] args) throws Exception {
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
