package pl.localagent.ai;

import java.math.BigDecimal;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Only compares existing profiles. No automatic download, load or profile switch. */
final class ModelBudget059 {
    static final long GIB=1L<<30;
    static final long GB=1000000000L;
    static final String RELEASED="Zatrzymałem lokalny model. Plik i rozmowa pozostały na miejscu. "
            +"Uruchomię model ponownie, gdy będzie potrzebny.";
    static final String IDLE="Lokalny model jest już wyłączony. Pliki i rozmowa pozostały na miejscu.";
    static final class Request {
        final String action;
        final long amount;
        Request(String action,long amount){this.action=action;this.amount=amount;}
    }
    private static final Pattern ASK=Pattern.compile("(?:(?:porownaj modele|co uruchomie|jaki model (?:sie zmiesci|wybrac)) "
            +"(?:przy|z|na)|mam) ([0-9]{1,3}(?:[.,][0-9]{1,3})?) *(gb|gib)"
            +"(?: wolnego)? ram(?:-?u)?(?:[, ?]+(?:co uruchomie|jaki model wybrac|co sie zmiesci))?");
    static Request request(String text) {
        if(text==null || text.length()>140)return null;
        String t=ChatProtocol.folded(text).trim().replaceAll("\\s+"," ").replaceFirst("(?<![ .?!])[ .?!]+$","")
                .replaceFirst("^(?:bob,? |prosze )+","");
        switch(t){
            case "zwolnij model z ram": case "zwolnij model z ram-u": case "zwolnij ram modelu":
            case "wylacz lokalny model":case "zatrzymaj model rozmowy":
                return new Request("release",0);
            case "porownaj modele":case "porownaj modele pod katem ram":case "jaki model sie zmiesci":
            case "ktory model zmiesci sie w ram":case "ile ram potrzeba na modele":
                return new Request("compare",0);
            default: break;
        }
        Matcher m=ASK.matcher(t);
        if(!m.matches())return null;
        BigDecimal n=new BigDecimal(m.group(1).replace(',','.'));
        long bytes=n.multiply(BigDecimal.valueOf(m.group(2).equals("gb")?GB:GIB)).longValue();
        return new Request(bytes>0?"compare":"invalid",bytes);
    }

    private static void line(StringBuilder out,String label,ModelProfiles profile,long bytes){
        long need=ModelProfiles.estimatedRam(profile.size),gap=bytes-need;
        String display = gap!=0 && Math.abs(gap)<GIB/100.0 ? "<0.01"
                : String.format(Locale.ROOT,"%.2f", Math.abs(gap)/(double)GIB);
        out.append(String.format(Locale.ROOT,"\n• %s · ok. %.2f GiB, %s %s GiB.",label,
                need/(double)GIB,gap>=0?"zapas":"brakuje",display));
    }

    static String summary(long bytes,boolean hypothetical,boolean running){
        if(bytes<=0)return "Nie odczytałem dostępnego RAM-u. Mogę policzyć przykład, np. „Co uruchomię przy 5 GB RAM?”.";
        StringBuilder out=new StringBuilder(hypothetical?"Symulacja":"Odczyt systemu");
        out.append(String.format(Locale.ROOT," · %.2f GB (%.2f GiB) wolnego RAM-u.",bytes/(double)GB,bytes/(double)GIB));
        if(running && !hypothetical)
            out.append("\nSilnik już pracuje. Porównuję pozostały RAM. Po zatrzymaniu odczyt będzie inny.");
        line(out,"Bielik 1,5B · rozmowa",ModelProfiles.BIELIK_SMALL,bytes);
        line(out,"Qwen3 4B · rozmowa",ModelProfiles.FOUR,bytes);
        line(out,"Bielik 4,5B Q4 · rozmowa",ModelProfiles.BIELIK_COMPACT,bytes);
        line(out,"Qwen3 4B · kodowanie",ModelProfiles.CODE_FOUR,bytes);
        line(out,"Qwen Coder 7B · kodowanie",ModelProfiles.SEVEN,bytes);
        if(bytes<ModelProfiles.estimatedRam(ModelProfiles.CODE_FOUR.size))
            out.append("\nDo kontroli projektu bez dużego modelu wpisz „Sprawdź składnię projektu”.");
        return out.append("\nTo szacunki dla jednego modelu. Nie pobrałem ani nie uruchomiłem modelu.").toString();
    }
}
