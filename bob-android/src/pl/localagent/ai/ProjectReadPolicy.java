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
    static String preview(String path,String content){
        if(content.contains("-----BEGIN ")&&content.contains("PRIVATE KEY-----"))return "Plik może zawierać prywatny klucz; nie pokazuję treści.";
        String[] lines=content.split("\\r?\\n",-1);
        StringBuilder out=new StringBuilder("Odczyt pliku "+path+" (bez zmian):");
        int count=0;boolean limited=false;
        for(int i=0;i<Math.min(lines.length,40);i++){String row=lines[i];if(row.length()>180)limited=true;out.append("\n").append(i+1).append(": ").append(scrub(row.substring(0,Math.min(180,row.length()))));count++;if(out.length()>2700){limited=true;break;}}
        if(limited||count<lines.length)out.append("\nPokazano początek pliku.");
        return out.toString();
    }
}
