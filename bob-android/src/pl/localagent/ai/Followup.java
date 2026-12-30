package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
/** Bounded references, no model output or history text can authorize a write. */
final class Followup {
    static String folded(String text) {
        return Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();
    }
    static String normalize(String text) {
        return folded(text).replaceFirst("(?<![ .!?])[ .!?]+$","").replaceFirst("^(?:(?:ok|dobrze|to|teraz|prosze)[, ]+)+","");
    }
    static boolean resumePatch(String text){return normalize(text).matches("(?:wroc do|wznow|przywroc) (?:ostatniej poprawki|ostatnia poprawke|poprawke)");}
    static boolean repairCheck(String text) {
        return normalize(text).matches("(?:popraw|napraw) (?:to|ten blad|ten problem)|(?:sprawdz|przeanalizuj)(?: to)? (?:jeszcze raz|ponownie)|sprawdz to");
    }
    static boolean explainPatch(String text){return normalize(text).matches("co sie zmienilo(?:[.? !]+wyjasnij krotko)?|co zmieniles|co poprawiles|co dokladnie zmieniles");}
    static int materialSize(String text) {
        Matcher m=Pattern.compile("(?:(?:zrob|wygeneruj|stworz)(?: (?:to|taka sama|taki sam))? )?(?:w |na )?(256|512|1024)(?:\\s*[x×]\\s*\\1)?(?: px)?").matcher(normalize(text));
        return m.matches()?Integer.parseInt(m.group(1)):0;
    }
    static String patchStatus(String old,String next,String current,boolean pending) {
        if(current.equals(next))return "saved";
        if(!current.equals(old))return "changed";
        return pending?"pending":"missing";
    }
}
