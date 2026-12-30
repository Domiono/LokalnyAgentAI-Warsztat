package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
final class NaturalChat {
    static final String DEFAULT_NAME="Bob";
    static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
    static boolean identityQuestion(String text){return fold(text).matches("(?:(?:hej|czesc|witaj)[, ]+)?(?:bob(?:ie)?[, ]+)?(?:a |wiec )?(?:jak masz na imie|jak sie nazywasz|jakie masz imie|jak cie nazywac|jakie jest twoje imie)[ ?!.]*");}
    static String assignedName(String text){
        Matcher m=Pattern.compile("(?iu)^(?:od teraz )?(?:nazywasz się|nazywasz sie|nazywaj się|nazywaj sie|masz na imię|masz na imie|nadaję ci imię|nadaje ci imie|twoje imię to|twoje imie to)\\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?$").matcher(text.trim());
        if(!m.matches())m=Pattern.compile("(?iu)^(?:zmień (?:swoje )?imię na|zmien (?:swoje )?imie na|nie nazywaj się już [^,]{1,30},\\s*(?:zapamiętaj imię|od teraz nazywaj się)|nie nazywaj sie juz [^,]{1,30},\\s*(?:zapamietaj imie|od teraz nazywaj sie))\\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?$").matcher(text.trim());
        if(!m.matches())return null;String name=m.group(1).trim();return name.split("\\s+").length<=2?name:null;
    }
    static boolean writing(String text){
        return Pattern.compile("^(?:(?:teraz|a|to|prosze)[, ]+)*(?:(?:czy )?(?:mozesz|moglbys|moglabys)\\s+)?(?:napisz(?:esz|ac)?|opowiedz|uloz|wymysl|stworz|przygotuj|zredaguj)(?:\\s+(?:mi|dla mnie))?(?:\\s+na dobranoc)?\\s+(?:(?:zwykl\\w*|krotk\\w*|dlug\\w*|ladn\\w*|ciekaw\\w*|wesol\\w*|smieszn\\w*|now\\w*|kolejn\\w*|inn\\w*|oryginaln\\w*)\\s+){0,3}(?:bajk\\w*|basn\\w*|opowiadani\\w*|wiersz\\w*|historie|zyczeni\\w*|list\\b|mail\\b|e-mail\\b|wiadomosc\\b|tekst\\b|esej\\b|artykul\\b|streszczeni\\w*|opis\\b)").matcher(fold(text)).find();
    }
    static boolean writingFollowup(String text,String kind){
        if(!"writing".equals(kind))return false;
        String s=fold(text).replaceFirst("[ .?!]+$","");
        return s.matches("(?:(?:a|to|teraz|prosze)[, ]+)*(?:kontynuuj(?: (?:to|tekst|historie|bajke))?|ciag dalszy|co bylo dalej|co dalej|jeszcze jedna|jeszcze jeden|napisz (?:mi )?(?:jeszcze jedna|jeszcze jeden|kolejna|dluzsza|krotsza|inaczej|od nowa)|(?:skroc|rozwin|wydluz|przeredaguj|popraw|zmien)(?: (?:to|tekst|bajke|opowiadanie|historie|wiersz|opis|list))?|bardziej (?:szczegolowo|zabawnie|wesolo|naturalnie)|krocej|dluzej)");
    }
}
