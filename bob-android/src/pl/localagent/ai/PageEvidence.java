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
        String t=fold(text).replaceFirst("(?<![ .!?])[ .!?]+$","");
        if(Arrays.asList("pokaz wiecej tresci","pokaz cala odczytana tresc","pokaz fragmenty strony","pokaz wiecej ze strony").contains(t))return "";
        Matcher m=Pattern.compile("(?:(?:mozesz|prosze) )?(?:(?:znajdz|wyszukaj|poszukaj|sprawdz) na tej stronie|co (?:na tej stronie|ta strona) (?:napisano|mowi|podaje) o)\\s+(.+)").matcher(t);
        return m.matches()?originalQuery(m.group(1).trim(),text):null;
    }
    static List<String> snapshot(List<String> values){
        LinkedHashSet<String> unique=new LinkedHashSet<>();
        for(String row:values){if(row==null)continue;String text=clean(row);if(!text.isEmpty())unique.add(text);if(unique.size()>=128)break;}
        return new ArrayList<>(unique);
    }
    static final int MAX_QUERY_TERMS = 8;
    static final String SHORTEN = "Podaj najwyżej osiem różnych haseł. Sprawdzę je wszystkie.";
    private static final Set<String> STOP = new HashSet<>(Arrays.asList(
        "co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj"));
    private static final String SYMBOL="(?<![a-z0-9_])(?:c\\+\\+|[cf]#)(?:[0-9]{2})?(?![a-z0-9_+#])";
    private static final Pattern SYMBOL_FULL=Pattern.compile(SYMBOL),RESEARCH_WORDS=Pattern.compile(SYMBOL+"|[a-z0-9]+");
    static boolean symbol(String word){return SYMBOL_FULL.matcher(word).matches();}
    static Set<String> researchWords(String text){Set<String> out=new HashSet<>();Matcher m=RESEARCH_WORDS.matcher(fold(text));while(m.find())out.add(m.group());return out;}
    private static final Pattern LOCAL_WORDS = Pattern.compile(SYMBOL+"|"+
        "(?<![a-z0-9])([-+−±]?(?:[0-9]{1,3}(?:[ '’][0-9]{3})+|[0-9]+)(?:[.,][0-9]+)*)"
        + "(?:\\s*(kib|mib|gib|kb|mb|gb|tb|mhz|ghz|hz|fps|ms|s|kg|km|zl|pln|%)(?![a-z0-9/]))?"
        + "(?![a-z0-9])|[a-z0-9]+");

    static Set<String> localWords(String text, boolean query) {
        Set<String> words = new LinkedHashSet<>();
        Matcher matcher = LOCAL_WORDS.matcher(fold(text));
        while (matcher.find()) {
            String number = matcher.group(1), unit = matcher.group(2);
            if (unit == null) {
                words.add(matcher.group());
            } else {
                // A line with four apps and 8 GB is not 4 GB.
                words.add(number + " " + unit);
                if (!query) {
                    words.add(number);
                    words.add(unit);
                }
            }
        }
        return words;
    }

    static Set<String> localKeys(String query) {
        Set<String> keys = localWords(query, true);
        keys.removeAll(STOP);
        keys.removeIf(word -> word.length() == 1 && !Character.isDigit(word.charAt(0)));
        return keys;
    }

    static final class Scored {
        final String text;
        final Set<String> found = new HashSet<>();
        final int score;

        Scored(String row, Set<String> keys, boolean standalone) {
            text = row;
            score = ResearchPolicy.coverage(keys, localWords(row, false), found, standalone);
        }
    }

    static List<Scored> matches(List<String> rows, Set<String> keys, boolean standalone) {
        List<Scored> scored = new ArrayList<>();
        for (String row : rows) {
            Scored item = new Scored(row, keys, standalone);
            if (item.score > 0) scored.add(item);
        }
        // Stable sort preserves document order for identical scores.
        scored.sort((a,b) -> a.found.size() == b.found.size()
            ? Integer.compare(b.score, a.score) : Integer.compare(b.found.size(), a.found.size()));
        return scored;
    }

    static final String LITERAL_OK="Dokładne wyrażenie w rzeczywiście zapisanej treści",LITERAL_HOLD="Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści",LITERAL_BAD="Nieprawidłowe cudzysłowy. Podaj pełne wyrażenie w cudzysłowie.";
    static String originalQuery(String query,String raw){if(!ResearchLiteralPhrase069.requested(raw))return query;String q=ResearchLiteralPhrase069.restore(query,raw);return q==null?"\"":q;}
    static org.json.JSONArray bodyIndexes(PublicWeb.Page page){
        Set<String> body=new HashSet<>();for(int i=0;i<Math.min(128,page.documentRows.size());i++)body.add(clean(page.documentRows.get(i)));
        org.json.JSONArray out=new org.json.JSONArray();for(int i=0;i<page.excerpts.size();i++)if(body.contains(page.excerpts.get(i)))out.put(i);return out;
    }
    static List<String> actualRows(org.json.JSONObject row){
        if(row==null)return Collections.emptyList();
        if(row.has("citation_indexes"))return ResearchAudit059.passages(row);
        org.json.JSONArray parts=row.optJSONArray("excerpts"),ids=row.optJSONArray("page_body_indexes069");List<String> out=new ArrayList<>();
        if(parts==null||parts.length()>128||ids==null)return out;
        int previous=-1;for(int i=0;i<ids.length();i++){
            Object raw=ids.opt(i);if(!(raw instanceof Integer))return Collections.emptyList();int j=(Integer)raw;
            if(j<=previous||j>=parts.length())return Collections.emptyList();previous=j;
            Object v=parts.opt(j);if(v instanceof String&&v.equals(clean((String)v)))out.add((String)v);
        }return out;
    }
    static List<String> boundRows(org.json.JSONObject row){
        if(row==null||!(row.has("citation_indexes")||row.has("body_indexes")||row.has("page_body_indexes069")))return null;
        org.json.JSONArray parts=row.optJSONArray("excerpts");
        if(parts==null||parts.length()<1||parts.length()>128)return Collections.emptyList();
        if(row.has("citation_indexes")){
            Set<Integer> ids=validIndexes(row.optJSONArray("citation_indexes"),parts,false,false);
            if(ids==null||ids.size()>3||row.has("page_body_indexes069"))return Collections.emptyList();
            if(row.has("body_indexes")){
                Set<Integer> body=validIndexes(row.optJSONArray("body_indexes"),parts,false,true);
                if(body==null||!body.containsAll(ids))return Collections.emptyList();
            }
        }else if(row.has("body_indexes")||validIndexes(row.optJSONArray("page_body_indexes069"),parts,true,true)==null)return Collections.emptyList();
        return actualRows(row);
    }
    private static Set<Integer> validIndexes(org.json.JSONArray ids,org.json.JSONArray parts,boolean allowEmpty,boolean sorted){
        if(ids==null||!allowEmpty&&ids.length()==0||ids.length()>parts.length())return null;
        Set<Integer> found=new HashSet<>();int previous=-1;
        for(int i=0;i<ids.length();i++){
            Object v=ids.opt(i);if(!(v instanceof Integer))return null;int n=(Integer)v;
            if(n<0||n>=parts.length()||!found.add(n)||sorted&&n<=previous)return null;
            Object s=parts.opt(n);if(!(s instanceof String)||((String)s).isEmpty()||!s.equals(clean((String)s)))return null;previous=n;
        }
        return found;
    }
    static final String LEGACY_NOTE="Zapis bez oznaczenia fragmentów treści (np. ze starszej wersji): mogą to być metadane; nie potwierdzam cytatu z treści.";
    static final String BODY_HOLD="Nie ma potwierdzonych fragmentów treści w zapisanym odczycie strony. Nie odczytuję jej ponownie.";
    static List<String> literalRows(List<String> rows,String query){
        ResearchNumbers066 constraints=new ResearchNumbers066(query);Set<String> keys=localKeys(query);List<String> filtered=new ArrayList<>(),out=new ArrayList<>();
        if(constraints.phrases==null||keys.size()>MAX_QUERY_TERMS)return out;
        for(String row:rows)if(constraints.permits(row))filtered.add(row);
        if(keys.isEmpty())return filtered;
        for(Scored scored:matches(filtered,keys,true))if(scored.found.equals(keys))out.add(scored.text);
        return out;
    }
    static String result(String url,List<String> items,String query){return result(url,items,query,null);}
    static String result(String url,List<String> items,String query,List<String> actualRows){
        if(url==null||items==null)return "Najpierw odczytaj publiczną stronę. Potem napisz np. „znajdź na tej stronie cennik”.";
        List<String> rows=snapshot(items);if(rows.isEmpty())return "Nie ma zapisanych fragmentów tej strony. Odczytaj ją ponownie.";
        String note = "";
        if(ResearchLiteralPhrase069.requested(query)){
            if(query.length()>120||localKeys(query).size()>MAX_QUERY_TERMS)return SHORTEN;
            if(ResearchLiteralPhrase069.constraints(query)==null)return LITERAL_BAD;
            List<String> found=literalRows(actualRows==null?Collections.emptyList():actualRows,query);
            if(found.isEmpty())return LITERAL_HOLD+". Nie sprawdzałem całej witryny ani nie pobierałem ponownie.\nŹródło: "+url;
            StringBuilder b=new StringBuilder(LITERAL_OK+" (bez internetu):");
            for(int i=0;i<Math.min(4,found.size());i++)b.append("\n• „").append(found.get(i)).append("”");
            return b.append("\nŹródło: ").append(url).toString();
        }
        boolean legacy=actualRows==null;
        if(!legacy){rows=actualRows;if(rows.isEmpty())return BODY_HOLD+"\nŹródło: "+url;}
        if (!query.isEmpty()) {
            if (query.length() > 120) return "Podaj krótsze hasło do znalezienia na tej stronie.";
            Set<String> keys = localKeys(query);
            if (keys.isEmpty()) return "Podaj konkretne hasło, np. „cennik” lub „godziny otwarcia”.";
            if (keys.size() > MAX_QUERY_TERMS) return SHORTEN;
            List<Scored> scored = matches(rows, keys, true);
            if (scored.isEmpty()) return "Nie znalazłem pasującego fragmentu w zapisanym odczycie strony. To nie znaczy, że informacji nie ma na całej witrynie.\nŹródło: " + url;
            boolean full = scored.get(0).found.size() == keys.size();
            if (!full) note = "Żaden fragment nie zawiera wszystkich haseł. Poniżej pokazuję częściowe dopasowania.\n";
            rows = new ArrayList<>();
            for (Scored item : scored) {
                if (full && item.found.size() != keys.size()) break;
                rows.add(item.text);
                if (rows.size() == 4) break;
            }
        } else rows = rows.subList(0, Math.min(8, rows.size()));
        StringBuilder out = new StringBuilder(note).append(legacy?LEGACY_NOTE+"\nFragmenty nieoznaczonego zapisu:\n":"Fragmenty zapisanego odczytu (cytaty ze strony, nie nowe wyszukiwanie):\n");
        for(String row:rows)out.append("• „").append(row).append("”\n");
        return out.append("Źródło: ").append(url).toString();
    }
    static String historyCommand(String text){
        String t=fold(text);
        Matcher m=Pattern.compile("(?:(?:mozesz|prosze) )?(?:(?:przeszukaj|wyszukaj|znajdz|poszukaj|sprawdz|szukaj) (?:w )?(?:zapisan(?:e|ych)|odczytan(?:e|ych)|przeczytan(?:e|ych)) stron(?:ach|y)?|(?:przeszukaj|szukaj|wyszukaj) lokalna historie stron)[: ]*(.*)").matcher(t);
        return m.matches()?originalQuery(m.group(1).replaceFirst("(?<![ .!?])[ .!?]+$","").trim(),text):null;
    }
    static final class HistoryResult{
        final String text;final List<String> sources;
        HistoryResult(String t,List<String> s){text=t;sources=s;}
    }
    private static final class HistoryHit {
        final int score, pos, visible;
        final String url; final boolean legacy;
        final List<String> rows = new ArrayList<>();

        HistoryHit(int p, String u, List<Scored> rated, int total,boolean legacy) {
            this.legacy=legacy;
            pos = p;
            url = u;
            Scored first = rated.get(0), second = rated.size() > 1 ? rated.get(1) : null;
            int covered = first.found.size();
            if (covered < total) {
                // At most 128 rows and eight terms. A greedy first match can
                // hide a different pair covering all terms. Skip duplicates.
                Set<Set<String>> seen = new HashSet<>();
                List<Scored> unique = new ArrayList<>();
                for (Scored item : rated) if (seen.add(item.found)) unique.add(item);
                for (int i = 0; i < unique.size() && covered < total; i++) {
                    Scored a = unique.get(i);
                    for (int j = i + 1; j < unique.size() && covered < total; j++) {
                        Scored b = unique.get(j);
                        int size = a.found.size();
                        for (String term : b.found) if (!a.found.contains(term)) size++;
                        if (size > covered) {
                            first = a;
                            second = b;
                            covered = size;
                        }
                    }
                }
            }
            rows.add(first.text);
            if (second != null) rows.add(second.text);
            visible = covered;
            score = first.score + (second == null ? 0 : second.score);
        }
    }
    static HistoryResult historySearch(List<GroundedEvidence.Source> anchors,String query){
        String header="Lokalne wyszukiwanie przeczytanych stron (bez internetu):";
        List<String> links=new ArrayList<>();
        if(query.length()>120)return new HistoryResult(header+" Podaj krótsze hasło (do 120 znaków).",links);
        if(ResearchLiteralPhrase069.requested(query)){
            if(ResearchLiteralPhrase069.constraints(query)==null)return new HistoryResult(LITERAL_BAD,links);
            if(localKeys(query).size()>MAX_QUERY_TERMS)return new HistoryResult(SHORTEN,links);
            StringBuilder b=new StringBuilder(LITERAL_OK+" (bez internetu):");Set<String> seen=new HashSet<>();
            for(int i=0;i<Math.min(40,anchors.size());i++){
                GroundedEvidence.Source row=anchors.get(i);if(row==null||row.url==null||row.actualRows==null)continue;
                try{PublicWeb.validate(new java.net.URI(row.url));}catch(Exception e){continue;}
                if(!seen.add(row.url))continue;List<String> found=literalRows(row.actualRows,query);if(found.isEmpty())continue;
                links.add(row.url);b.append("\n[S").append(links.size()).append("] ").append(row.url);
                for(int j=0;j<Math.min(2,found.size());j++)b.append("\n• „").append(found.get(j)).append("”");
                if(links.size()>=4)break;
            }
            return new HistoryResult(links.isEmpty()?LITERAL_HOLD+". Nie sprawdzałem całych witryn ani nie pobierałem ponownie.":b.toString(),links);
        }
        Set<String> keys = localKeys(query);
        if (keys.size() > MAX_QUERY_TERMS) return new HistoryResult(header + " " + SHORTEN, links);
        if(keys.isEmpty())return new HistoryResult(header+" Podaj konkretne hasło, np. „cennik”.",links);
        Set<String> seen=new HashSet<>();List<HistoryHit> hits=new ArrayList<>();
        for(int p=0;p<Math.min(40,anchors.size());p++){
            GroundedEvidence.Source a=anchors.get(p);if(a==null||a.url==null||a.rows==null||seen.contains(a.url))continue;
            try{PublicWeb.validate(new java.net.URI(a.url));}catch(Exception e){continue;}
            seen.add(a.url);
            List<Scored> rated = matches(a.actualRows==null?snapshot(a.rows):a.actualRows, keys, false);
            Set<String> covered = new HashSet<>();
            for (Scored item : rated) covered.addAll(item.found);
            if (covered.equals(keys)) hits.add(new HistoryHit(p, a.url, rated, keys.size(),a.actualRows==null));
        }
        if(hits.isEmpty())return new HistoryResult(header+" Nie znalazłem wszystkich haseł w zachowanych fragmentach. To nie jest przeszukanie internetu ani całych witryn.",links);
        hits.sort((x,y)->x.score!=y.score?Integer.compare(y.score,x.score):Integer.compare(x.pos,y.pos));
        StringBuilder text = new StringBuilder(header);
        for (int i = 0; i < Math.min(4, hits.size()); i++) {
            HistoryHit hit = hits.get(i);
            links.add(hit.url);
            text.append("\n[S").append(i+1).append("] ").append(hit.legacy?LEGACY_NOTE+" ":"").append("„").append(String.join("” • „", hit.rows)).append("”");
            if (hit.visible < keys.size()) {
                text.append(" (w tych fragmentach ").append(hit.visible).append("/").append(keys.size())
                    .append(" haseł, reszta w dalszej części odczytu)");
            }
        }
        text.append("\nTo zapisany odczyt, nie aktualna treść strony. Źródła odczytane przez Boba:");for(int i=0;i<links.size();i++)text.append("\n[S").append(i+1).append("] ").append(links.get(i));
        return new HistoryResult(text.toString(),links);
    }
    static boolean external(String kind,String text){
        return Arrays.asList("web","search","grounded","history_search","research","public_capture070_HOLD").contains(kind)||text.startsWith("Odczytałem publiczną stronę:")||text.startsWith("Nie udało się odczytać ")||text.startsWith("Nie udało się wyszukać informacji:")||text.startsWith("Nie udało się wyszukać w tym źródle:")||text.startsWith("Nie udało się otworzyć linku:");
    }
}
