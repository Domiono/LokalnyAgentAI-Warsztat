package pl.localagent.ai;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.time.DateTimeException;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Polish questions and follow-ups for two read-only local tools. Never replays chat text. */
final class Everyday059 {
    static final class Result {
        final String answer;
        final String context;
        Result(String answer, String context) {
            this.answer = answer;
            this.context = context;
        }
    }

    private static final Pattern POLITE = Pattern.compile(
        "^(?:(?:hej|czesc|witaj|dzien dobry)[ ,]+)?(?:bob(?:ie)?[ ,]+)?"
        + "(?:(?:prosze|poprosze)[ ,]+)?"
        + "(?:(?:czy )?(?:mozesz|moglbys|moglabys|dasz rade) (?:mi )?)?"
        + "(?:(?:powiedz|powiedziec|sprawdz|sprawdzic|oblicz|obliczyc)(?:[ ,]+mi)?[ ,]+)?"
    );

    static String phrase(String text) {
        if (text == null || text.isEmpty() || text.length() > 240) return "";
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) < 32 || text.charAt(i) == 127) return "";
        }
        // Distinguish milli and mega before case folding, just as in Units058.
        String raw = text.replaceAll("(?<![A-Za-z])mPa(?![A-Za-z])", "millipa")
                         .replaceAll("(?<![A-Za-z])mW(?![A-Za-z])", "milliw")
                         .replaceAll("(?<![A-Za-z])ML(?![A-Za-z])", "_ml_");
        String s = NaturalChat.fold(raw).replaceAll(" +", " ").replaceFirst("[ .!?]+$", "");
        return POLITE.matcher(s).replaceFirst("").replaceFirst("[, ]+prosze$", "");
    }

    private static final Map<String, String> UNITS = new HashMap<>();
    private static void aliases(String symbol, String... names) {
        for (String name : names) UNITS.put(name, symbol);
    }
    static {
        for (Map<String, String> group : Units058.GROUPS) {
            for (String symbol : group.keySet()) UNITS.put(symbol, symbol);
        }
        String[][] endings = {
            {"metr","kwadratowy","szescienny"}, {"metry","kwadratowe","szescienne"},
            {"metrow","kwadratowych","szesciennych"}, {"metrach","kwadratowych","szesciennych"},
            {"metra","kwadratowego","szesciennego"}
        };
        for (String[] row : new String[][]{{"mm","mili"}, {"cm","centy"}, {"m",""}, {"km","kilo"}}) {
            String symbol = row[0];
            for (String[] forms : endings) {
                String word = row[1] + forms[0];
                aliases(symbol, word);
                aliases(symbol + "2", word + " " + forms[1]);
                if (symbol.equals("m") || symbol.equals("cm")) aliases(symbol + "3", word + " " + forms[2]);
                if (symbol.equals("km")) aliases("km/h", word + " na godzine");
                if (symbol.equals("m")) {
                    aliases("m/s", word + " na sekunde");
                    aliases("m3/h", word + " " + forms[2] + " na godzine");
                }
            }
        }
        String[][] bases = {
            {"g","gram"}, {"kg","kilogram"}, {"mg","miligram"}, {"l","litr"},
            {"ml","mililitr"}, {"bar","bar"}, {"W","wat"}, {"kW","kilowat"},
            {"MW","megawat"}, {"mW","miliwat"}, {"Pa","paskal"}, {"kPa","kilopaskal"},
            {"MPa","megapaskal"}, {"mPa","milipaskal"}, {"ha","hektar"}
        };
        for (String[] row : bases) {
            for (String ending : new String[]{"", "y", "a", "ow", "ach"}) {
                String word = row[1] + (ending.equals("y") && row[1].endsWith("paskal") ? "e" : ending);
                aliases(row[0], word);
                if (row[0].equals("l")) {
                    aliases("l/min", word + " na minute", word + "/minute", word + "/min");
                    aliases("l/h", word + " na godzine", word + "/godzine", word + "/h");
                }
            }
        }
        aliases("l/h", "l na godzine", "l/godz", "l/godzine");
        aliases("l/min", "l na minute", "l/minute");
        aliases("m3/h", "m3 na godzine", "m3/godz");
        aliases("h", "godzina", "godzine", "godziny", "godzin", "godzinach", "godz");
        aliases("min", "minuta", "minute", "minuty", "minut", "minutach");
        aliases("s", "sekunda", "sekunde", "sekundy", "sekund", "sekundach", "sek");
        aliases("d", "dzien", "dni", "dnia", "dniach", "doba", "doby", "dob", "dobach");
        aliases("t", "tona", "tone", "tony", "ton", "tonach");
        for (String suffix : new String[]{"stopien", "stopnie", "stopni", "stopnia", "stopniach"}) {
            aliases("°C", suffix + " celsjusza", suffix + " c");
            aliases("°F", suffix + " fahrenheita", suffix + " f");
        }
        aliases("K", "kelwin", "kelwiny", "kelwinow", "kelwinach");
    }

    private static final String NUMBER = "-?[0-9]{1,9}(?:[.,][0-9]{1,6})?";
    private static final Pattern QUANTITY = Pattern.compile("(" + NUMBER + ") ?([a-z°][a-z0-9°/ ]{0,47})");
    private static final Pattern CONVERT = Pattern.compile(
        "(?:(?:przelicz|przeliczyc|zamien|zamienic|ile to|ile to jest|ile to bedzie|ile wynosi) (?:mi )?)?("
        + NUMBER + " ?[a-z°][a-z0-9°/ ]{0,105})"
    );
    private static final Pattern TARGET_FIRST = Pattern.compile(
        "ile ([a-z°][a-z0-9°/ ]{0,47}) (?:to|ma|maja|jest w|bedzie w|wynosi) (.*)"
    );
    private static final Pattern SEPARATOR = Pattern.compile(" (?:to ile|ile to|to bedzie ile|to jest ile|na|w)(?= )");
    private static final Pattern CHANGE_UNIT = Pattern.compile(
        "(?:a |to |a teraz |teraz )?(?:ile to |ile to bedzie |ile to jest )?(?:w|na) (.+)"
    );
    private static final Pattern CHANGE_AMOUNT = Pattern.compile("(?:a dla|a teraz|a gdyby bylo|a) (.+)");

    private static String[] quantityTo(String text, String target) {
        Matcher m = QUANTITY.matcher(text);
        if (!m.matches() || target == null || !UNITS.containsKey(m.group(2))) return null;
        return new String[]{m.group(1), UNITS.get(m.group(2)), target};
    }

    private static String[] conversion(String s, String[] previous) {
        Matcher m = TARGET_FIRST.matcher(s);
        if (m.matches()) {
            String[] q = quantityTo(m.group(2), UNITS.get(m.group(1)));
            if (q != null) return q;
        }
        m = CONVERT.matcher(s);
        if (m.matches()) {
            String body = m.group(1);
            Matcher sep = SEPARATOR.matcher(body);
            // "litrów na minutę na litry na godzinę" contains 3 "na".
            while (sep.find()) {
                String[] q = quantityTo(body.substring(0, sep.start()), UNITS.get(body.substring(sep.end()+1)));
                if (q != null) return q;
            }
        }
        if (previous == null || previous[0].equals("d")) return null;
        m = CHANGE_UNIT.matcher(s);
        if (m.matches() && UNITS.containsKey(m.group(1))) {
            return new String[]{previous[1], previous[2], UNITS.get(m.group(1))};
        }
        m = CHANGE_AMOUNT.matcher(s);
        if (!m.matches()) return null;
        if (m.group(1).matches(NUMBER)) return new String[]{m.group(1), previous[2], previous[3]};
        return quantityTo(m.group(1), previous[3]);
    }

    private static final List<String> MONTHS = Arrays.asList(
        "stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca",
        "lipca", "sierpnia", "wrzesnia", "pazdziernika", "listopada", "grudnia"
    );
    private static final Pattern NAMED = Pattern.compile("(?<![a-z0-9])([0-9]{1,2}) ("
        + String.join("|", MONTHS) + ") ([0-9]{4})(?: roku| r)?(?![a-z0-9])");
    private static final String DATE = "([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}\\.[0-9]{1,2}\\.[0-9]{4})";
    private static final Pattern DAY = Pattern.compile(
        "(?:(?:w )?(?:jaki|ktory) (?:to )?dzien(?: tygodnia)?(?: przypada| wypada| bedzie| byl)?|co to za dzien(?: tygodnia)?) " + DATE);
    private static final Pattern RANGE = Pattern.compile(
        "(?:ile (?:jest |minie |uplynie )?dni (?:od|miedzy|jest od|jest miedzy)|liczbe dni od) "
        + DATE + " (?:do|a|i) " + DATE);
    private static final Pattern AFTER = Pattern.compile(
        "(?:jaka (?:bedzie )?data |jaki (?:bedzie )?dzien )?([0-9]{1,6}) (dni|dzien|tygodni|tygodnie|tydzien) (po|przed) " + DATE);
    private static final Pattern SHIFT = Pattern.compile(
        "(?:a )?(?:co bedzie |jaka data |jaki dzien )?(?:([0-9]{1,6}) )?(dni|dzien|tygodni|tygodnie|tydzien) (pozniej|wczesniej)");
    private static final Pattern OTHER_DAY = Pattern.compile("a " + DATE);
    private static final Pattern UNTIL = Pattern.compile("a (?:ile dni )?do " + DATE);

    private static String numericDates(String s) {
        Matcher m = NAMED.matcher(s);
        StringBuffer out = new StringBuffer();
        while (m.find()) {
            String month = String.valueOf(MONTHS.indexOf(m.group(2)) + 1);
            String day = m.group(1);
            m.appendReplacement(out, m.group(3) + "-" + (month.length() < 2 ? "0" : "")
                    + month + "-" + (day.length() < 2 ? "0" : "") + day);
        }
        m.appendTail(out);
        return out.toString();
    }

    private static Result calendar(String s, String[] previous) {
        if (!s.contains("dzien") && !s.contains("dni") && !s.contains("data")
                && !s.contains("tyg") && !s.contains("a ")) return null;
        s = numericDates(s);
        String d = previous != null && previous[0].equals("d") ? previous[1] : null;
        Matcher day = DAY.matcher(s), dates = RANGE.matcher(s), until = UNTIL.matcher(s);
        Matcher offset = AFTER.matcher(s), shift = SHIFT.matcher(s), other = OTHER_DAY.matcher(s);
        boolean relative = false;
        String evidence = "";
        try {
            LocalDate when;
            String command;
            if (day.matches() || (d != null && other.matches())) {
                when = Calendar058.parse(day.matches() ? day.group(1) : other.group(1));
                command = "Jaki dzień tygodnia " + when;
            } else if (dates.matches() || (d != null && until.matches())) {
                LocalDate start = Calendar058.parse(dates.matches() ? dates.group(1) : d);
                when = Calendar058.parse(dates.matches() ? dates.group(2) : until.group(1));
                command = "Ile dni od " + start + " do " + when;
                evidence = " r " + start;
            } else if (offset.matches() || (d != null && shift.matches())) {
                relative = true;
                boolean anchored = offset.matches();
                Matcher rel = anchored ? offset : shift;
                if (rel.group(1) == null && !rel.group(2).equals("dzien") && !rel.group(2).equals("tydzien")) return null;
                long n = rel.group(1) == null ? 1 : Long.parseLong(rel.group(1));
                if (rel.group(2).startsWith("ty")) n *= 7;
                if (n > 999999) throw new DateTimeException("range");
                LocalDate start = Calendar058.parse(anchored ? offset.group(4) : d);
                boolean after = rel.group(3).equals("po") || rel.group(3).equals("pozniej");
                when = start.plusDays(after ? n : -n);
                if (when.getYear() < 1 || when.getYear() > 9999) throw new DateTimeException("range");
                command = "Jaka data " + n + " dni " + (after ? "po" : "przed") + " " + start;
                evidence = " s " + start;
            } else return null;
            String answer = Calendar058.run(command);
            if (answer.startsWith("1 dni ")) answer = "1 dzień " + answer.substring(6);
            answer = answer.replace(": 1 dni.", ": 1 dzień.").replace(": -1 dni.", ": -1 dzień.");
            return new Result(answer, "d " + when + evidence);
        } catch (DateTimeException e) {
            return new Result(relative ? "Nieprawidłowa data lub wynik poza zakresem kalendarza."
                    : "Nieprawidłowa data kalendarzowa.", null);
        }
    }

    private static String[] previous(String context) {
        if (context == null || context.length() > 64) return null;
        String[] parts = context.split(" ", -1);
        if ((parts.length == 2 || parts.length == 4) && parts[0].equals("d") && parts[1].matches(DATE)) {
            try {
                LocalDate end = Calendar058.parse(parts[1]);
                if (parts.length == 4) {
                    if (!parts[2].matches("[rs]") || !parts[3].matches(DATE)) return null;
                    LocalDate start = Calendar058.parse(parts[3]);
                    if (parts[2].equals("s") && Math.abs(ChronoUnit.DAYS.between(start, end)) > 999999) return null;
                }
                return parts;
            }
            catch (DateTimeException e) { return null; }
        }
        if (parts.length == 4 && (parts[0].equals("u") || parts[0].equals("n")) && parts[1].matches(NUMBER)
                && UNITS.containsValue(parts[2]) && UNITS.containsValue(parts[3])) return parts;
        return null;
    }

    private static final String NUMERIC =
            "(?:(?:podaj|pokaz|napisz) )?(?:(?:tylko|wylacznie) (?:liczbe|liczba)"
            + "|sama liczbe|sama liczba|wynik bez jednostki)|odpowiedz (?:tylko |sama )?liczba";
    private static final Pattern NUMBER_SUFFIX = Pattern.compile("(?:[.,!?;:] *| +)(?:" + NUMERIC + ")$");
    private static final Pattern NUMBER_PREFIX = Pattern.compile("^(?:" + NUMERIC + ")[:,] +");
    private static final Pattern NUMBER_ALONE = Pattern.compile("(?:a |teraz |a teraz )?(?:" + NUMERIC + ")");
    private static final Pattern FULL_ALONE = Pattern.compile(
            "(?:a |teraz |a teraz )?(?:z jednostka|z jednostkami|pokaz pelne przeliczenie|pokaz cale przeliczenie)");
    private static final Pattern ONLY_VALUE = Pattern.compile(
            ".+ = (-?[0-9]+(?:,[0-9]+)?) [^ ]+(?: \\(zaokrąglono .+\\))?\\.");

    private static Result formatted(String answer, boolean numeric, String[] q) {
        Matcher value = ONLY_VALUE.matcher(answer);
        // Extract numbers only from successful deterministic conversions. An
        // invalid temperature or incompatible dimension must retain its error.
        if (!value.matches()) return new Result(answer, null);
        if (numeric && value.group(1).equals("0") && answer.contains("zaokrąglono"))
            return new Result("Wynik po zaokrągleniu byłby zerem. Wybierz mniejszą jednostkę.", null);
        return new Result(numeric ? value.group(1) : answer, (numeric ? "n " : "u ") + String.join(" ", q));
    }

    private static final Pattern EXPLAIN = Pattern.compile(
        "(?:a )?(?:jak (?:to )?(?:licz|policz|oblicz|przelicz|wylicz)(?:yles|ylas)|"
        + "skad (?:ten |taki )?wynik|(?:pokaz|pokazac|wyjasnij|wyjasnic|rozpisz|rozpisac) (?:mi )?(?:te |ten )?"
        + "(?:obliczenia|wyliczenia|rachunek|wzor|wynik)|rozpisz (?:to )?krok po kroku)");

    // Recompute from the checked tuple. Never parse operands from a previous
    // chat answer. The calculator supplies the labels, rounding and result.
    private static String explainUnits(String[] prev) {
        String result = Units058.run("Przelicz " + prev[1] + " " + prev[2] + " na " + prev[3]);
        if (result == null || !ONLY_VALUE.matcher(result).matches()) return null;
        String[] parts = result.split(" = ");
        String[] left = parts[0].split(" ");
        String x = left[0], a = left[1], right = parts[1];
        String b = right.split(" ")[1].replace(".", "");
        if (a.equals(b)) return "Jednostka się nie zmienia. " + result;
        String compare = right.contains("zaokrąglono") ? " ≈ " : " = ";
        if (a.equals("°C") || a.equals("°F") || a.equals("K")) {
            String operation;
            if (a.equals("°C")) operation = x + (b.equals("°F") ? " × 9 ÷ 5 + 32" : " + 273,15");
            else if (a.equals("°F")) operation = "(" + x + " − 32) × 5 ÷ 9" + (b.equals("K") ? " + 273,15" : "");
            else operation = b.equals("°C") ? x + " − 273,15" : "(" + x + " − 273,15) × 9 ÷ 5 + 32";
            return "Przeliczenie z " + a + " na " + b + ". " + operation + compare + right;
        }
        String key = phrase(a), target = phrase(b);
        for (Map<String, String> group : Units058.GROUPS) {
            if (!group.containsKey(key) || !group.containsKey(target)) continue;
            BigDecimal[] af = Units058.factor(group.get(key)), bf = Units058.factor(group.get(target));
            BigDecimal num = af[0].multiply(bf[1]), den = af[1].multiply(bf[0]);
            int scale = Math.max(num.scale(), den.scale());
            BigInteger n = num.movePointRight(scale).toBigIntegerExact();
            BigInteger d = den.movePointRight(scale).toBigIntegerExact();
            BigInteger common = n.gcd(d);
            n = n.divide(common);
            d = d.divide(common);
            if (n.equals(d)) return "Obie jednostki mają tę samą wartość. " + result;
            String relation = d + " " + a + " = " + n + " " + b + ". ";
            String operation = x + (n.equals(BigInteger.ONE) ? "" : " × " + n)
                    + (d.equals(BigInteger.ONE) ? "" : " ÷ " + d);
            return relation + operation + compare + right;
        }
        return null;
    }

    private static String dayText(long n) {
        return n + (Math.abs(n) == 1 ? " dzień" : " dni");
    }

    // Count Gregorian leap days up to and including this date.
    private static int leaps(LocalDate date) {
        int year = date.getYear() - (date.getMonthValue() < 3 && !leapDay(date) ? 1 : 0);
        return year / 4 - year / 100 + year / 400;
    }

    private static boolean leapDay(LocalDate date) {
        return date.getMonthValue() == 2 && date.getDayOfMonth() == 29;
    }

    private static String explainDate(String[] prev) {
        LocalDate end = Calendar058.parse(prev[1]);
        if (prev.length == 2) {
            long delta = ChronoUnit.DAYS.between(LocalDate.of(2001, 1, 1), end);
            if (delta == 0) return "2001-01-01 to poniedziałek. To moja data odniesienia w kalendarzu gregoriańskim.";
            long n = Math.abs(delta);
            String direction = delta >= 0 ? "później" : "wcześniej";
            String weekday = Calendar058.DAYS[end.getDayOfWeek().getValue() - 1];
            return "2001-01-01 to poniedziałek. Data " + end + " wypada " + dayText(n) + " " + direction + ". "
                    + n + " = " + n/7 + " × 7 + " + n%7 + ". Wynik to " + weekday + ".";
        }
        LocalDate start = Calendar058.parse(prev[3]);
        long delta = ChronoUnit.DAYS.between(start, end);
        String answer = prev[2].equals("r")
                ? end + " − " + start + " = " + dayText(delta) + ". Nie doliczam dnia początkowego."
                : start + (delta >= 0 ? " + " : " − ") + dayText(Math.abs(delta)) + " = " + end + ".";
        LocalDate early = delta >= 0 ? start : end, late = delta >= 0 ? end : start;
        if (leaps(late) - leaps(early) > (leapDay(late) ? 1 : 0)) answer += " Uwzględniłem 29 lutego.";
        return answer;
    }

    static Result run(String text, String context) {
        String s = phrase(text);
        if (s.isEmpty()) return null;
        String[] prev = previous(context);
        if (prev != null && EXPLAIN.matcher(s).matches()) {
            String answer = prev[0].equals("d") ? explainDate(prev) : explainUnits(prev);
            return answer == null ? null : new Result(answer, context);
        }
        String request = NUMBER_PREFIX.matcher(NUMBER_SUFFIX.matcher(s).replaceFirst("")).replaceFirst("");
        boolean explicit = !request.equals(s);
        boolean previousUnits = prev != null && !prev[0].equals("d");
        boolean numeric;
        String[] q;
        if (previousUnits && (NUMBER_ALONE.matcher(s).matches() || FULL_ALONE.matcher(s).matches())) {
            q = new String[]{prev[1], prev[2], prev[3]};
            numeric = NUMBER_ALONE.matcher(s).matches();
        } else {
            q = conversion(request, prev);
            numeric = explicit || (previousUnits && prev[0].equals("n") && conversion(request, null) == null);
        }
        if (q != null) {
            String input = q[0] + " " + q[1] + " na " + q[2];
            String answer = Units058.run("Przelicz " + input);
            if (answer != null) return formatted(answer, numeric, q);
        }
        if (explicit && (request.startsWith("przelicz ") || request.startsWith("przeliczyc "))
                && request.matches(".*[0-9].*"))
            return new Result("Nie rozpoznaję jednostek. Podaj np. „Przelicz 180 l/h na l/min”.", null);
        return calendar(s, prev);
    }
}
