package pl.localagent.ai;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Compares verified body quotes. No I/O or search-result snippets. */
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
        if (!match.find()) return explicitMeasure076(line,index);
        String prefix = line.substring(0, match.start());
        if (modified(prefix) || QUALIFIED076.matcher(prefix.toLowerCase(java.util.Locale.ROOT)).find()) return null;
        String suffix = line.substring(match.end()).trim();
        if (!suffix.isEmpty() && "/⁄∕".indexOf(suffix.charAt(0)) >= 0) return null;
        for (int i = 0; i < line.length(); ++i) {
            if ((i < match.start() || i >= match.end()) && Character.isDigit(line.charAt(i))) {
                return null;  // A range, grouped number, model or date would be ambiguous.
            }
        }
        return new Measure(line, match, index);
    }

    private static final Pattern EXPLICIT_TOKEN076=Pattern.compile("(?<!\\S)([0-9][0-9.,]*) ([\\p{L}\\p{N}_%]+)(?=$|[ .,!?;:])");
    private static final Pattern QUALIFIED076=Pattern.compile("(?:\\b(?:około|ok\\.|approx\\.?|approximately|roughly|minimum|maximum|min\\.|max\\.|at least|at most|co najmniej|co najwyżej|od|do)\\s*)$");
    private static Measure explicitMeasure076(String line,int index){
        Matcher match=EXPLICIT_TOKEN076.matcher(line);if(!match.find())return null;
        int start=match.start(),end=match.end();String raw=match.group(),before=line.substring(0,start),after=line.substring(end);
        if(match.find()||modified(before)||QUALIFIED076.matcher(before.toLowerCase(java.util.Locale.ROOT)).find())return null;
        String suffix=after.trim();if(!suffix.isEmpty()&&"/⁄∕".indexOf(suffix.charAt(0))>=0)return null;
        for(int i=0;i<line.length();i++)if((i<start||i>=end)&&Character.isDigit(line.charAt(i)))return null;
        // In prose no inferred grouping or locale for three decimal digits.
        if(!raw.substring(0,raw.indexOf(' ')).matches("[0-9]+(?:[.,][0-9]{1,2})?"))return null;
        TableSchema075.V v=TableSchema075.value(raw,null);
        if(v==null)return null;
        // Recreate exact first match only after complete scalar admission.
        Matcher exact=EXPLICIT_TOKEN076.matcher(line);if(!exact.find())return null;
        return new Measure(line,exact,index);
    }

    private static String repeat(int first, int second) {
        return "[S" + first + "] i [S" + second
            + "] zawierają ten sam fragment. Powtórzenie nie daje niezależnego potwierdzenia.\n";
    }

    private static String difference(Measure first, Measure value) {
        return "Źródła różnią się podaną wartością. [S" + first.index
            + "] " + first.label + ", [S" + value.index + "] " + value.label
            + ". Sprawdź datę i kontekst obu stron.\n";
    }

    private static List<Measure> values(List<String> lines, int index, List<String> texts) {
        List<Measure> result = new ArrayList<>();
        for (int n = 0; n < Math.min(2, lines.size()); ++n) {
            String line = quote(lines.get(n));
            if (line == null) continue;
            texts.add(line);
            Measure value = measure(line, index);
            if (value != null) result.add(value);
        }
        return result;
    }

    private static boolean ambiguous(List<Measure> items) {
        return items.size() == 2 && items.get(0).sameContext(items.get(1));
    }

    /** Only compare the one or two original citations from each named source. */
    static String pairSummary(int i, List<String> left, int j, List<String> right) {
        String changed = "", repeated = "", equal = "", skipped = "";
        List<String> a = new ArrayList<>(), b = new ArrayList<>();
        List<Measure> first = values(left, i, a), second = values(right, j, b);
        for (String line : a) if (b.contains(line)) repeated = repeat(i, j);
        for (Measure x : first) for (Measure y : second) {
            if (!x.sameContext(y)) continue;
            if (ambiguous(first) || ambiguous(second)) {
                skipped = "W jednym odczycie jest kilka wartości w tym samym opisie. "
                    + "Pomijam je przy porównaniu.\n";
            } else if (x.number.compareTo(y.number) != 0) {
                if (changed.isEmpty()) changed = difference(x, y);
            } else if (!x.label.equals(y.label) && equal.isEmpty()) {
                equal = "Ta sama wartość w różnym zapisie. [S" + i + "] " + x.label
                    + ", [S" + j + "] " + y.label + ".\n";
            }
        }
        String report = (changed + repeated + equal + skipped).trim();
        return report.isEmpty()
            ? "Nie rozpoznałem powtórzonego fragmentu ani porównywalnych liczb w tym samym opisie. "
              + "Nie mogę rozstrzygnąć, czy te źródła się zgadzają."
            : report;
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
                    repeated = repeat(previous + 1, i + 1);
                }
                continue;
            }
            if (!changed.isEmpty()) continue;
            Measure value = measure(line, i + 1);
            if (value == null) continue;
            for (Measure first : values) {
                if (first.sameContext(value) && first.number.compareTo(value.number) != 0) {
                    changed = difference(first, value);
                    break;
                }
            }
            values.add(value);
        }
        return repeated + changed;
    }
    static String drift067(List<String> old, List<String> fresh) {
        if(old.isEmpty()||fresh.isEmpty())return null;
        int present=0,changed=0,uncertain=0;StringBuilder out=new StringBuilder();List<String> body=new ArrayList<>(new java.util.LinkedHashSet<>(fresh));if(body.size()>300)body=body.subList(0,300);
        for(String v:old){
            if(body.contains(v)){present++;out.append("\n• Nadal dosłownie obecny: „").append(v).append("”");continue;}
            Measure a=measure(v,0),b=null;String next=null;int n=0,previous=0;
            if(a!=null){for(String t:body){if(quote(t)==null)continue;Measure m=measure(t,0);if(m!=null&&a.sameContext(m)){n++;b=m;next=t;}}for(String t:old){Measure m=measure(t,0);if(m!=null&&a.sameContext(m))previous++;}}
            if(a!=null&&n==1&&previous==1&&a.number.compareTo(b.number)!=0){changed++;out.append("\n• Ten sam opis poza wartością: ").append(a.label).append(" → ").append(b.label).append(".\n  Przed: „").append(v).append("”\n  Teraz: „").append(next).append("”");}
            else{uncertain++;out.append("\n• Nie odnalazłem dosłownie w nowym odczycie: „").append(v).append("”");}
        }
        return "Zachowane cytaty: nadal obecne "+present+", rozpoznana zmiana wartości "+changed+", nierozstrzygnięte "+uncertain+"."+out;
    }
    /** Reuse exact single-number/unit parser for local multi-source synthesis. */
    static final class Numeric068 {
        final List<String> key;
        final BigDecimal number;
        final String label;
        Numeric068(Measure m) {key=java.util.Arrays.asList(m.before,m.unit,m.after);number=m.number;label=m.label;}
    }
    static Numeric068 numeric068(String v) {
        String q=quote(v);
        Measure m=q==null?null:measure(q,0);
        return m==null?null:new Numeric068(m);
    }
}
