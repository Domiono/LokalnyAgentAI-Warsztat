package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
/** Local, bounded page evidence. Never invokes a model or network. */
final class PageEvidence {
    static final String MARKER="Poprzednia odpowiedź zawierała dane ze źródła publicznego. Nie przekazuję ich modelowi. Aby sprawdzić treść, użyj wyszukiwania na odczytanej stronie.";
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    private static String clean(String s){String p=s.replaceAll("\\s+"," ").trim();return p.substring(0,Math.min(350,p.length()));}
    static String command(String text){
        String t=fold(text).replaceFirst("[ .!?]+$","");
        if(Arrays.asList("pokaz wiecej tresci","pokaz cala odczytana tresc","pokaz fragmenty strony","pokaz wiecej ze strony").contains(t))return "";
        Matcher m=Pattern.compile("(?:(?:mozesz|prosze) )?(?:(?:znajdz|wyszukaj|poszukaj|sprawdz) na tej stronie|co (?:na tej stronie|ta strona) (?:napisano|mowi|podaje) o)\\s+(.+)").matcher(t);
        return m.matches()?m.group(1).trim():null;
    }
    static List<String> snapshot(List<String> values){
        LinkedHashSet<String> unique=new LinkedHashSet<>();
        for(String row:values){if(row==null)continue;String text=clean(row);if(!text.isEmpty())unique.add(text);if(unique.size()>=128)break;}
        return new ArrayList<>(unique);
    }
    static String result(String url,List<String> items,String query){
        if(url==null||items==null)return "Najpierw odczytaj publiczną stronę. Potem napisz np. „znajdź na tej stronie cennik”.";
        List<String> rows=snapshot(items);if(rows.isEmpty())return "Nie ma zapisanych fragmentów tej strony. Odczytaj ją ponownie.";
        if(!query.isEmpty()){
            if(query.length()>120)return "Podaj krótsze hasło do znalezienia na tej stronie.";
            Set<String> stop=new HashSet<>(Arrays.asList("co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj"));
            Set<String> keys=new LinkedHashSet<>();for(String k:fold(query).split("[^a-z0-9]+")){if(k.length()>=2&&!stop.contains(k))keys.add(k);if(keys.size()>=8)break;}
            if(keys.isEmpty())return "Podaj konkretne hasło, np. „cennik” lub „godziny otwarcia”.";
            final Map<String,Integer> scores=new LinkedHashMap<>();
            for(String row:rows){String[] words=fold(row).split("[^a-z0-9]+");int score=0;for(String k:keys){for(String w:words)if(w.equals(k)||(k.length()>=5&&w.startsWith(k.substring(0,5)))){score++;break;}}if(score>0)scores.put(row,score);}
            if(scores.isEmpty())return "Nie znalazłem pasującego fragmentu w zapisanym odczycie strony. To nie znaczy, że informacji nie ma na całej witrynie.\nŹródło: "+url;
            rows=new ArrayList<>(scores.keySet());rows.sort((a,b)->Integer.compare(scores.get(b),scores.get(a)));rows=rows.subList(0,Math.min(4,rows.size()));
        }else rows=rows.subList(0,Math.min(8,rows.size()));
        StringBuilder out=new StringBuilder("Fragmenty zapisanego odczytu (cytaty ze strony, nie nowe wyszukiwanie):\n");
        for(String row:rows)out.append("• „").append(row).append("”\n");
        return out.append("Źródło: ").append(url).toString();
    }
    static boolean external(String kind,String text){
        return Arrays.asList("web","search","grounded").contains(kind)||text.startsWith("Odczytałem publiczną stronę:")||text.startsWith("Nie udało się odczytać ")||text.startsWith("Nie udało się wyszukać informacji:")||text.startsWith("Nie udało się wyszukać w tym źródle:")||text.startsWith("Nie udało się otworzyć linku:");
    }
}
