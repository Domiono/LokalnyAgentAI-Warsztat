package pl.localagent.ai;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Test-only dialogue replay over synthetic data. No Android context, preferences,
 * project file, model, command executor or network connection is available here.
 */
public final class TestFollowups059 {
    private static final class Fixture implements ProjectContext059.Read {
        String path, body;
        int reads;
        String disabled = "[]";
        JSONObject anchor;
        final JSONArray lessons = new JSONArray();

        public byte[] file(String requested) {
            if (!path.equals(requested)) throw new AssertionError("Unexpected path");
            ++reads;
            return body.getBytes(StandardCharsets.UTF_8);
        }

        JSONObject turn(JSONObject input) throws Exception {
            String text = input.getString("text");
            if (input.has("body")) body = input.getString("body");
            if (input.has("add")) lessons.put(input.getJSONObject("add"));
            String answer = "";
            JSONObject next = null;
            int before = reads;
            Advice059.Request request = Advice059.request(text, anchor);
            if (request != null) {
                Advice059.Result result = Advice059.apply(request, anchor, lessons, disabled);
                answer = result.answer;
                next = result.anchor;
                if (result.updated != null) disabled = result.updated;
            } else {
                Dialogue059.Result calc = Dialogue059.reply(text, anchor);
                if (calc != null) {
                    answer = calc.answer;
                    next = calc.anchor;
                } else {
                    ProjectContext059.Request local = ProjectContext059.request(text, anchor);
                    if (local != null) {
                        ProjectContext059.Result result = ProjectContext059.run(local, anchor,
                                input.optString("project", "A"), this);
                        answer = result.answer;
                        next = result.anchor == null ? new JSONObject().put("kind", "project_read") : result.anchor;
                    }
                }
            }
            // Round-trip each anchor like a process restart. An unrelated
            // message has no anchor and cannot revive an earlier selection.
            anchor = next == null ? null : new JSONObject(next.toString());
            return new JSONObject().put("answer", answer).put("reads", reads-before)
                    .put("anchor", anchor == null ? JSONObject.NULL : anchor)
                    .put("muted", new JSONArray(disabled));
        }
    }

    private static JSONArray run(JSONObject test) throws Exception {
        Fixture f = new Fixture();
        f.path = test.optString("path", "mathdemo.py");
        f.body = test.optString("body", "");
        JSONArray lessons = test.optJSONArray("lessons");
        if (lessons != null) for (int i = 0; i < lessons.length(); ++i) f.lessons.put(lessons.get(i));
        JSONArray turns = test.getJSONArray("turns"), out = new JSONArray();
        for (int i = 0; i < turns.length(); ++i) out.put(f.turn(turns.getJSONObject(i)));
        return out;
    }

    private static void quick() throws Exception {
        String[][] cases = {
            {"Pokaż plik mathdemo.py", "return a + b"},
            {"Nie rozumiem.", "6 + 3 = 9."},
            {"Przelicz 180 litrów na godzinę.", "Na jaką jednostkę"},
            {"Nie rozumiem.", "Podaj jednostkę docelową"},
            {"Na litry na minutę.", "3 l/min."},
            {"Pokaż wiersz 2", "Najpierw odczytaj"},
            {"Przelicz 20 kg na g.", "20000 g."},
            {"Zmieńmy temat.", ""},
            {"A 30?", ""}
        };
        JSONArray turns = new JSONArray();
        for (String[] row : cases) turns.put(new JSONObject().put("text", row[0]));
        JSONArray out = run(new JSONObject().put("body", "def add(a, b):\n    return a + b\n").put("turns", turns));
        for (int i = 0; i < cases.length; ++i) {
            JSONObject result = out.getJSONObject(i);
            String expected = cases[i][1], answer = result.getString("answer");
            if (expected.isEmpty() ? !answer.isEmpty() : !answer.contains(expected))
                throw new AssertionError("Unexpected destination at turn " + i);
            if (result.getInt("reads") != (i < 2 ? 1 : 0)) throw new AssertionError("Unexpected file read");
        }
        System.out.println("PASS TestFollowups059 turns=" + out.length());
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) { quick(); return; }
        if (args.length != 1 || !"--replay".equals(args[0])) throw new IllegalArgumentException("Invalid test mode");
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        BufferedWriter out = new BufferedWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8));
        String line;
        while ((line = in.readLine()) != null) {
            out.write(run(new JSONObject(line)).toString());
            out.newLine();
        }
        out.flush();
    }
}
