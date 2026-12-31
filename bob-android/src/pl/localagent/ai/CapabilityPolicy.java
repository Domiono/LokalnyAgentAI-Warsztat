package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
final class CapabilityPolicy {
    private static String fold(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceFirst("(?<![ ?!.])[ ?!.]+$","");}
    static String kind(String text){
        String t=fold(text);
        if(t.matches("(?:(?:a|to|wiec) )?(?:co (?:potrafisz|umiesz|mozesz)(?: robic| zrobic)?|jakie masz mozliwosci|w czym mozesz pomoc|co umiesz robic)"))return "general";
        if(t.matches("(?:czy )?(?:potrafisz|umiesz|mozesz) (?:programowac|naprawiac kod|pisac kod|tworzyc programy|kodowac|poprawiac aplikacje)"))return "code";
        if(t.matches("(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:realistyczne )?(?:zdjecia|obrazy|fotografie)"))return "photo";
        if(t.matches("(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:modele 3d|modele przestrzenne)"))return "model";
        if(t.matches("(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:tekstury|materialy pbr)"))return "material";
        if(t.matches("(?:czy )?(?:jestes polaczony z githubem|masz dostep do githuba|github jest polaczony)"))return "github";
        if(t.matches("(?:czy )?(?:dziala(?: juz)? model(?: tekstowy)?|model(?: tekstowy)? dziala|rozmowa dziala)"))return "engine";
        return null;
    }
    static String answer(String topic,boolean present,boolean running,boolean preview,boolean repo,boolean auto){
        String engine=running?"Model tekstowy jest uruchomiony lokalnie.":present?"Model jest zapisany, ale nie jest uruchomiony.":"Model tekstowy nie jest pobrany ani uruchomiony.";
        String start=" Kliknij Włącz rozmowę.";
        String online=repo?"Wybrano warsztat GitHub. Nie sprawdzałem teraz połączenia.":"GitHub nie jest połączony. Nadaj dostęp w ustawieniach warsztatu.";
        if("engine".equals(topic))return engine+(preview?" Wybrany model to profil wyłącznie do prób rozmowy.":"")+(!running?start:"");
        if("github".equals(topic))return online+(repo&&auto?" Automatyczne zadania warsztatu są włączone w wybranym zakresie.":"");
        if("material".equals(topic))return "Tak. Mogę lokalnie tworzyć tekstury PBR, np. cegłę, beton i drewno, z czterema mapami. Nie potrzebuję do tego modelu tekstowego ani GitHuba.";
        if("photo".equals(topic))return "Mogę przygotować zadanie generatora zdjęć w warsztacie GitHub i pokazać zweryfikowany wynik w czacie. "+online;
        if("model".equals(topic)){
            if(preview)return "Mogę lokalnie tworzyć proste własne modele GLB z części, także stół z opisu wymiarów i kolorów, oraz pokazać uproszczony podgląd bez GitHuba. Złożone dowolne modele nie są jeszcze obsługiwane. Realistyczny render wymaga dodatkowego narzędzia. "+online;
            return "Mogę lokalnie tworzyć proste własne modele GLB z części i wybranych opisów, a także przygotować zadanie dla Blendera. Złożone dowolne modele nie są jeszcze obsługiwane. "+(!running?engine+start+" ":"")+online;
        }
        if("code".equals(topic)){
            if(preview)return "Tak. Opisz problem i wybierz folder projektu. Kilka rozpoznanych prostych usterek poprawiam bez modelu. Jeśli potrzebny jest Qwen Coder 7B, użyję go tymczasowo, o ile jest zapisany i mieści się w RAM-ie. Bielik pozostanie modelem rozmowy. Zmiany tylko do przeglądu.";
            if(!running)return "Mogę odczytywać i wyszukiwać pliki wybranego projektu bez modelu. Do analizy kodu i przygotowania poprawek aplikacja potrzebuje modelu tekstowego. "+engine+start;
            return "Mogę analizować wybrany projekt i przygotować poprawki do zatwierdzenia. "+engine;
        }
        if(preview)return "Rozmawiam, odczytuję strony i wybrane pliki, tworzę tekstury PBR oraz przygotowuję zdjęcia i proste modele 3D. Do analizy kodu mogę tymczasowo uruchomić profil programistyczny, o ile jest zapisany i mieści się w RAM-ie. "+online;
        return "Mogę rozmawiać po polsku, analizować kod, proponować zmiany, czytać publiczne strony, tworzyć tekstury PBR i zlecać zdjęcia lub proste modele 3D. "+engine+(!running?start:"")+" "+online;
    }
}
