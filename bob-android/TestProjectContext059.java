package pl.localagent.ai;

import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

public final class TestProjectContext059 {
    private static String content = "def dodaj(a, b):\n"
            + "    return a + b\n"
            + "# Przeglad trzeciego wiersza\n"
            + "def pomnoz(x, y):\n"
            + "    return x * y\n"
            + "# Koniec przykladu\n";
    private static int checked, reads;
    private static JSONObject anchor;
    private static final ProjectContext059.Read READER = path -> {
        reads++;
        if (!path.equals("mathdemo.py") && !path.equals("zażółć.py")) throw new AssertionError(path);
        return content.getBytes(StandardCharsets.UTF_8);
    };
    private static final ProjectContext059.Read FORBIDDEN = path -> {
        throw new AssertionError("Unexpected read of " + path);
    };

    private static void check(boolean ok) {
        if (!ok) throw new AssertionError("case " + (checked+1));
        checked++;
    }
    private static String send(String text, String wanted) throws Exception {
        ProjectContext059.Request cmd = ProjectContext059.request(text, anchor);
        check(cmd != null);
        ProjectContext059.Result result = ProjectContext059.run(cmd, anchor, "proj", READER);
        if (!result.answer.contains(wanted)) throw new AssertionError(text + " -> " + result.answer);
        anchor = result.anchor == null ? null : new JSONObject(result.anchor.toString());
        check(anchor == null || !anchor.toString().contains("return"));
        return result.answer;
    }

    public static void main(String[] args) throws Exception {
        send("Bob, czy mozesz pokazac mi wiersze od 1 do 2 w pliku mathdemo.py?", "2:     return a + b");
        send("Co robi ten fragment?", "sumę wartości a i b");
        send("Nie rozumiem.", "Wiersz 2. Przyjmijmy a = 6 i b = 3. Wtedy 6 + 3 = 9.");
        int snapshot = reads;
        send("Jakiego narzedzia uzyles?", "Użyłem lokalnego podglądu pliku.");
        send("A kolejne 99 wierszy?", "Podaj poprawny zakres do 40");
        send("Nie rozumiem.", "Napisz np. „Pokaż wiersz 1”.");
        check(reads == snapshot);
        send("A nastepne 3 wiersze?", "5:     return x * y");
        check(!anchor.has("range_hint"));
        snapshot = reads;
        send("Ktory to plik?", "mathdemo.py, wiersze 3–5 z 6.");
        check(reads == snapshot);
        send("Pokaż wiersz 7", "Nie ma takiego wiersza w tym pliku.");
        send("Pokaz poprzednie 2 wiersze", "Odczyt wierszy 1–2");
        send("A od 4 do 5?", "Odczyt wierszy 4–5");
        send("Wyjasnij ten fragment kodu", "iloczyn wartości x i y");
        send("Pokaż to na przykładzie.", "6 × 3 = 18.");
        send("Pokaz ostatnie 2 wiersze", "6: # Koniec przykladu");
        send("Pokaz kolejne wiersze", "To już koniec odczytanego pliku.");
        send("Pokaż kolejne 50 wierszy", "do 40 wierszy");
        content = content.replace("\n","\r\n");
        send("Pokaż poprzednie wiersze", "Plik zmienił się");
        check(anchor == null);
        send("Pokaż wiersz 3", "Najpierw odczytaj");
        send("Pokaż plik mathdemo.py", "Odczyt pliku");
        ProjectContext059.Request range = ProjectContext059.request("Pokaż wiersze 1–2", anchor);
        check(ProjectContext059.run(range, anchor, "other", FORBIDDEN).answer.contains("Najpierw odczytaj"));
        for (String text : new String[]{"Pokaż wiersze 2-1", "Pokaż linie 0–12", "Pokaż wiersze 1–41", "A następne 41 wierszy?"}) {
            ProjectContext059.Request invalid = ProjectContext059.request(text, anchor);
            check(ProjectContext059.run(invalid, anchor, "proj", FORBIDDEN).answer.contains("do 40 wierszy"));
        }
        for (Object[] item : new Object[][]{{"path","../bad.py"},{"project","X"},{"first",true},{"width",41},
                {"revision","bad"},{"kind","web"},{"last",999999}}) {
            JSONObject fake = new JSONObject(anchor.toString()).put((String)item[0], item[1]);
            check(ProjectContext059.run(range, fake, "proj", FORBIDDEN).answer.contains("Najpierw odczytaj"));
        }
        StringBuilder wide = new StringBuilder();
        for (int i = 1; i <= 104; i++) {
            wide.append("# ").append(i).append(" ");
            for (int j = 0; j < 300; j++) wide.append('x');
            wide.append("\n");
        }
        content = wide.toString();
        send("Przeczytaj plik mathdemo.py", "Odczyt pliku");
        int last = anchor.getInt("last");
        check(last < 40);
        send("Pokaż kolejne wiersze", "Odczyt wierszy");
        check(anchor.getInt("first") == last+1);
        send("Pokaż poprzednie wiersze", "Odczyt wierszy");
        check(anchor.getInt("last") == last);
        send("Pokaż ostatnie 40 linii", "Odczyt wierszy");
        check(anchor.getInt("last") == 104);
        content = new String(new char[179]).replace((char)0,'x') + "🏁\n";
        String clipped = send("Pokaż plik mathdemo.py", "Pokazano początek pliku.");
        check(!clipped.contains("🏁") && !clipped.contains("\ufffd"));
        content = String.join("", java.util.Collections.nCopies(35,
                String.join("", java.util.Collections.nCopies(80, "🏁")) + "\n"));
        send("Pokaż plik mathdemo.py", "Pokazano początek pliku.");
        check(anchor.getInt("last") == 15);
        send("Pokaż kolejne wiersze", "Odczyt wierszy");
        check(anchor.getInt("first") == 16);
        send("Pokaż poprzednie wiersze", "Odczyt wierszy");
        check(anchor.getInt("last") == 15);
        content = "api_key = \"SyntheticOnly\"\nreturn a + b\n";
        check(!send("Pokaż wiersze od 1 do 2 w pliku „zażółć.py”.", "ukryto wiersz").contains("SyntheticOnly"));
        send("Który to plik?", "zażółć.py");
        send("Co robi ten kod?", "sumę wartości");
        JSONObject remote = new JSONObject().put("kind","project_read").put("scope","public_file058");
        check(ProjectContext059.request("Pokaż kolejne wiersze", remote) == null);
        check(ProjectContext059.request("Zmień drugi wiersz", anchor) == null);
        anchor = new JSONObject().put("kind","project_read").put("project","proj").put("located_path","mathdemo.py");
        send("Pokaż wiersze 1-2 w tym pliku", "return a + b");
        anchor = new JSONObject().put("kind","project_read").put("project","proj");
        send("Pokaż znaleziony plik", "Najpierw odczytaj");
        for (String[] row : new String[][]{{"a + b", "6 + 3 = 9."}, {"x - y", "6 − 3 = 3."},
                {"a / b", "6 ÷ 3 = 2."}, {"x * x", "6 × 6 = 36."}, {"x / x", "6 ÷ 6 = 1."}, {"x - x", "6 − 6 = 0."}}) {
            content = "    return " + row[0] + "\nreturn unselected * hidden\n";
            send("Pokaż wiersz 1 w pliku mathdemo.py", "Odczyt wierszy");
            String answer = send("Wytłumacz prościej", row[1]);
            check(!answer.contains("unselected") && !answer.contains("hidden") && answer.contains("Nie uruchamiałem kodu."));
        }
        for (String code : new String[]{"return side_effect() + x", "return 3 ** 0", "return x + y # komentarz",
                "return password + SECRET", "return x // y"}) {
            content = code;
            send("Pokaż plik mathdemo.py", "Odczyt pliku");
            check(!send("Nie rozumiem tego kodu", "Nie widzę tu prostego działania").contains("SECRET"));
        }
        check(ProjectContext059.request("Nie rozumiem", remote) == null);
        check(ProjectContext059.request("Nie rozumiem, a zmień kod", anchor) == null);
        send("Pokaż wiersze 5-2 w pliku other.py", "do 40 wierszy");
        check(anchor == null);
        System.out.println("PASS TestProjectContext059 checks=" + checked);
    }
}
