package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
final class ProjectReadPolicy{
    static final String MARKER="Poprzednia odpowiedź zawierała odczyt kodu projektu. Surowe dane nie są przekazywane w kontekście rozmowy. Podaj plik i konkretne zadanie, jeśli chcesz go zmienić.";
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    private static final Pattern SECRET=Pattern.compile("(?i)(?:github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]+|(?:password|haslo|hasło|token|api[_ .-]?key|secret|private[_ .-]?key)\\s*[\\x22\\x27]?\\s*[:=]\\s*\\S+|-----BEGIN .*PRIVATE KEY-----)");
    static String[] command(String text){
        String t=fold(text).replaceFirst("[ ?!.]+$","");
        if(Arrays.asList("pokaz pliki projektu","jakie pliki sa w projekcie","jakie sa pliki w projekcie","lista plikow projektu","wyswietl pliki projektu","pokaz liste plikow projektu").contains(t))return new String[]{"list",""};
        Matcher range=Pattern.compile("(?iu)(?:pokaż|pokaz|odczytaj)\\s+(?:wiersz(?:e|y)?|lini(?:ę|e|i))\\s+(\\d{1,8})(?:\\s*(?:–|-|do)\\s*(\\d{1,8}))?\\s+w\\s+pliku\\s+([^\\r\\n]+?)[?!]?").matcher(text.trim());
        if(range.matches())return new String[]{"range",range.group(3).trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$",""),range.group(1),range.group(2)==null?range.group(1):range.group(2)};
        Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|szukaj)\\s+(?:w projekcie|w kodzie|w plikach projektu)\\s+([^\\r\\n]+)").matcher(text.trim());
        if(m.matches())return new String[]{"search",m.group(1).trim().replaceFirst("[?!]+$","")};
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
    static String range(String path,String content,int start,int end){
        validateRange(start,end);
        if(content.contains("-----BEGIN ")&&content.contains("PRIVATE KEY-----"))return "Plik może zawierać prywatny klucz; nie pokazuję treści.";
        String[] lines=content.split("\\r\\n|\\n|\\r",-1);int length=content.isEmpty()?0:lines.length-((content.endsWith("\n")||content.endsWith("\r"))?1:0);
        if(start>length)return "Plik "+path+" ma "+length+" wierszy; wskazany początek nie istnieje.";
        StringBuilder out=new StringBuilder("Odczyt wierszy "+start+"–"+end+" w pliku "+path+" (bez zmian):");boolean limited=end>length;
        for(int i=start-1;i<Math.min(end,length);i++){String row=scrub(lines[i]);limited|=row.length()>180;String shown=(i+1)+": "+row.substring(0,Math.min(180,row.length()));if(out.length()+shown.length()>2600){limited=true;break;}out.append("\n").append(shown);}
        if(limited)out.append("\nOdczyt skrócony do istniejących wierszy i limitu tekstu.");
        return out.toString();
    }
    static String preview(String path,String content){
        if(content.contains("-----BEGIN ")&&content.contains("PRIVATE KEY-----"))return "Plik może zawierać prywatny klucz; nie pokazuję treści.";
        String[] lines=content.split("\\r?\\n",-1);
        StringBuilder out=new StringBuilder("Odczyt pliku "+path+" (bez zmian):");
        int count=0;boolean limited=false;
        for(int i=0;i<Math.min(lines.length,40);i++){String row=lines[i];if(row.length()>180)limited=true;String safe=scrub(row);out.append("\n").append(i+1).append(": ").append(safe.substring(0,Math.min(180,safe.length())));count++;if(out.length()>2700){limited=true;break;}}
        if(limited||count<lines.length)out.append("\nPokazano początek pliku.");
        return out.toString();
    }
}
