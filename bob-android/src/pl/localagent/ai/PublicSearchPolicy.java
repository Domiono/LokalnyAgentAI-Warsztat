package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
final class PublicSearchPolicy {
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    private static final Pattern ACTION=Pattern.compile("(?iu)^(?:(?:teraz|a teraz|proszę|prosze|to)[, ]+)*(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys)\\s+)?(?:sprawdź|sprawdz|znajdź|znajdz|wyszukaj|poszukaj|szukaj|sprawdzić|sprawdzic|znaleźć|znalezc|wyszukać|wyszukac|poszukać|poszukac)(?:\\s+mi)?\\s+");
    private static final Pattern SOURCE=Pattern.compile("(?iu)\\b(?:w|na)\\s+(wikipedii|githubie|github|stack\\s*overflow|internecie|sieci)\\b");
    static String[] explicitSource(String text){
        if(text==null)return null;
        String t=text.trim();Matcher action=ACTION.matcher(t);if(!action.find())return null;
        String body=t.substring(action.end());Matcher m=SOURCE.matcher(body);if(!m.find())return null;
        int from=m.start(),to=m.end();String key=m.group(1).toLowerCase(Locale.ROOT);if(m.find())return null;
        String q=(body.substring(0,from)+" "+body.substring(to)).replaceAll("^[ ,.!?:;-]+|[ ,.!?:;-]+$","");
        q=q.replaceFirst("(?iu)[,;]\\s*(?:podaj|pokaż|pokaz)\\s+(?:mi\\s+)?(?:linki?|źródła|zrodla|repozytori(?:um|a))\\s*[.!?]*$","");
        q=q.replaceAll("\\s+"," ").replaceAll("^[ ,.!?:;-]+|[ ,.!?:;-]+$","");
        return new String[]{key.equals("wikipedii")?"wiki":key.startsWith("github")?"github":key.startsWith("stack")?"stack":"web",q};
    }
    static boolean ambiguousSource(String text){if(text==null)return false;Matcher a=ACTION.matcher(text.trim());if(!a.find())return false;Matcher m=SOURCE.matcher(text.trim().substring(a.end()));return m.find()&&m.find();}
    static String queryFromText(String text){String[] r=explicitSource(text);return r!=null&&"web".equals(r[0])?r[1]:null;}
    static String[] specializedQuery(String text){String[] r=explicitSource(text);return r!=null&&!"web".equals(r[0])?r:null;}
    static String fallbackScope(String q){
        String t=fold(q);return Pattern.compile("\\b(?:github|git|repozytori\\w*|godot|blender|python|java|programowani\\w*|kod|documentation|dokumentacj\\w*)\\b").matcher(t).find()?"github":"wiki";
    }
    static String check(String query)throws java.io.IOException{
        if(query==null||query.trim().length()<2||query.trim().length()>300)throw new java.io.IOException("Wpisz publiczne hasło do wyszukania (2–300 znaków).");
        String q=query.replaceAll("\\s+"," ").trim(),t=fold(q);
        if(Pattern.compile("(?i)(?:\\bpesel\\b|\\bhaslo\\b|\\bpassword\\b|\\btoken\\b|\\bapi.key\\b|\\b\\d{11}\\b|\\b(?:ghp_|github_pat_|tvly-)[\\w-]+|[\\w.+-]+@[\\w.-]+\\.[a-z]{2,})").matcher(t).find())
            throw new java.io.IOException("Nie wysyłam haseł, tokenów ani prywatnych identyfikatorów do wyszukiwarki.");
        return q;
    }
}
