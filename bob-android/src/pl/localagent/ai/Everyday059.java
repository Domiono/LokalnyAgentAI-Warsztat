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
        String s = NaturalChat.fold(raw).replaceAll(" +", " ").replaceFirst("(?<![ .!?])[ .!?]+$", "");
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
        aliases("km/h", "km na godzine", "km/godz", "km/godzine");
        aliases("m/s", "m na sekunde", "m/sek", "m/sekunde");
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
    private static final String WHEN = "(przedwczoraj|wczoraj|dzis(?:iaj)?|jutro|pojutrze)";
    private static final String ASK = "(?:(?:jaki|ktory) (?:(?:jest|byl|bedzie|mamy) )?dzien(?: tygodnia)?|"
            + "jaka (?:(?:jest|byla|bedzie) )?data|jaka mamy date)(?: jest| bedzie| byl| byla| mamy)? ";
    private static final Pattern POINT = Pattern.compile(ASK + WHEN);
    private static final Pattern MIDDLE = Pattern.compile(
            "(?:jaki|ktory|jaka) (?:(?:jest|mamy|bedzie|byl|byla) )?" + WHEN
            + "(?: jest| mamy| bedzie| byl| byla)? (?:dzien(?: tygodnia)?|data|date)");
    private static final Pattern A_POINT = Pattern.compile("a " + WHEN);
    private static final Pattern TODAY = Pattern.compile(
            "(?:(?:ktory|jaka dat[ae]|jaki dzien(?: tygodnia)?) (?:jest |mamy )?dzis(?:iaj)?(?: jest| mamy)?|"
            + "jaka mamy date|jaki mamy dzien(?: tygodnia)?)");
    private static final List<String> SMALL = Arrays.asList(
            "zero jeden dwa trzy cztery piec szesc siedem osiem dziewiec dziesiec jedenascie dwanascie".split(" "));
    private static final String PERIOD = "(?:([0-9]{1,6}|" + String.join("|", SMALL)
            + ") )?(dni|dzien|tygodni|tygodnie|tydzien)";
    private static final Pattern IN = Pattern.compile(ASK + "za " + PERIOD);
    private static final Pattern AGO = Pattern.compile(ASK + PERIOD + " temu");
    private static final String TO = "ile dni (?:od dzis(?:iaj)? )?(?:zostalo |pozostalo )?do ";
    private static final String FROM = "ile dni (?:minelo |uplynelo )?od ";
    private static final Pattern TO_DATE = Pattern.compile(TO + DATE);
    private static final Pattern SINCE = Pattern.compile(FROM + DATE + "(?: do dzis(?:iaj)?)?");
    private static final Pattern YEAR = Pattern.compile("(?:(" + TO + "|a (?:ile dni )?do )|" + FROM + ")([0-9]{1,2})(?: ("
            + String.join("|", MONTHS) + ")|\\.([0-9]{1,2}))");
    private static final Pattern PENDING_YEAR = Pattern.compile(
            "y (do|od) ([0-9]{1,2}\\.[0-9]{1,2})(?: ([0-9]{4}-[0-9]{2}-[0-9]{2}))?");
    private static final Pattern SUPPLY_YEAR = Pattern.compile("(?:w |w roku |rok |chodzi o |mam na mysli )?([0-9]{4})(?: roku| r)?");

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

    private static Result calendarResult(String command, LocalDate when, String evidence) {
        String answer = Calendar058.run(command);
        if (answer.startsWith("1 dni ")) answer = "1 dzień " + answer.substring(6);
        answer = answer.replace(": 1 dni.", ": 1 dzień.").replace(": -1 dni.", ": -1 dzień.");
        return new Result(answer, "d " + when + evidence);
    }

    // Read the device date once, only for an unambiguous date question.
    private static Result clock(String s, String anchorDate, LocalDate today) {
        Matcher until = TO_DATE.matcher(s), since = SINCE.matcher(s);
        Matcher missing = YEAR.matcher(s);
        if (missing.matches()) {
            boolean relative = s.startsWith("a ");
            if (relative && anchorDate == null) return null;
            int month = missing.group(3) != null ? MONTHS.indexOf(missing.group(3)) + 1 : Integer.parseInt(missing.group(4));
            int day = Integer.parseInt(missing.group(2));
            try {
                LocalDate.of(2000, month, day); // allow 29 February, reject impossible dates
            } catch (DateTimeException error) {
                return new Result("Nieprawidłowa data kalendarzowa.", null);
            }
            String direction = missing.group(1) == null ? "od" : "do";
            String context = "y " + direction + " " + day + "." + month;
            if (relative) {
                LocalDate start = Calendar058.parse(anchorDate);
                return new Result("Podaj też rok, żebym mógł policzyć dni od " + start + ".", context + " " + start);
            }
            return new Result("Podaj też rok, żebym mógł obliczyć różnicę dat.", context);
        }
        Matcher point = POINT.matcher(s);
        if (!point.matches()) point = MIDDLE.matcher(s);
        if (!point.matches() && anchorDate != null) point = A_POINT.matcher(s);
        Matcher future = IN.matcher(s), past = AGO.matcher(s);
        boolean range = until.matches() || since.matches();
        if (!range && !point.matches() && !future.matches() && !past.matches() && !TODAY.matcher(s).matches()) return null;
        try {
            LocalDate current = today == null ? LocalDate.now() : today;
            String source = "Według zegara urządzenia dziś jest ";
            if (range) {
                LocalDate start = until.matches() ? current : Calendar058.parse(since.group(1));
                LocalDate end = since.matches() ? current : Calendar058.parse(until.group(1));
                Result result = calendarResult("Ile dni od " + start + " do " + end, end, " r " + start);
                return new Result(source + current + ". " + result.answer, result.context);
            }
            long days;
            String label;
            if (future.matches() || past.matches()) {
                Matcher period = future.matches() ? future : past;
                String raw = period.group(1), unit = period.group(2);
                if (raw == null && !unit.equals("dzien") && !unit.equals("tydzien")) return null;
                days = raw == null ? 1 : SMALL.contains(raw) ? SMALL.indexOf(raw) : Long.parseLong(raw);
                if (unit.startsWith("ty")) days *= 7;
                if (days > 999999) throw new DateTimeException("range");
                label = future.matches() ? "Za " + dayText(days) : dayText(days) + " temu";
                if (past.matches()) days = -days;
            } else {
                String raw = point.matches() ? point.group(1) : "";
                switch (raw) {
                    case "przedwczoraj": days = -2; break;
                    case "wczoraj": days = -1; break;
                    case "jutro": days = 1; break;
                    case "pojutrze": days = 2; break;
                    default: days = 0;
                }
                label = raw.isEmpty() ? "" : Character.toUpperCase(raw.charAt(0)) + raw.substring(1);
            }
            if ((days > 0 && (s.contains(" byl ") || s.contains(" byla "))) || (days < 0 && s.contains(" bedzie "))) return null;
            LocalDate when = current.plusDays(days);
            if (when.getYear() < 1 || when.getYear() > 9999) throw new DateTimeException("range");
            String display = when + " (" + Calendar058.DAYS[when.getDayOfWeek().getValue() - 1] + ").";
            if (days == 0) return new Result(source + display, "d " + current);
            return new Result(label + " — " + display + " " + source + current + ".", "d " + when + " s " + current);
        } catch (DateTimeException error) {
            return new Result(range ? "Nieprawidłowa data kalendarzowa."
                    : "Nieprawidłowa data lub wynik poza zakresem kalendarza.", null);
        }
    }

    private static Result calendar(String s, String[] previous, LocalDate today) {
        if (!s.contains("dzien") && !s.contains("dni") && !s.contains("data")
                && !s.contains("tyg") && !s.contains("a ") && !s.contains("dzis")
                && !s.contains("jutro") && !s.contains("wczoraj")) return null;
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
            } else return clock(s, d, today);
            return calendarResult(command, when, evidence);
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
    private static final Pattern UNCLEAR = Pattern.compile(
            "(?:nie rozumiem(?: wyniku| tego| obliczen)?|wyjasnij (?:to )?prosciej|wytlumacz (?:to )?prosciej)");

    // A clarification remembers only validated operands, never text to replay.
    // The question mark is a missing field, not a guessed value or unit.
    private static final class UnitQuestion {
        private static final Pattern PARTIAL = Pattern.compile("(?:przelicz|przeliczyc) (?:mi )?(.{1,110})");
        private static final Pattern PAIR = Pattern.compile(" (?:na|w)(?= )");
        private static final Pattern FILL = Pattern.compile("^(?:chodzi o|mam na mysli|wynik w|to bedzie|to jest|to|a) ");
        private static final Pattern HELP = Pattern.compile(
                "(?:nie rozumiem|o co chodzi|jak to podac|co mam wpisac|podaj przyklad|pokaz przyklad)");

        private static String[] fragment(String text, boolean targetFirst) {
            // Look up the entire unit before splitting "litry na godzinę".
            String[] quantity = quantityTo(text, "?");
            if (quantity != null) return quantity;
            if (text.matches(NUMBER)) return new String[]{text, "?", "?"};
            String unit = UNITS.get(text);
            if (unit == null && (text.startsWith("na ") || text.startsWith("w "))) {
                unit = UNITS.get(text.substring(text.indexOf(' ') + 1));
                targetFirst |= text.startsWith("na ");
            }
            if (unit != null) return targetFirst ? new String[]{"?", "?", unit} : new String[]{"?", unit, "?"};
            Matcher sep = PAIR.matcher(text);
            while (sep.find()) {
                String a = text.substring(0, sep.start()), b = UNITS.get(text.substring(sep.end()+1));
                if (b == null) continue;
                if (UNITS.containsKey(a)) return new String[]{"?", UNITS.get(a), b};
                if (a.matches(NUMBER)) return new String[]{a, "?", b};
            }
            return null;
        }

        private static String[] pending(String context) {
            if (context == null || !context.startsWith("c ") || context.length() > 64) return null;
            String[] p = context.split(" ", -1);
            if (p.length != 5 || !(p[1].equals("u") || p[1].equals("n"))) return null;
            int missing = 0;
            for (int i = 2; i < p.length; i++) {
                if (p[i].equals("?")) missing++;
                else if (i == 2 ? !p[i].matches(NUMBER) : !UNITS.containsValue(p[i])) return null;
            }
            if (missing < 1 || missing > 2) return null;
            if (!p[3].equals("?") && !p[4].equals("?") && !compatible(p[3], p[4])) return null;
            return p;
        }

        private static boolean compatible(String source, String target) {
            String a = phrase(source), b = phrase(target);
            for (Map<String,String> group : Units058.GROUPS) {
                if (group.containsKey(a) && group.containsKey(b)) return true;
            }
            return false;
        }

        private static String suggest(String symbol) {
            String key = phrase(symbol), other = null;
            for (Map<String,String> group : Units058.GROUPS) {
                if (!group.containsKey(key)) continue;
                for (String unit : group.keySet()) {
                    if (!unit.equals(key) && (other == null || unit.compareTo(other) < 0)) other = unit;
                }
            }
            return Units058.LABEL.getOrDefault(other, other);
        }

        private static Result ask(String[] args, boolean numeric, boolean help) {
            String amount = args[0].replace('.', ',');
            String a = Units058.LABEL.getOrDefault(args[1], args[1]);
            String b = Units058.LABEL.getOrDefault(args[2], args[2]);
            String question, hint;
            if (a.equals("?") && b.equals("?")) {
                question = "Z jakiej jednostki i na jaką przeliczyć " + amount + "?";
                hint = "Podaj obie jednostki, np. „m na cm”.";
            } else if (amount.equals("?") && a.equals("?")) {
                question = "Co mam przeliczyć na " + b + "?";
                hint = "Podaj liczbę i jednostkę początkową, np. „2,5 " + suggest(b) + "”.";
            } else if (amount.equals("?") && b.equals("?")) {
                question = "Jaką wartość w " + a + " przeliczyć i na jaką jednostkę?";
                hint = "Podaj liczbę i jednostkę docelową, np. „2,5 na " + suggest(a) + "”.";
            } else if (b.equals("?")) {
                question = "Na jaką jednostkę przeliczyć " + amount + " " + a + "?";
                hint = "Podaj jednostkę docelową, np. „na " + suggest(a) + "”.";
            } else if (a.equals("?")) {
                question = "W jakiej jednostce jest " + amount + "? Wynik podam w " + b + ".";
                hint = "Podaj jednostkę początkową, np. „" + suggest(b) + "”.";
            } else {
                if (!compatible(args[1], args[2])) return new Result("Nie można przeliczyć jednostek różnych wielkości.", null);
                question = "Jaką wartość w " + a + " mam przeliczyć na " + b + "?";
                hint = "Podaj samą liczbę, np. „2,5”.";
            }
            return new Result(question + (help ? " " + hint : ""), "c " + (numeric ? "n " : "u ") + String.join(" ", args));
        }

        static Result clarify(String s, String request, String context, boolean explicit) {
            Matcher start = PARTIAL.matcher(request);
            if (start.matches()) {
                String body = start.group(1);
                if (body.endsWith(" na")) body = body.substring(0, body.length()-3);
                String[] args = fragment(body, body.startsWith("w "));
                return args == null ? null : ask(args, explicit, false);
            }
            Matcher reverse = TARGET_FIRST.matcher(request);
            if (reverse.matches() && UNITS.containsKey(reverse.group(1)) && reverse.group(2).matches(NUMBER)) {
                return ask(new String[]{reverse.group(2), "?", UNITS.get(reverse.group(1))}, explicit, false);
            }
            String[] p = pending(context);
            Matcher command = CONVERT.matcher(request);
            if (command.matches() && (!command.group(1).equals(request) || (p == null && request.contains(" na ")))) {
                String[] quantity = quantityTo(command.group(1), "?");
                if (quantity != null) return ask(quantity, explicit, false);
            }
            if (p == null) return null;
            boolean numeric = explicit || p[1].equals("n");
            String[] original = Arrays.copyOfRange(p, 2, 5);
            if (HELP.matcher(s).matches()) return ask(original, numeric, true);
            if (NUMBER_ALONE.matcher(s).matches() || FULL_ALONE.matcher(s).matches())
                return ask(original, NUMBER_ALONE.matcher(s).matches(), false);
            boolean targetFirst = !original[1].equals("?") || request.startsWith("wynik w ");
            String[] supplied = fragment(FILL.matcher(request).replaceFirst(""), targetFirst);
            if (supplied == null) return null;
            String[] values = original.clone();
            for (int i = 0; i < values.length; i++) {
                String a = original[i], b = supplied[i];
                if (a.equals("?")) values[i] = b;
                else if (!b.equals("?")) {
                    boolean same = i == 0 ? new BigDecimal(a.replace(',', '.')).compareTo(new BigDecimal(b.replace(',', '.'))) == 0
                            : phrase(a).equals(phrase(b));
                    if (!same) {
                        Result prompt = ask(original, numeric, false);
                        return new Result("To nie pasuje do wcześniejszych danych. " + prompt.answer, prompt.context);
                    }
                }
            }
            if (Arrays.asList(values).contains("?")) return ask(values, numeric, Arrays.equals(values, original));
            String answer = Units058.run("Przelicz " + values[0] + " " + values[1] + " na " + values[2]);
            if (answer == null) return null;
            if (answer.startsWith("Nie można przeliczyć")) {
                Result prompt = ask(original, numeric, false);
                return new Result(answer + " " + prompt.answer, prompt.context);
            }
            return formatted(answer, numeric, values);
        }
    }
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
        return run(text, context, null);
    }

    static Result run(String text, String context, LocalDate today) {
        String s = phrase(text);
        if (s.isEmpty()) return null;
        if (context != null && context.startsWith("y ") && context.length() <= 21) {
            Matcher pending = PENDING_YEAR.matcher(context), year = SUPPLY_YEAR.matcher(s);
            if (pending.matches() && (year.matches() || UnitQuestion.HELP.matcher(s).matches() || s.matches("[0-9]{1,3}"))) {
                try {
                    LocalDate sample = Calendar058.parse(pending.group(2) + ".2000");
                    LocalDate start = null;
                    if (pending.group(3) != null) {
                        if (!pending.group(1).equals("do")) return null;
                        start = Calendar058.parse(pending.group(3));
                    }
                    if (!year.matches()) {
                        String marker = String.format(java.util.Locale.ROOT, "%02d.%02d", sample.getDayOfMonth(), sample.getMonthValue());
                        return new Result("Potrzebuję pełnego roku dla daty " + marker + ". Wpisz cztery cyfry.", context);
                    }
                    if (start != null) {
                        return calendar("ile dni od " + start + " do " + pending.group(2) + "." + year.group(1), null, today);
                    }
                } catch (DateTimeException invalid) {
                    return null;
                }
                return clock("ile dni " + pending.group(1) + " " + pending.group(2) + "." + year.group(1), null, today);
            }
        }
        String[] prev = previous(context);
        if (prev != null && (EXPLAIN.matcher(s).matches() || UNCLEAR.matcher(s).matches())) {
            String answer = prev[0].equals("d") ? explainDate(prev) : explainUnits(prev);
            return answer == null ? null : new Result(answer, context);
        }
        String request = NUMBER_PREFIX.matcher(NUMBER_SUFFIX.matcher(s).replaceFirst("")).replaceFirst("");
        boolean explicit = !request.equals(s);
        if (request.startsWith("przelicz") || request.startsWith("zamien") || request.startsWith("ile ")
                || request.contains(" na ") || (context != null && context.startsWith("c "))) {
            Result clarification = UnitQuestion.clarify(s, request, context, explicit);
            if (clarification != null) return clarification;
        }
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
        return calendar(s, prev, today);
    }
}
