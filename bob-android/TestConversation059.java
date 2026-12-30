package pl.localagent.ai;

import java.io.*;
import java.util.Arrays;
import org.json.JSONArray;
import org.json.JSONObject;

/** Offline differential probe and standalone history tests for a disposable VM. */
public final class TestConversation059 {
    private static int checked;

    private static void check(boolean value, String clue) {
        if (!value) throw new AssertionError(clue);
        checked++;
    }

    private static JSONObject row(String role, String text) throws Exception {
        return new JSONObject().put("role", role).put("content", text);
    }

    private static JSONObject observe(JSONObject test) throws Exception {
        if (test.has("reference")) {
            String raw = test.getJSONArray("notes").toString();
            JSONArray prior = test.getJSONArray("reference");
            PersonalMemory.Result r = PersonalFacts059.correctStored(raw, prior, test.getString("new"));
            return new JSONObject().put("requested", PersonalFacts059.sourceRequest(test.getString("text")))
                    .put("source", PersonalFacts059.source(raw, prior)).put("answer", r.answer)
                    .put("replacement", r.notes == null ? JSONObject.NULL : r.notes).put("reset", r.resetContext);
        }
        if (test.has("personal")) {
            JSONArray notes = test.getJSONArray("personal");
            PersonalFacts059.Question q = PersonalFacts059.question(test.getString("text"));
            String result = PersonalFacts059.answer(notes, q);
            return new JSONObject().put("personal", result == null ? JSONObject.NULL : result).put("notes", notes);
        }
        if (test.has("storage")) {
            String raw = test.getString("storage");
            PersonalMemory.Command cmd = PersonalMemory.command(test.getString("text"));
            PersonalMemory.Result r = PersonalMemory.applyStored(raw, cmd);
            return new JSONObject().put("valid", PersonalMemory.stored(raw) != null)
                    .put("answer", r.answer).put("reset", r.resetContext)
                    .put("replacement", r.notes == null ? JSONObject.NULL : r.notes);
        }
        if (test.has("draft")) {
            String text = test.getString("text"), draft = test.getString("draft");
            WritingCheck059.Limit limit = WritingCheck059.request(text);
            String topic = WritingCheck059.continuation(text, limit, test.optJSONArray("messages"));
            String rule = limit == null ? null : WritingCheck059.grammar(limit, topic == null ? text : topic);
            return new JSONObject().put("writing", NaturalChat.writing(text))
                    .put("follow", NaturalChat.writingFollowup(text, "writing"))
                    .put("limit", limit == null ? "" : (limit.maximum ? "<=" : "=") + limit.words)
                    .put("count", WritingCheck059.count(draft))
                    .put("list", WritingCheck059.wordList(draft))
                    .put("topic", topic == null ? "" : topic)
                    .put("grammar", rule == null ? 0 : rule.getBytes("UTF-8").length);
        }
        if (test.has("history")) {
            JSONArray rows = PersonalMemory.modelHistory(test.getJSONArray("history"));
            JSONArray selected = new JSONArray();
            for (int i = 0; i < rows.length(); i++) {
                JSONObject r = rows.getJSONObject(i);
                selected.put(row(r.getString("role"), r.getString("content")));
            }
            return new JSONObject().put("history", selected);
        }
        String text = test.getString("text");
        JSONArray notes = test.getJSONArray("notes");
        PersonalMemory.Command cmd = PersonalMemory.command(text);
        JSONObject out = new JSONObject().put("action", cmd == null ? "" : cmd.action)
                .put("identity", NaturalChat.identityQuestion(text))
                .put("writing", NaturalChat.writing(text))
                .put("follow", NaturalChat.writingFollowup(text, "writing"))
                .put("sensitive", cmd != null && PersonalMemory.commandSensitive(cmd));
        if (cmd != null && !out.getBoolean("sensitive")) {
            PersonalMemory.Result result = PersonalMemory.apply(notes, cmd);
            notes = new JSONArray(result.notes.toString());
            out.put("answer", result.answer).put("reset", result.resetContext);
        }
        return out.put("notes", notes).put("context", PersonalMemory.context(notes, text));
    }

    private static void replay() throws Exception {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        BufferedWriter out = new BufferedWriter(new OutputStreamWriter(System.out, "UTF-8"));
        String line;
        while ((line = in.readLine()) != null) {
            out.write(observe(new JSONObject(line)).toString());
            out.newLine();
        }
        out.flush();
    }

    private static void examples() throws Exception {
        JSONArray notes = new JSONArray().put("mam na imię Łukasz");
        for (String text : Arrays.asList("Jak mam na imię?", "Bob, jak mam na imei?", "Pamiętasz moje imię?",
                "Hej Bob, przypomnisz mi, jak się nazywam?", "Jak\u00a0mam\u00a0na\u00a0imię?", "A jak ja mam na imie?")) {
            PersonalMemory.Command c = PersonalMemory.command(text);
            check(c != null && c.action.equals("user_name") && !NaturalChat.identityQuestion(text), text);
            check(PersonalMemory.apply(notes, c).answer.equals("Masz na imię Łukasz."), text);
        }
        for (String text : Arrays.asList("Nie zapamiętaj tej notatki", "Napisz opis mojej pamięci",
                "Zmieńmy temat, co to jest fotosynteza?", "Zacznijmy od nowa zadanie 2",
                "Zapomnijmy o tym", "Czy możesz zapisać ten plik?", "Nie zmieniajmy tematu",
                "A jak masz na imię?", "Zapaimętaj, że to jest pomyłka", "Usnu zapamiętane informacje",
                "Co pamiętasz o moim projekcie?", "Zapytałem: jak mam na imię?")) {
            check(PersonalMemory.command(text) == null, text);
        }
        for (String text : Arrays.asList("Zacznijmy od nowa", "Proszę, zmieńmy temat.",
                "Bob, zresetuj kontekst rozmowy", "Zacznijmy rozmowę od nowa", "Nowy temat")) {
            PersonalMemory.Command c = PersonalMemory.command(text);
            check(c != null && c.action.equals("reset_context"), text);
            PersonalMemory.Result result = PersonalMemory.apply(notes, c);
            check(result.resetContext && result.notes.toString().equals(notes.toString()), text);
            JSONArray history = new JSONArray();
            history.put(row("user", "wcześniejsze pytanie")).put(row("assistant", "wcześniejsza odpowiedź"));
            history.put(row("user", text).put("context_reset", true)).put(row("assistant", result.answer));
            history.put(row("user", "nowa wiadomość")).put(row("assistant", "nowa odpowiedź"));
            JSONArray restored = new JSONArray(history.toString());
            JSONArray model = PersonalMemory.modelHistory(restored);
            check(model.length() == 2 && model.getJSONObject(0).getString("content").equals("nowa wiadomość"), text);
            check(restored.toString().equals(history.toString()), text);
        }
    }

    private static void slidingWindow() throws Exception {
        JSONArray all = new JSONArray();
        for (int i = 0; i < 10; i++) {
            all.put(row("user", "PRZED " + i)).put(row("assistant", "PRZED " + i));
        }
        all.put(row("user", "Zacznijmy od nowa").put("context_reset", true));
        all.put(row("assistant", "PRZED odcięciem"));
        for (int i = 0; i < 60; i++) {
            if (i % 5 == 0) {
                all.put(row("user", "Co o mnie pamiętasz?")).put(row("assistant", "Pamiętam:\n• NOTATKA"));
            } else {
                all.put(row("user", "pytanie " + i)).put(row("assistant", "odpowiedź " + i));
            }
        }
        for (int end = 22; end <= all.length(); ++end) {
            JSONArray history = new JSONArray();
            for (int i = Math.max(0, end - 40); i < end; i++) history.put(all.getJSONObject(i));
            JSONArray model = PersonalMemory.modelHistory(new JSONArray(history.toString()));
            check(!model.toString().contains("NOTATKA") && !model.toString().contains("PRZED"), "end=" + end);
            if (model.length() > 0) check(model.getJSONObject(0).getString("role").equals("user"), "end=" + end);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 1 && args[0].equals("--replay")) {
            replay();
            return;
        }
        examples();
        slidingWindow();
        System.out.println("PASS TestConversation059 checks=" + checked);
    }
}
