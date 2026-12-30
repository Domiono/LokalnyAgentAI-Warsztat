package pl.localagent.ai;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Local marker review. Does not modify files, execute Git, or edit the index. */
final class MergeReview059 {
    private static final Pattern MARK = Pattern.compile("(<{7}|\\|{7}|={7}|>{7})(?:[ \\t][^\\r\\n]*)?");
    private static final Pattern SUSPECT = Pattern.compile("^[ \\t]*(?:<{7}|\\|{7}|={7}|>{7})");
    private static final String FILE = "([a-zA-Z0-9_./-]{1,160}\\.json)";
    private static final Pattern CHECK = Pattern.compile("(?iu)(?:sprawdź|sprawdz|porównaj|porownaj|pokaz|pokaż) (?:strony )?konflikt(?:u)?(?: git)? w (?:pliku )?"
            + FILE + "[.!?]?");
    private static final Pattern CHOOSE = Pattern.compile("(?iu)(?:rozwiąż|rozwiaz) konflikt(?: git)? w (?:pliku )?"
            + FILE + "[,]? (?:zachowaj|wybierz) (górną|gorna|dolną|dolna)(?: (?:wersję|wersje|stronę|strone))?[.!?]?");
    static final String REFUSED = "Nie przygotowałem poprawki. Potrzebuję jednego kompletnego konfliktu Git "
            + "i poprawnego JSON po wyborze strony. Plik pozostał bez zmian.";

    static final class Request {
        final String action, path;
        Request(String action, String path) { this.action=action; this.path=path; }
    }

    static Request request(String text) {
        if (text == null || text.length() > 250) return null;
        text=text.trim();
        String t=ChatProtocol.folded(text).replaceFirst("(?<![ .!?])[ .!?]+$","");
        if (t.matches("(?:znajdz|sprawdz|pokaz) (?:nierozwiazane )?konflikty (?:git|scalania)(?: w projekcie)?"))
            return new Request("scan",null);
        Matcher check=CHECK.matcher(text);
        if (check.matches()) return new Request("check",check.group(1));
        Matcher choice=CHOOSE.matcher(text);
        if (!choice.matches()) return null;
        return new Request(ChatProtocol.folded(choice.group(2)).equals("gorna") ? "top" : "bottom",choice.group(1));
    }

    static final class Scan {
        int count, first=-1, base=-1, middle=-1, last=-1;
        boolean broken;
    }

    static Scan analyze(String source) throws IOException {
        if (source.getBytes(StandardCharsets.UTF_8).length>80000 || source.indexOf(0)>=0)
            throw new IOException("Niepoprawny tekst.");
        String[] rows=source.split("\n",-1);
        Scan result=new Scan();
        int start=-1,base=-1,middle=-1;
        for(int i=0;i<rows.length;i++) {
            String line=rows[i];
            if(line.endsWith("\r"))line=line.substring(0,line.length()-1);
            if(!SUSPECT.matcher(line).find())continue;
            if(start<0 && line.startsWith("======="))continue; // Markdown underline.
            Matcher match=MARK.matcher(line);
            if(!match.matches()){result.broken=true;continue;}
            char token=line.charAt(0);
            if(token=='<' && start<0) start=i;
            else if(token=='|' && start>=0 && middle<0 && base<0) base=i;
            else if(token=='=' && start>=0 && middle<0 && line.equals("=======")) middle=i;
            else if(token=='>' && middle>=0) {
                if(result.count++==0) {
                    result.first=start;
                    result.base=base;
                    result.middle=middle;
                    result.last=i;
                }
                start=base=middle=-1;
            } else result.broken=true;
        }
        result.broken |= start>=0;
        return result;
    }

    static String report(ProjectAudit052.Scan files) {
        int checked=0,total=0,broken=0,failed=files.failed;
        List<String> details=new ArrayList<>();
        for(Map.Entry<String,byte[]> file:files.rows.entrySet()) {
            Scan found;
            try {
                String s=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(file.getValue())).toString();
                found=analyze(s.startsWith("\ufeff")?s.substring(1):s);
            } catch(IOException ex){failed++;continue;}
            checked++;
            total+=found.count;
            if(found.broken)broken++;
            if(found.count==0 && !found.broken)continue;
            String detail=found.count>0?"wiersz "+(found.first+1)+", bloki "+found.count:"";
            if(found.broken)detail+=(detail.isEmpty()?"":", ")+"niespójne znaczniki";
            details.add("• "+ProjectAudit052.label(file.getKey())+" — "+detail);
        }
        StringBuilder out=new StringBuilder("Konflikty Git. Pełne bloki: "+total+". Pliki z niespójnymi znacznikami: "+broken
                +".\nSprawdziłem "+checked+" plików. Nieodczytane: "+failed+".");
        for (String line:details.subList(0, Math.min(8,details.size()))) out.append("\n").append(line);
        if(files.limited||failed>0||details.size()>8)
            out.append("\nWynik częściowy. Limit to 40 plików, 2 MB i 8 pozycji na liście.");
        return out.append("\nSprawdziłem tekstowe znaczniki. Nie zmieniłem plików ani indeksu Git.").toString();
    }

    static final class Review {
        final String top,bottom;
        final Scan scan;
        Review(String source) throws IOException {
            scan=analyze(source);
            if(scan.count!=1 || scan.broken || source.replace("\r\n","").contains("\r"))
                throw new IOException("Niepełny lub niejednoznaczny konflikt.");
            String[] lines=source.split("\n",-1);
            top=candidate(lines,scan,scan.first+1,scan.base>=0?scan.base:scan.middle);
            bottom=candidate(lines,scan,scan.middle+1,scan.last);
        }

        private String candidate(String[] rows,Scan range,int from,int to) {
            StringBuilder value=new StringBuilder();
            boolean join=false;
            for(int i=0;i<rows.length;i++){
                if(i>=range.first && i<=range.last && !(i>=from && i<to))continue;
                if(SUSPECT.matcher(rows[i]).find())return null;
                if(join)value.append('\n');
                value.append(rows[i]);join=true;
            }
            if(value.length()>0 && value.charAt(value.length()-1)=='\r')value.setLength(value.length()-1);
            String next=value.toString();
            StaticCheck051.Json json=new StaticCheck051.Json(next);
            json.countDuplicates=true;
            try { json.parse(); } catch(IOException ex) { return null; }
            return json.duplicates==0 ? next : null;
        }

        String summary(String path) {
            return "Konflikt w "+path+", wiersze "+(scan.first+1)+"–"+(scan.last+1)
                    +". Górna wersja: "+(top!=null?"poprawny JSON":"błąd JSON")
                    +". Dolna wersja: "+(bottom!=null?"poprawny JSON":"błąd JSON")
                    +". Nie wybrałem strony ani nie zapisałem zmian.";
        }
    }
}
