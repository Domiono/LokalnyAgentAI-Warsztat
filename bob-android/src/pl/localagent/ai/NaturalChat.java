package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
final class NaturalChat {
    static final String DEFAULT_NAME="Bob";
    static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    private static final Pattern IDENTITY = Pattern.compile(
        "(?:(?:hej|czesc|witaj)[, ]+)?(?:bob(?:ie)?[, ]+)?(?:prosze[, ]+)?(?:a |wiec )?(?:jak (?:ty )?masz na imie|jak (?:ty )?sie nazywasz|jakie masz imie|jak cie nazywac|jakie jest twoje imie)[ ?!.]*");

    static boolean identityQuestion(String text) {
        return text != null && text.length() <= 160 && IDENTITY.matcher(fold(text).replaceAll("\\s+", " ")).matches();
    }
    static String assignedName(String text){
        Matcher m=Pattern.compile("(?iu)^(?:od teraz )?(?:nazywasz się|nazywasz sie|nazywaj się|nazywaj sie|masz na imię|masz na imie|nadaję ci imię|nadaje ci imie|twoje imię to|twoje imie to)\\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?$").matcher(text.trim());
        if(!m.matches())m=Pattern.compile("(?iu)^(?:zmień (?:swoje )?imię na|zmien (?:swoje )?imie na|nie nazywaj się już [^,]{1,30},\\s*(?:zapamiętaj imię|od teraz nazywaj się)|nie nazywaj sie juz [^,]{1,30},\\s*(?:zapamietaj imie|od teraz nazywaj sie))\\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?$").matcher(text.trim());
        if(!m.matches())return null;String name=m.group(1).trim();return name.split("\\s+").length<=2?name:null;
    }
    // Match the requested output rather than a word in the subject. For example,
    // "Napisz funkcję zwracającą tekst" remains a programming request.
    private static final Pattern POLITE = Pattern.compile(
        "^(?:(?:hej|czesc|witaj|bob|bobie|teraz|a|to|prosze) ){0,5}(?:(?:czy )?(?:mozesz|moglbys|"
        + "moglabys|dasz rade|zechcesz|pomoz mi) )?(?:(?:mi|dla mnie|prosze) )?");
    private static final Pattern WRITE = Pattern.compile(
        "^(?:napisz|napiszesz|napisac|opowiedz|opowiedziec|uloz|ulozyc|wymysl|wymyslic|stworz|"
        + "stworzyc|przygotuj|przygotowac|zredaguj|zredagowac|przeredaguj|sformuluj) ");
    private static final String COUNT =
        "(?:[1-9][0-9]{0,2}|jedno|jedna|jeden|jednym|jednej|dwa|dwie|dwoch|trzy|trzech|cztery|"
        + "czterech|piec|pieciu|szesc|szesciu|siedem|siedmiu|osiem|osmiu|dziewiec|dziewieciu|"
        + "dziesiec|dziesieciu|jedenascie|jedenastu|dwanascie|dwunastu|trzynascie|trzynastu|"
        + "czternascie|czternastu|pietnascie|pietnastu|szesnascie|szesnastu|siedemnascie|siedemnastu|"
        + "osiemnascie|osiemnastu|dziewietnascie|dziewietnastu|dwadziescia|dwudziestu|kilka|"
        + "kilku|pare|paru)";
    private static final String LENGTH =
        "(?:(?:w|do|na) )?(?:(?:tylko|maksymalnie|dokladnie|co najwyzej|najwyzej|nie wiecej niz) )?"
        + COUNT
        + " (?:slowach|slowie|slowo|slow|slowa|zdaniu|zdaniach|zdan|zdania|zdanie)";
    private static final Pattern MODIFIER = Pattern.compile(
        "^(?:(?:w|na|do|nie wiecej niz|co najwyzej) "
        + COUNT
        + " (?:slowach|slowie|slow|slowa|slowo|zdaniu|zdaniach)|(?:mi|dla mnie|prosze|na dobranoc|"
        + "po polsku|tylko|dokladnie|jeszcze|bardzo|do|maksymalnie|co najwyzej|najwyzej|nie wiecej niz|"
        + "krotko|zwiezle|troche|lub|albo|i|prosto)|(?:zwykl|krotk|dlug|ladn|ciekaw|wesol|smieszn|"
        + "now|kolejn|inn|oryginaln|prost|zwiezl|zabawn|formaln|nieformaln|uprzejm|zrozumial|"
        + "reklamow|spokojn|przyjazn|rzeczow|profesjonaln|kreatywn|grzeczn|neutraln|naturaln)[a-z]{0,6}|"
        + COUNT
        + ") ");
    private static final Pattern OUTPUT = Pattern.compile(
        "^(?:(?:slowo|slowa|slow)(?=$|[.]| (?:o|na temat|opisujace|dotyczace) )|zdanie|zdania|"
        + "zdan|bajk[a-z]*|basn[a-z]*|opowiadani[a-z]*|historyjk[a-z]*|wiersz[a-z]*|historie|"
        + "zyczeni[a-z]*|list|mail|e-mail|maila|e-maila|sms|wiadomosc|tekst|esej|artykul|streszczeni[a-z]*|"
        + "opis|poradnik|notatke|haslo reklamowe|slogan|zaproszenie|ogloszenie|podziekowanie|"
        + "odpowiedz na (?:mail|maila|e-mail|e-maila|wiadomosc)|podpis pod zdjeciem|dialog|akapit|"
        + "akapity|akapitow|opowiesc|podsumowanie|recenzje)(?=$| |\\. |\\.$)");
    private static final Pattern WRITE_DESTINATION = Pattern.compile(
        "(?:^| )(?:do pliku|w pliku|zapisz w|zapisz jako|zapisz do|wstaw do pliku|i (?:zapisz|"
        + "uruchom|wykonaj|wyslij|opublikuj|skomituj)|wiersz[a-z]* (?:kodu|polecen|w kodzie|"
        + "[0-9]+))(?= |$)");
    private static final Pattern REVISION = Pattern.compile(
        "(?:(?:jeszcze|poprosze|prosze|napisz|odpowiedz|przepisz|zrob|to|bardziej|ale) ){0,4}(?:krocej|"
        + "zwiezlej|dluzej|prosciej|inaczej|formalnie|swobodnie|naturalnie|szczegolowo|zabawnie|"
        + "wesolo|bez wstepu|bez naglowka|od nowa|(?:(?:krocej|zwiezlej|skroc(?: to)?|zmien (?:tekst|"
        + "tresc) na|stresc to) )?"
        + LENGTH
        + ")(?: prosze)?");
    private static final Pattern DESCRIBE = Pattern.compile(
        "(?:opisz|scharakteryzuj) .{1,160} (?:w|na|do|tylko|dokladnie|maksymalnie) "
        + LENGTH);
    private static final Pattern SOURCE = Pattern.compile(
        "[/\\\\.@]|(?:^| )(?:to|ten|te|ta|plik[a-z]*|kod[a-z]*|funkcj[a-z]*|narzedzi[a-z]*|aplikacj[a-z]*|"
        + "komend[a-z]*|zadani[a-z]*|tekstur[a-z]*|obraz[a-z]*|zdjec[a-z]*|model[a-z]*|projekt[a-z]*|"
        + "wynik[a-z]*|github[a-z]*|internet[a-z]*|link[a-z]*|stron[a-z]*|dzis|dzisiaj|aktualn[a-z]*)(?: |"
        + "$)");
    private static final Pattern CONTINUE = Pattern.compile(
        "(?:kontynuuj(?: (?:to|tekst|historie|bajke|opowiadanie))?|ciag dalszy|co bylo dalej|"
        + "co dalej|jeszcze jedna|jeszcze jeden|napisz (?:mi )?(?:jeszcze jedna|jeszcze jeden|"
        + "kolejna|dluzsza|krotsza)|(?:skroc|rozwin|wydluz|przeredaguj|popraw|zmien)(?: (?:to|"
        + "tekst|bajke|opowiadanie|historie|wiersz|opis|list|zdanie|wiadomosc))?)");

    private static String writingBody(String text) {
        if (text == null || text.isEmpty() || text.length() > 8000) return "";
        String clean = fold(text).replaceAll("[\\s,:;!?]+", " ").trim().replaceAll("^[ .]+|[ .]+$", "");
        return POLITE.matcher(clean).replaceFirst("");
    }

    static boolean writing(String text) {
        String body = writingBody(text);
        if (body.isEmpty() || WRITE_DESTINATION.matcher(body).find()) return false;
        Matcher verb = WRITE.matcher(body);
        // A second sentence may specify the length. Preserve dots inside filenames.
        String description = body.replace(". ", " ");
        if (DESCRIBE.matcher(description).matches() && !SOURCE.matcher(description).find()) return true;
        if (!verb.find()) return Pattern.compile(
                "^(?:opisz|stresc|sparafrazuj) (?:mi )?(?:ten |te |ponizszy )?(?:tekst|zdanie|wiadomosc|akapit)(?: |$)"
        ).matcher(body).find();
        String rest = body.substring(verb.end());
        if (verb.group().matches("napis(?:z|zesz|ac) ") && rest.matches("(?:mi )?(?:cos )?o .*")) return true;
        // Bound the number of modifiers instead of nesting repeated patterns.
        for (int i = 0; i < 10; i++) {
            if (rest.startsWith("o ") && verb.group().matches("napis(?:z|zesz|ac) ")) return true;
            if (OUTPUT.matcher(rest).find()) return true;
            Matcher mod = MODIFIER.matcher(rest);
            if (!mod.find()) break;
            rest = rest.substring(mod.end());
        }
        return false;
    }

    static boolean writingFollowup(String text, String kind) {
        if (!"writing".equals(kind)) return false;
        String body = writingBody(text).replace(". ", " ");
        return REVISION.matcher(body).matches() || CONTINUE.matcher(body).matches();
    }
}
