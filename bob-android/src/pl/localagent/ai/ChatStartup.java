package pl.localagent.ai;

/** Determines when a user message needs the local text model. Setup questions
 * and fixed non-text tools remain usable without it. */
final class ChatStartup {
    static boolean needsModel(String intent){
        return !("image".equals(intent)||"image_real".equals(intent)||"material".equals(intent)||"status".equals(intent)||"confirm_hint".equals(intent)||"photo_clarify".equals(intent));
    }
    static String help(String text,boolean modelPresent,boolean running){
        String t=ChatProtocol.folded(text).trim();
        if(t.matches("^(co (potrafisz|umiesz|mozesz)( robic| zrobic)?|jakie masz mozliwosci)[ ?!.]*$"))
            return "Potrafię rozmawiać po polsku, analizować kod i proponować poprawki, tworzyć tekstury oraz zlecać zdjęcia i modele 3D."+(running?"":" Aby rozmawiać swobodnie, użyj przycisku Włącz rozmowę.");
        if(!running&&t.matches("^(jak( (uruchomic|wlaczyc)( (model|silnik|rozmowe))?)?|uruchom (model|silnik|rozmowe)|wlacz rozmowe)[ ?!.]*$"))
            return modelPresent?"Kliknij Włącz rozmowę pod polem wiadomości. Uruchomię model.":"Kliknij Włącz rozmowę pod polem wiadomości i zatwierdź pobranie modelu (2,1 GB). Resztę zrobię sam.";
        return null;
    }
    static boolean shouldReplay(String requested,String current){return requested!=null&&!requested.isEmpty()&&requested.equals(current);}
}
