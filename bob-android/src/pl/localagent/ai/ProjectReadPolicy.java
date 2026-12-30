package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
final class ProjectReadPolicy{
    static final String MARKER="Poprzednia odpowiedź zawierała odczyt kodu projektu. Surowe dane nie są przekazywane w kontekście rozmowy. Podaj plik i konkretne zadanie, jeśli chcesz go zmienić.";
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    private static final Pattern SECRET=Pattern.compile("(?i)(?:github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]+|(?:password|haslo|hasło|token|api[_ .-]?key|secret|private[_ .-]?key)\\s*[\\x22\\x27]?\\s*[:=]\\s*\\S+|-----BEGIN .*PRIVATE KEY-----)");
    static String[] command(String text){
        String t=fold(text).replaceFirst("(?<![ ?!.])[ ?!.]+$","");
        if(Arrays.asList("pokaz pliki projektu","jakie pliki sa w projekcie","jakie sa pliki w projekcie","lista plikow projektu","wyswietl pliki projektu","pokaz liste plikow projektu").contains(t))return new String[]{"list",""};
        Matcher range=Pattern.compile("(?iu)(?:pokaż|pokaz|odczytaj)\\s+(?:wiersz(?:e|y)?|lini(?:ę|e|i))\\s+(\\d{1,8})(?:\\s*(?:–|-|do)\\s*(\\d{1,8}))?\\s+w\\s+pliku\\s+([^\\r\\n]+?)[?!]?").matcher(text.trim());
        if(range.matches())return new String[]{"range",range.group(3).trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$",""),range.group(1),range.group(2)==null?range.group(1):range.group(2)};
        Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|szukaj)\\s+(?:w projekcie|w kodzie|w plikach projektu)\\s+([^\\r\\n]+)").matcher(text.trim());
        if(m.matches())return new String[]{"search",m.group(1).trim().replaceFirst("(?<![?!])[?!]+$","")};
        m=Pattern.compile("(?iu)(?:pokaż|pokaz|przeczytaj|odczytaj)\\s+plik(?: projektu)?\\s+([^\\r\\n]+)").matcher(text.trim());
        if(m.matches())return new String[]{"read",m.group(1).trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$","")};
        return null;
    }
    static String scrub(String s){return SECRET.matcher(s).find()?"[ukryto wiersz mogący zawierać dane dostępowe]":s;}
    static String list(List<String> rows,boolean limited){
        if(rows.isEmpty())return "Nie znalazłem obsługiwanych plików tekstowych w wybranym folderze projektu.";
        StringBuilder out=new StringBuilder("Pliki wybranego projektu (odczyt, bez zmian):");
        for(String row:rows.subList(0,Math.min(20,rows.size())))out.append("\n• ").append(row);
        if(limited||rows.size()>20)out.append("\nLista skrócona; nie jest to pełny spis.");
        return out.toString();
    }
    static void validateRange(int start,int end){if(start<1||end<start||end-start>=40)throw new IllegalArgumentException("Podaj poprawny zakres do 40 wierszy.");}
    static final class Slice {
        final String answer;
        final int first, last, total;
        Slice(String answer, int first, int last, int total) {
            this.answer = answer;
            this.first = first;
            this.last = last;
            this.total = total;
        }
    }

    private static String header(String path, int first, int last) {
        return "Odczyt wierszy " + first + "–" + last + " w pliku " + path + " (bez zmian):";
    }

    static Slice render(String path, String content, int start, int end, boolean preview, boolean backwards) {
        validateRange(start, end);
        if (content.contains("-----BEGIN ") && content.contains("PRIVATE KEY-----"))
            return new Slice("Plik może zawierać prywatny klucz; nie pokazuję treści.", 0, 0, 0);
        String[] lines = content.split("\\r\\n|\\n|\\r", -1);
        int total = lines.length - (lines[lines.length-1].isEmpty() ? 1 : 0);
        if (start > total)
            return new Slice("Plik " + path + " ma " + total + " wierszy; wskazany początek nie istnieje.", 0, 0, total);
        int finalLine = Math.min(end, total);
        String title = preview ? "Odczyt pliku " + path + " (bez zmian):" : header(path, start, end);
        int used = title.length(), first = 0, last = 0;
        List<String> shown = new ArrayList<>();
        boolean limited = preview ? total > end : total < end;
        // Order the scan so the line closest to the previous result is always shown.
        for (int i = 0; i <= finalLine-start; i++) {
            int n = backwards ? finalLine-i : start+i;
            String safe = scrub(lines[n-1]);
            int limit = Math.min(180, safe.length());
            if (limit > 0 && Character.isHighSurrogate(safe.charAt(limit-1))) limit--;
            limited |= safe.length() > limit;
            String line = n + ": " + safe.substring(0, limit);
            if (used + line.length() + 1 > 2600) {
                limited = true;
                break;
            }
            if (first == 0 || n < first) first = n;
            if (n > last) last = n;
            shown.add(line);
            used += line.length() + 1;
        }
        if (shown.isEmpty()) return new Slice("Nie mogę wyświetlić fragmentu w limicie tekstu.", 0, 0, total);
        if (backwards) Collections.reverse(shown);
        if (!preview && (first != start || last != end)) title = header(path, first, last);
        StringBuilder out = new StringBuilder(title);
        for (String line : shown) out.append("\n").append(line);
        if (limited) out.append(preview ? "\nPokazano początek pliku." : "\nOdczyt skrócony do istniejących wierszy i limitu tekstu.");
        return new Slice(out.toString(), first, last, total);
    }

    static String range(String path, String content, int start, int end) {
        return render(path, content, start, end, false, false).answer;
    }

    static String preview(String path, String content) {
        return render(path, content, 1, 40, true, false).answer;
    }
}
