package pl.localagent.ai;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Compares up to three actual body quotes. No I/O or search-result snippets. */
final class ResearchChecks059 {
    private static final Pattern SPACE = Pattern.compile("[\\s\\p{Z}]+");
    private static final Pattern MEASURE = Pattern.compile(
        "(?<!\\S)([0-9]{1,9}(?:[.,][0-9]{1,2})?) ?"
        + "(KiB|MiB|GiB|KB|MB|GB|TB|MHz|GHz|Hz|fps|FPS|ms|s|kg|km|zł|PLN|%)"
        + "(?=$|[ .,!?;:])"
    );

    private static final Pattern MODIFIED = Pattern.compile(
        "(?:[-+−±∓~≈<>≤≥]|[0-9] ?[–—]|(?<![\\p{L}\\p{N}_])(?:minus|plus)) ?$", Pattern.CASE_INSENSITIVE);

    static boolean modified(String prefix) {
        return MODIFIED.matcher(prefix.substring(Math.max(0, prefix.length()-12))).find();
    }

    private static String quote(String raw) {
        if (raw == null || raw.length() < 30 || raw.length() > 350) return null;
        String line = SPACE.matcher(raw).replaceAll(" ").trim();
        if (line.length() < 30 || line.split(" ", 5).length < 5) return null;
        return line;
    }

    private static final class Measure {
        final String before, after, unit, label;
        final BigDecimal number;
        final int index;

        Measure(String line, Matcher match, int index) {
            before = line.substring(0, match.start());
            after = line.substring(match.end());
            unit = match.group(2);
            number = new BigDecimal(match.group(1).replace(',', '.'));
            label = match.group(1) + " " + unit;
            this.index = index;
        }

        boolean sameContext(Measure other) {
            return unit.equals(other.unit) && before.equals(other.before) && after.equals(other.after);
        }
    }

    private static Measure measure(String line, int index) {
        Matcher match = MEASURE.matcher(line);
        if (!match.find() || modified(line.substring(0, match.start()))) return null;
        String suffix = line.substring(match.end()).trim();
        if (!suffix.isEmpty() && "/⁄∕".indexOf(suffix.charAt(0)) >= 0) return null;
        for (int i = 0; i < line.length(); ++i) {
            if ((i < match.start() || i >= match.end()) && Character.isDigit(line.charAt(i))) {
                return null;  // A range, grouped number, model or date would be ambiguous.
            }
        }
        return new Measure(line, match, index);
    }

    /** Keep [S1]...[S3] numbering even if a quote is too short to compare. */
    static String summary(List<String> quotes) {
        return summary(quotes, false);
    }

    static String summary(List<String> quotes, boolean bundled) {
        List<String> seen = new ArrayList<>();
        List<Measure> values = new ArrayList<>();
        String repeated = "", changed = "";
        for (int i = 0; i < Math.min(bundled ? 9 : 3, quotes.size()); ++i) {
            String line = quote(quotes.get(i));
            int previous = seen.indexOf(line);
            seen.add(line);
            if (line == null) continue;
            if (previous >= 0) {
                if (repeated.isEmpty()) {
                    repeated = "[S" + (previous + 1) + "] i [S" + (i + 1)
                        + "] zawierają ten sam fragment. Powtórzenie nie daje niezależnego potwierdzenia.\n";
                }
                continue;
            }
            if (!changed.isEmpty()) continue;
            Measure value = measure(line, i + 1);
            if (value == null) continue;
            for (Measure first : values) {
                if (first.sameContext(value) && first.number.compareTo(value.number) != 0) {
                    changed = "Źródła różnią się podaną wartością. [S" + first.index
                        + "] " + first.label + ", [S" + value.index + "] " + value.label
                        + ". Sprawdź datę i kontekst obu stron.\n";
                    break;
                }
            }
            values.add(value);
        }
        return repeated + changed;
    }
}
