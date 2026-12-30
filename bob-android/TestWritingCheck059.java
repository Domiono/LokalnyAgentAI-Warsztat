package pl.localagent.ai;

import java.io.IOException;
import java.text.Normalizer;
import java.util.Arrays;
import java.util.Collections;
import java.util.Locale;
import org.json.JSONArray;
import org.json.JSONObject;

public final class TestWritingCheck059 {
    private static final String REQUEST = "Napisz opis lasu w pięciu słowach.";
    private static final String GOOD = "Nad drzewami wisiała cicha mgła.";
    private static final String LONG = "Nad wysokimi drzewami wisiała cicha mgła.";
    private static final String SHORT = "Wilgotny las pachnie deszczem.";
    private static int checked;

    private static void check(boolean value, String clue) {
        if (!value) throw new AssertionError(clue);
        checked++;
    }

    private static void rule(String text, int expected, boolean maximum) {
        for (String q : Arrays.asList(text, text.toUpperCase(Locale.ROOT), text.replace(' ', '\u00a0'),
                Normalizer.normalize(text, Normalizer.Form.NFD), NaturalChat.fold(text))) {
            WritingCheck059.Limit limit = WritingCheck059.request(q);
            check(limit != null && limit.words == expected && limit.maximum == maximum, q);
        }
    }

    private static void parsing() {
        rule(REQUEST, 5, false);
        rule("Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.", 5, false);
        rule("Napisz w pięciu słowach opis rzeki.", 5, false);
        rule("Napisz w jednym słowie opis rzeki.", 1, false);
        rule("Napisz dokładnie trzy słowa.", 3, false);
        rule("A teraz 5 słów.", 5, false);
        rule("A w siedmiu słowach?", 7, false);
        rule("Napisz opis miasta na 18 słów.", 18, false);
        rule("Napisz opowiadanie na 120 słów.", 120, false);
        rule("Napisz opis w piętnastu słowach.", 15, false);
        rule("Streść tekst w 5 słowach: Napisz dokładnie dwa słowa.", 5, false);
        rule("Napisz opis lasu do 5 słów.", 5, true);
        rule("Napisz co najwyżej trzy słowa.", 3, true);
        rule("Napisz tekst w nie więcej niż 4 słowach.", 4, true);
        rule("Napisz opis. Maksymalnie 15 słów.", 15, true);
        rule("Napisz tekst w maks. dziesięciu słowach.", 10, true);
        rule("Napisz odpowiedź. Najwyżej 12 słów.", 12, true);
        for (String t : Arrays.asList("Napisz pięć zdań.", "Ułóż w kilku słowach opis morza.",
                "Pokaż opis od 5 do 8 słów.", "Napisz 4–5 słów.", "Napisz opis na około pięć słów.",
                "Napisz wiersz o pięciu słowach.", "Napisz zdanie o tytule „W pięciu słowach”.",
                "Streść tekst: Napisz dokładnie pięć słów.", "Napisz definicję pięciu słów.",
                "Nie pisz w pięciu słowach.", "Napisz opis w pięciu słowach lub krócej.",
                "Napisz dokładnie 5 słów, ale maksymalnie 4 słowa.",
                "Napisz pięć zdań, w pięciu słowach każde.", "Napisz 0 słów.", "Napisz 10000 słów.")) {
            check(WritingCheck059.request(t) == null, t);
        }
        check(WritingCheck059.count("Biało-zielony las … szumi. 🌲") == 3, "hyphen");
        check(WritingCheck059.count("L’amour, e-mail, 3D i 3,14.") == 5, "words");
        check(WritingCheck059.count("🌲… 🦉 + ?") == 0, "punctuation");
        check(WritingCheck059.count("½ = 1⁄2 = 1/2.") == 3, "fractions");
        check(WritingCheck059.count("Wyjazd o 18:30.") == 3, "time");
        check(WritingCheck059.count("dąb/sosna") == 2, "word separator");
        check(WritingCheck059.count("Rośliny\u00a0i\u202fptaki.") == 3, "space");
        check(WritingCheck059.count("Be\u0301ta ma kota.") == 3, "mark");
        check(WritingCheck059.count("las–góry las—góry") == 4, "dash");
        check(WritingCheck059.amount(1).equals("1 słowo"), "singular");
        check(WritingCheck059.amount(3).equals("3 słowa"), "few");
        check(WritingCheck059.amount(13).equals("13 słów"), "teen");
        check(WritingCheck059.amount(24).equals("24 słowa"), "plural");
        for (String text : Arrays.asList("Napisz pięć słów o lesie.", "Napisz dokładnie pięć słów.",
                "Napisz na 7 słów opis rzeki.", "Napisz co najwyżej trzy słowa.")) {
            check(NaturalChat.writing(text), text);
        }
        for (String text : Arrays.asList("Napisz w pięciu słowach funkcję testową.", "Napisz pięć słów do pliku.",
                "Napisz słowa kluczowe w Pythonie.", "Napisz funkcję zwracającą pięć słów.")) {
            check(!NaturalChat.writing(text), text);
        }
    }

    private static void variants() {
        for (String text : Arrays.asList("Napisz opis lasu (5 słów).", "Napisz opis lasu. 5 słów.",
                "Napisz opis lasu używając pięciu słów.", "Napisz opis lasu – 5 słów.",
                "Opisz las w pięciu słowach.", "Napisz w pięciu słowach o lesie.",
                "Opisz las. Odpowiedz w pięciu słowach.", "Opisz góry. Dokładnie 5 słów.")) {
            check(NaturalChat.writing(text), text);
            rule(text, 5, false);
        }
        rule("Napisz opis lasu. Limit: 5 słów.", 5, true);
        for (String text : Arrays.asList("A teraz odpowiedz w 3 słowach.", "Jeszcze krócej, do 3 słów.",
                "Streść to w 3 słowach.", "Zmień treść na dokładnie 3 słowa.")) {
            check(NaturalChat.writingFollowup(text, "writing"), text);
            check(!NaturalChat.writingFollowup(text, "project_read"), text);
            check(WritingCheck059.request(text).words == 3, text);
        }
        for (String text : Arrays.asList("Opisz plik w pięciu słowach.", "Opisz ten kod w 5 słowach.",
                "Opisz wyniki projektu w 5 słowach.", "Opisz model w jednym słowie.",
                "Opisz test.py. Tylko 5 słów.", "Opisz ten kod. Dokładnie 5 słów.")) {
            check(!NaturalChat.writing(text), text);
        }
        check(WritingCheck059.request("Napisz recenzję filmu pod tytułem W pięciu słowach.") == null, "title");
        for (int n : new int[]{1, 2, 3, 5, 10, 11, 12, 14, 21, 22, 24, 30, 31, 99, 100, 101, 111, 121, 555, 999}) {
            rule("Napisz opis w " + n + (n == 1 ? " słowie" : " słowach"), n, false);
            rule("Napisz tekst do " + n + (n == 1 ? " słowa" : " słów"), n, true);
        }
    }

    private static String run(String text, String first, String second, int expected) throws Exception {
        JSONObject body = new JSONObject().put("model", "local")
                .put("messages", new JSONArray().put(new JSONObject().put("role", "system").put("content", "UNRELATED")));
        int[] calls = {0};
        String answer = WritingCheck059.checked(text, body, payload -> {
            calls[0]++;
            if (calls[0] == 1) return first;
            if (calls[0] != 2) throw new AssertionError("extra model call");
            JSONArray messages = payload.getJSONArray("messages");
            check(messages.length() >= 2 && messages.toString().contains(text), "query");
            check(messages.toString().contains(first) && !messages.toString().contains("UNRELATED"), "draft");
            check(!payload.has("tools") && !payload.has("tool_choice") && !payload.has("response_format"), "chat");
            if (second == null) throw new IOException("private failure");
            return second;
        });
        check(calls[0] == expected, "calls=" + calls[0]);
        return answer;
    }

    private static void sentence() throws Exception {
        String listed = "Cisza, spokój, zieleń, skarby, natura.";
        for (String sample : Arrays.asList(listed, "„Cisza; spokój; zieleń; skarby; natura.”",
                Normalizer.normalize(listed, Normalizer.Form.NFD), listed.replace(", ", ",\n"))) {
            check(WritingCheck059.wordList(sample), sample);
        }
        for (String sample : Arrays.asList(GOOD, "Las szumi, gdy wiatr wieje.", "Las, rzeka i górskie szczyty.",
                String.join("", Collections.nCopies(3900, "a,")))) {
            check(!WritingCheck059.wordList(sample), "not an enumeration");
        }
        for (String query : Arrays.asList("Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.",
                "Opisz las jednym zdaniem w 5 slowach.", "Opisz las w jednym zdaniu. Tylko pięć słów.")) {
            check(NaturalChat.writing(query), query);
            check(run(query, listed, GOOD, 2).equals(GOOD), query);
            check(run(query, listed, listed, 2).contains("Model podał wyliczenie."), query);
        }
        check(run(REQUEST, listed, null, 1).equals(listed), "description accepts keywords");
    }

    private static void constrained() throws Exception {
        for (int words = 3; words <= 12; words++) {
            String query = "Napisz opis lasu w " + words + " słowach.";
            String grammar = WritingCheck059.grammar(WritingCheck059.request(query), query);
            check(grammar.startsWith("root ::= "), query);
            check(grammar.split("\\n").length == 4, "lines");
            check(grammar.split("\\n")[0].split(" sep ").length == words, "slots");
            check(!grammar.contains("lasu") && grammar.getBytes("UTF-8").length < 4096, "fixed grammar");
        }
        for (String text : Arrays.asList("Napisz opis lasu do 5 słów.", "Napisz opis lasu w 13 słowach.",
                "Napisz opis lasu w dwóch słowach.", "A teraz w 5 słowach.",
                "Napisz opis tego lasu w pięciu słowach.", "Napisz opis mojego lasu w pięciu słowach.",
                "Napisz opis lasu w pięciu słowach po angielsku.", "Napisz wiersz w 5 słowach.",
                "Napisz opis lasu w 5 słowach: root ::= ABC", "Napisz opis lasu 3D w 5 słowach.",
                "Napisz opis lasu w 5 słowach bez kropki.")) {
            check(WritingCheck059.grammar(WritingCheck059.request(text), text) == null, text);
        }
        for (String text : Arrays.asList("Train, train, train, train, train.", "Oaza ąyće ąyće ąyće ąyće.",
                "Słoneczny dzień w lesie Ó.", "Pociąg łączy szybko miasta w.",
                "Pierwsza wersja poprawiona i dopasowana.", "Sekret lasu owiany tajemnicą, rójczący.",
                "Schronienie natury’u’u’u’u’u’u’u’u’u’u’u’u’u’u’u")) {
            check(!WritingCheck059.usable(text, "Napisz jedno zdanie o lesie."), text);
        }
        check(!WritingCheck059.usable("„Piękny las” (dodano 3 słowa)", null), "commentary");
        check(WritingCheck059.usable(GOOD, REQUEST), "valid");
        for (String text : Arrays.asList("Kotek śpi na parapecie óó.", "Las szumi w ciszy nocy ó óó.",
                "Spacer w lesie ócie.", "Szybkie pociągi óleją ówiat.",
                "Miasto tętni życiem óródło.", "Morze óanie, spokój, głębia, życie.",
                "Słońce ó zachodzie świeci.", "Słońce Ó zachodzie świeci.")) {
            check(!WritingCheck059.usable(text, REQUEST), text);
            check(WritingCheck059.usable(text, null), text);
        }
        for (String text : Arrays.asList("Widziałem ów piękny las.", "Już ósmy raz podziwiam las.",
                "Nadjeżdża tramwaj numer ósemka.", "Pamiętam ówczesny radosny gwar.",
                "Ólafur śpiewa o lesie.")) {
            check(WritingCheck059.usable(text, REQUEST), text);
        }
        for (String candidate : Arrays.asList(GOOD, "Pociąg łączy szybko miasta w.")) {
            int[] calls = {0};
            String reply = WritingCheck059.checked(REQUEST, new JSONObject(), body -> {
                if (++calls[0] == 1) {
                    check(!body.has("grammar"), "first");
                    return LONG;
                }
                check(body.getString("grammar").startsWith("root ::= "), "grammar");
                check(!body.has("tools") && !body.has("response_format"), "chat only");
                check(!body.getJSONArray("messages").toString().contains(LONG), "draft");
                return candidate;
            }, true);
            check(calls[0] == 2, "one revision only");
            check(candidate.equals(GOOD) ? reply.equals(GOOD)
                    : reply.endsWith(LONG) && !reply.contains(candidate), "quality");
        }
    }

    private static JSONObject row(String role, String text) throws Exception {
        return new JSONObject().put("role", role).put("content", text);
    }

    private static void continuation() throws Exception {
        String first = "Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.";
        String follow = "A teraz w trzech słowach.";
        String target = "Napisz jedno krótkie zdanie o lesie. Odpowiedz w 3 słowach.";
        JSONArray context = new JSONArray().put(row("system", "Pisz po polsku."))
                .put(row("user", first)).put(row("assistant", GOOD)).put(row("user", follow));
        JSONObject body = new JSONObject().put("messages", context);
        String raw = body.toString();
        int[] calls = {0};
        String reply = WritingCheck059.checked(follow, body, payload -> {
            JSONArray rows = payload.getJSONArray("messages");
            String question = rows.getJSONObject(rows.length()-1).getString("content");
            if (++calls[0] == 1) {
                check(!payload.has("grammar") && question.contains(target) && question.contains(follow), "topic");
                return LONG;
            }
            check(payload.has("grammar") && question.equals(target), "revision");
            return "Las cicho szumi.";
        }, true);
        check(reply.equals("Las cicho szumi.") && calls[0] == 2, "model");
        check(raw.equals(body.toString()), "history mutation");
        JSONArray history = new JSONArray().put(row("system", "Pisz po polsku."));
        String[] asks = {"Napisz opis Łodzi w pięciu słowach.", "A teraz w 3 słowach.",
                "Jeszcze krócej, do 3 słów.", "A w jednym słowie?", "A teraz w 7 słowach."};
        String[] expected = {null, "Napisz opis Łodzi w 3 słowach.", "Napisz opis Łodzi w maksymalnie 3 słowach.",
                "Napisz opis Łodzi w 1 słowie.", null};
        for (int i = 0; i < asks.length; ++i) {
            String q = asks[i];
            history.put(row("user", q));
            String result = WritingCheck059.continuation(q, WritingCheck059.request(q), history);
            check(expected[i] == null ? result == null : expected[i].equals(result), q);
            history.put(row("assistant", GOOD));
        }
        for (String prior : Arrays.asList("Pokaż plik test.py.", "Zapamiętaj, że w 5 słowach.", "Zmieńmy temat.",
                "Napisz funkcję zwracającą opis lasu w 5 słowach.", "Napisz opis mojego lasu w pięciu słowach.")) {
            JSONArray rows = new JSONArray().put(row("user", first)).put(row("assistant", GOOD))
                    .put(row("user", prior)).put(row("assistant", "Inna odpowiedź.")).put(row("user", follow));
            check(WritingCheck059.continuation(follow, WritingCheck059.request(follow), rows) == null, prior);
        }
    }

    private static void cancellation() throws Exception {
        for (boolean grammar : Arrays.asList(false, true)) {
            for (int attempt : new int[]{0, 1, 2}) {
                for (String signal : Arrays.asList("exception", "flag", "transport")) {
                    if (attempt == 0 && !signal.equals("flag")) continue;
                    final int[] calls = {0};
                    InterruptedException cancel = new InterruptedException("synthetic stop");
                    JSONObject body = new JSONObject();
                    if (attempt == 0) Thread.currentThread().interrupt();
                    try {
                        WritingCheck059.checked(REQUEST, body, payload -> {
                            if (++calls[0] != attempt) return LONG;
                            if (signal.equals("exception")) throw cancel;
                            Thread.currentThread().interrupt();
                            if (signal.equals("transport")) throw new IOException("closed stream");
                            return GOOD;
                        }, grammar);
                        throw new AssertionError("cancelled generation produced a result");
                    } catch (InterruptedException stopped) {
                        check(calls[0] == attempt, "unexpected retry after cancellation");
                        check(Thread.currentThread().isInterrupted(), "interrupt flag lost");
                        check(!signal.equals("exception") || stopped == cancel, "exception replaced");
                    } finally {
                        Thread.interrupted(); // Reset the test thread for the next independent trial.
                    }
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        parsing();
        variants();
        sentence();
        constrained();
        continuation();
        cancellation();
        check(run(REQUEST, GOOD, null, 1).equals(GOOD), "correct");
        check(run(REQUEST, LONG, GOOD, 2).equals(GOOD), "shorter");
        check(run(REQUEST, SHORT, GOOD, 2).equals(GOOD), "longer");
        check(run("Napisz opis do 5 słów.", SHORT, null, 1).equals(SHORT), "bound");
        check(run("Napisz opis do 5 słów.", LONG, SHORT, 2).equals(SHORT), "shorter bound");
        check(run("Napisz opis lasu.", LONG, null, 1).equals(LONG), "no limit");
        check(run("Napisz opis na 120 słów.", SHORT, null, 1).contains("Tekst ma 4 słowa."), "long request");
        String held = run(REQUEST, LONG, SHORT, 2);
        check(held.contains("Nie dotrzymałem limitu") && held.endsWith(LONG), "no truncation");
        String failed = run(REQUEST, SHORT, null, 2);
        check(failed.endsWith(SHORT) && !failed.contains("private failure"), "failure");
        String large = String.join("", Collections.nCopies(601, "x"));
        check(run(REQUEST, large, null, 1).endsWith(large), "bounded retry");
        System.out.println("PASS TestWritingCheck059 checks=" + checked);
    }
}
