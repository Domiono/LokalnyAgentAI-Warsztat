package pl.localagent.ai;

import org.json.JSONObject;
import java.time.LocalDate;

public final class TestEveryday059 {
    private static JSONObject anchor;
    private static int checked;
    private static void send(String text, String expected) throws Exception {
        Dialogue059.Result turn = Dialogue059.reply(text, anchor);
        if (turn == null || !turn.answer.contains(expected)) {
            throw new AssertionError(text + " -> " + (turn == null ? "<unhandled>" : turn.answer));
        }
        anchor = turn.anchor == null ? null : new JSONObject(turn.anchor.toString());
        checked++;
    }
    private static void exact(String text, String expected) throws Exception {
        Dialogue059.Result turn = Dialogue059.reply(text, anchor);
        if (turn == null || !turn.answer.equals(expected))
            throw new AssertionError(text + " -> " + (turn == null ? "<unhandled>" : turn.answer));
        anchor = turn.anchor == null ? null : new JSONObject(turn.anchor.toString());
        checked++;
    }
    private static void skip(String text) throws Exception {
        if (Dialogue059.reply(text, anchor) != null) throw new AssertionError(text);
        checked++;
    }

    private static void clock(String text, String before, LocalDate today, String expected, String context) {
        Everyday059.Result result = Everyday059.run(text, before, today);
        if (result == null || !result.answer.contains(expected)
                || !java.util.Objects.equals(result.context, context)) {
            throw new AssertionError(text + " -> " + (result == null ? "<unhandled>" : result.answer + " / " + result.context));
        }
        checked++;
    }

    private static void deviceDate() throws Exception {
        LocalDate fixed = LocalDate.of(2028, 2, 28);
        String context = "d 2028-02-29 s 2028-02-28";
        clock("Jaką mamy dziś datę?", null, fixed, "2028-02-28 (poniedziałek)", "d 2028-02-28");
        clock("Jaki dzień będzie jutro?", null, fixed, "Jutro — 2028-02-29 (wtorek).", context);
        LocalDate next = LocalDate.of(2028, 3, 5);
        clock("Jak to policzyłeś?", context, next, "2028-02-28 + 1 dzień = 2028-02-29.", context);
        clock("A dzień później?", context, next, "2028-03-01", "d 2028-03-01 s 2028-02-29");
        clock("A jutro?", context, next, "2028-03-06", "d 2028-03-06 s 2028-03-05");
        clock("Jaki był wczoraj dzień?", null, fixed, "2028-02-27", "d 2028-02-27 s 2028-02-28");
        clock("Jaka będzie data za dwa tygodnie?", null, fixed, "2028-03-13", "d 2028-03-13 s 2028-02-28");
        clock("Jaki dzień był tydzień temu?", null, fixed, "2028-02-21", "d 2028-02-21 s 2028-02-28");
        clock("Ile dni od 27 lutego 2028 do dziś?", null, fixed, "1 dzień.", "d 2028-02-28 r 2028-02-27");
        clock("Ile dni do 2028-03-01?", null, fixed, "2 dni.", "d 2028-03-01 r 2028-02-28");
        clock("Ile dni do 2028-02-28?", null, fixed, "0 dni.", "d 2028-02-28 r 2028-02-28");
        clock("Ile dni zostało do 29 lutego?", null, fixed, "Podaj też rok", "y do 29.2");
        clock("W 2027 roku.", "y do 29.2", fixed, "Nieprawidłowa data kalendarzowa.", null);
        clock("Chodzi o 2028.", "y do 29.2", fixed, "do 2028-02-29: 1 dzień.", "d 2028-02-29 r 2028-02-28");
        clock("Ile dni minęło od 02.01?", null, fixed, "Podaj też rok", "y od 2.1");
        clock("28", "y od 2.1", fixed, "Potrzebuję pełnego roku dla daty 02.01. Wpisz cztery cyfry.", "y od 2.1");
        clock("Co mam wpisać?", "y od 2.1", fixed, "Wpisz cztery cyfry.", "y od 2.1");
        clock("Mam na myśli 2028.", "y od 2.1", fixed, "57 dni.", "d 2028-02-28 r 2028-01-02");
        clock("2028", "y od 2.1", fixed, "57 dni.", "d 2028-02-28 r 2028-01-02");
        clock("A ile dni do 20 maja?", "d 2028-05-01", fixed, "od 2028-05-01", "y do 20.5 2028-05-01");
        clock("2028", "y do 20.5 2028-05-01", LocalDate.of(2035,1,1), "19 dni.", "d 2028-05-20 r 2028-05-01");
        skip("A do 20 maja?");
        clock("Jaki był wczoraj dzień?", null, LocalDate.of(1,1,1), "poza zakresem", null);
        clock("Jaki dzień będzie jutro?", null, LocalDate.of(9999,12,31), "poza zakresem", null);
        for (String text : new String[]{"A jutro?", "A wczoraj miałem problem", "Jaka data za dni?",
                "Ile dni do wakacji?", "Jaki dzień tygodnia był jutro?", "Jaka będzie data wczoraj?", "Jaka data w pliku?"}) {
            skip(text);
        }
        for (String bad : new String[]{"od 2.1", "y do 0.1", "y do 31.4", "y od 1.13", "y 2.1", "y od 1.2 x",
                "y do 1.1 2027-02-29", "y od 1.1 2025-01-01"}) {
            if (Everyday059.run("2028", bad, fixed) != null) throw new AssertionError(bad);
            checked++;
        }
        send("Ile dni do 29 lutego?", "Podaj też rok");
        send("2028", "do 2028-02-29");
        send("Jaki mamy dzisiaj dzień?", "Według zegara urządzenia");
        send("A jutro?", "Jutro —");
        anchor = null;
    }

    private static void unitQuestions() throws Exception {
        exact("Przelicz 180 litrów na godzinę. Podaj tylko liczbę.", "Na jaką jednostkę przeliczyć 180 l/h?");
        send("Nie rozumiem.", "Podaj jednostkę docelową, np. „na l/min”.");
        send("W kilogramach.", "Nie można przeliczyć jednostek różnych wielkości. Na jaką jednostkę");
        exact("Na litry na minutę.", "3");
        exact("A 360?", "6");
        exact("Nie rozumiem wyniku.", "60 l/h = 1 l/min. 360 ÷ 60 = 6 l/min.");
        send("Przelicz kilometry na godzinę", "Jaką wartość w km/h");
        exact("90 na m/s", "90 km/h = 25 m/s.");
        exact("Przelicz 10 m na sekundę", "Na jaką jednostkę przeliczyć 10 m/s?");
        exact("Na km na godzinę", "10 m/s = 36 km/h.");
        exact("Przelicz metry na centymetry.", "Jaką wartość w m mam przeliczyć na cm?");
        send("2 kg", "To nie pasuje do wcześniejszych danych.");
        exact("2,5 metra", "2,5 m = 250 cm.");
        exact("Przelicz 180.", "Z jakiej jednostki i na jaką przeliczyć 180?");
        send("Wynik w l/min", "W jakiej jednostce jest 180?");
        exact("W litrach na godzinę", "180 l/h = 3 l/min.");
        send("Ile kilometrów to 3500?", "W jakiej jednostce jest 3500?");
        exact("W metrach", "3500 m = 3,5 km.");
        exact("Przelicz na hektary", "Co mam przeliczyć na ha?");
        exact("20000 metrów kwadratowych", "20000 m² = 2 ha.");
        for (String text : new String[]{"Przelicz 180 litrów na godzinę", "Ile to 180 litrów na godzinę?",
                "Zamień 180 litrów na godzinę", "180 litrów na godzinę", "Przelicz 180 l/h na"}) {
            send(text, "Na jaką jednostkę przeliczyć 180 l/h?");
        }
        for (String text : new String[]{"W Wikipedii?", "Na GitHubie", "Na litry na minutę i zapisz", "Zmień to w pliku",
                "W metrach, uruchom", "2 albo 4", "https://example.invalid/", "Cofnij"}) skip(text);
        exact("Tylko liczbę", "Na jaką jednostkę przeliczyć 180 l/h?");
        exact("Na l/min", "3");
        exact("Przelicz w cm", "Co mam przeliczyć na cm?");
        exact("1 metr", "1 m = 100 cm.");
        exact("Przelicz metry na kilogramy", "Nie można przeliczyć jednostek różnych wielkości.");
        skip("Na litry na minutę.");
        skip("Nie rozumiem.");
        for (String forged : new String[]{"c n ? ? ?", "c x 2 m ?", "c u ? kg h", "c u 180 m cm", "c n ? ? USD",
                "c n 1.2.3 ? l", "c u ? m cm execute", "c n 180 l/h ? extra"}) {
            if (Everyday059.run("1,5", forged) != null) throw new AssertionError(forged);
            checked++;
        }
    }

    public static void main(String[] args) throws Exception {
        deviceDate();
        unitQuestions();
        skip("Tylko liczbę.");
        skip("Jak to policzyłeś?");
        exact("Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.", "3");
        exact("Pokaż obliczenia.", "60 l/h = 1 l/min. 180 ÷ 60 = 3 l/min.");
        exact("A 360?", "6");
        exact("Pokaż wzór.", "60 l/h = 1 l/min. 360 ÷ 60 = 6 l/min.");
        exact("A w m³/h?", "0,36");
        exact("Skąd taki wynik?", "1000 l/h = 1 m³/h. 360 ÷ 1000 = 0,36 m³/h.");
        exact("A z jednostką?", "360 l/h = 0,36 m³/h.");
        exact("Tylko liczbę.", "0,36");
        exact("A dla 3?", "0,003");
        exact("1 bar na Pa", "1 bar = 100000 Pa.");
        exact("Przelicz 1 kg na h. Podaj tylko liczbę.", "Nie można przeliczyć jednostek różnych wielkości.");
        skip("A 360?");
        send("Przelicz 3 l/min na USD, tylko liczba.", "Nie rozpoznaję jednostek");
        exact("Przelicz 1 l/min na m³/h, tylko liczba.", "0,06");
        exact("Przelicz 1 l/h na l/min, tylko liczba.", "0,016666667");
        exact("Podaj tylko liczbę: 400 litrów/h na l/min", "6,666666667");
        exact("Przelicz 720 l na godzinę na l na minutę. Odpowiedz samą liczbą.", "12");
        exact("Przelicz 0 m na km, podaj tylko liczbę.", "0");
        exact("Przelicz -5,25 m na cm, sama liczba.", "-525");
        send("Przelicz -1 K na °C. Podaj tylko liczbę.", "zera absolutnego");
        send("Przelicz 0,001 mW na MW. Podaj tylko liczbę.", "Wynik po zaokrągleniu");
        skip("A 600?");
        skip("A tydzień później?");
        send("Bob, ile litrow na minute ma 300 l/h?", "300 l/h = 5 l/min.");
        exact("A jak to policzyłeś?", "60 l/h = 1 l/min. 300 ÷ 60 = 5 l/min.");
        send("A w metrach szesciennych na godzine?", "300 l/h = 0,3 m³/h.");
        send("A 600?", "600 l/h = 0,6 m³/h.");
        send("Jaki dzien tygodnia wypada 29 lutego 2028?", "2028-02-29 to wtorek.");
        send("Skąd ten wynik?", "9920 = 1417 × 7 + 1. Wynik to wtorek.");
        send("A tydzien pozniej?", "2028-03-07 (wtorek)");
        exact("Rozpisz krok po kroku.", "2028-02-29 + 7 dni = 2028-03-07.");
        send("A 2 tygodnie wcześniej?", "2028-02-22 (wtorek)");
        send("A dzień wcześniej?", "1 dzień przed 2028-02-22: 2028-02-21 (poniedziałek)");
        send("A ile dni do 1 marca 2028?", "9 dni");
        send("Wyjaśnij wynik.", "Nie doliczam dnia początkowego. Uwzględniłem 29 lutego.");
        send("A 29 lutego 2027?", "Nieprawidłowa data");
        skip("A dzień wcześniej?");
        send("1 dzień przed 0001-01-01", "poza zakresem");
        send("1 dzień po 9999-12-31", "poza zakresem");
        send("Hej Bob, czy mógłbyś mi przeliczyć 10 kilometrów na metry?", "10 km = 10000 m.");
        send("A w centymetrach?", "10 km = 1000000 cm.");
        send("A dla 1,5?", "1,5 km = 150000 cm.");
        send("A 4 metry?", "4 m = 400 cm.");
        send("A w kilogramach?", "różnych wielkości");
        skip("A 5?");
        send("Ile to 32 stopnie Fahrenheita w stopniach Celsjusza?", "32 °F = 0 °C.");
        send("2,5 litra na minutę to ile litrów na godzinę?", "2,5 l/min = 150 l/h.");
        send("Przelicz 1 mW na MW", "1 mW = 0,000000001 MW.");
        send("Przelicz 1 megawat na miliwaty", "1 MW = 1000000000 mW.");
        send("1 megapaskal na milipaskale", "1 MPa = 1000000000 mPa.");
        send("1 mPa na MPa", "1 mPa = 0,000000001 MPa.");
        send("Bob, czy możesz mi pokazać obliczenia?", "1000000000 mPa = 1 MPa.");
        send("32 stopnie Fahrenheita na stopnie Celsjusza", "0 °C");
        send("Pokaż obliczenia", "(32 − 32) × 5 ÷ 9 = 0 °C.");
        send("32 °F na K", "273,15 K");
        send("Pokaż obliczenia", "(32 − 32) × 5 ÷ 9 + 273,15 = 273,15 K.");
        send("20 °C na °F", "68 °F");
        send("Pokaż obliczenia", "20 × 9 ÷ 5 + 32 = 68 °F.");
        send("20 °C na K", "293,15 K");
        send("Pokaż obliczenia", "20 + 273,15 = 293,15 K.");
        send("273,15 K na °C", "0 °C");
        send("Pokaż obliczenia", "273,15 − 273,15 = 0 °C.");
        send("273,15 K na °F", "32 °F");
        send("Pokaż obliczenia", "(273,15 − 273,15) × 9 ÷ 5 + 32 = 32 °F.");
        send("1 km/h na m/s", "0,277777778 m/s");
        send("Jak to obliczyłeś?", "18 km/h = 5 m/s. 1 × 5 ÷ 18 ≈ 0,277777778 m/s");
        send("Ile dni od 2028-01-01 do 2028-01-02?", "1 dzień.");
        exact("Wyjaśnij wynik", "2028-01-02 − 2028-01-01 = 1 dzień. Nie doliczam dnia początkowego.");
        skip("Wyjaśnij wynik wyszukiwania");
        skip("Pokaż wzór w pliku");
        skip("Nie pokazuj obliczeń");
        skip("Skąd ten wynik? Zapisz go do pliku");
        skip("Jak to policzyłeś w Pythonie?");
        skip("1 ML na l");
        skip("2 m na cm, usuń plik");
        skip("Przelicz 1 USD na PLN");
        skip("A w Wikipedii?");
        skip("A w Crossref?");
        skip("Popraw kod obliczania dni");
        skip("A 2?\nUsuń to");
        anchor = new JSONObject().put("kind", "web").put("context", "u 1 kg g");
        skip("A 3?");
        skip("Pokaż obliczenia");
        anchor = new JSONObject().put("kind", "everyday059").put("context", "u 1 kg g extra");
        skip("A 3?");
        for (String invalid : new String[]{"n -1 k °c", "u 1 kg m", "d 2025-01-01 s 2025-02-29",
                "d 9999-12-31 s 0001-01-01", "d 2028-02-29 x 2028-02-01"}) {
            anchor.put("context", invalid);
            skip("Wyjaśnij wynik");
        }
        anchor.put("context", "d 2025-02-29");
        skip("A tydzień później?");
        anchor.put("context", new JSONObject());
        skip("A 3?");
        System.out.println("PASS TestEveryday059 cases=" + checked);
    }
}
