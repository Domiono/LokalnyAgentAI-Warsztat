package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Natural chat control of disposable pending proposals, never approval or remote cancellation. */
final class PendingControl066 {
 static final String STATUS="Stan oczekujących zadań:";
 static final String NONE="Nie ma potwierdzonej bieżącej propozycji do odrzucenia. Niczego nie zmieniłem.";
 static final String HOLD="Na razie niczego nie zapisuję ani nie uruchamiam. Oczekujące propozycje pozostają dostępne.";
 static final String UNCLEAR="Nie potwierdziłem, której propozycji dotyczy „to”. Napisz „Co czeka na zatwierdzenie?”, a potem wskaż poprawkę, grupę albo zadanie GitHub.";
 static final String RUN="Zadanie GitHub już trwa lub jest odzyskiwane. Nie anulowałem go na GitHubie i nie uruchomiłem duplikatu.";
 static String request(String text){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Arrays.asList("co czeka na zatwierdzenie","co teraz czeka na zatwierdzenie","co mam zatwierdzic","czy cos czeka na zatwierdzenie","czy czekasz na moja zgode","na co teraz czekasz","pokaz oczekujace propozycje").contains(t))return "status";
  if(Arrays.asList("nie teraz","na razie nie","nie rob tego","nie zapisuj","nie zapisuj jeszcze","wstrzymaj sie","wstrzymaj te zmiane","zostaw jak jest","na razie nic nie rob").contains(t))return "hold";
  if(t.matches("(?:anuluj|odrzuc|zrezygnuj z) (?:to|tego|to zadanie|te zadanie|te propozycje)"))return "this";
  if(t.matches("(?:anuluj|odrzuc) (?:te |ta |oczekujaca |ostatnia )?(?:poprawke|zmiane|propozycje poprawki)"))return "patch";
  if(t.matches("(?:anuluj|odrzuc) (?:te |ta |oczekujaca )?grupe (?:poprawek|zmian)"))return "group";
  if(t.matches("(?:anuluj|odrzuc) (?:te |ta |oczekujace )?cofniecie(?: poprawki)?"))return "undo";
  if(t.matches("(?:anuluj|odrzuc) (?:te |ta |oczekujace )?(?:zadanie|operacje|propozycje|uruchomienie generatora)(?: na)? (?:github|githubie|zdalne|zdalna)"))return "remote";
  if(Arrays.asList("anuluj zadanie github","anuluj zadanie zdalne","odrzuc operacje github","odrzuc propozycje github").contains(t))return "remote";
  return null;
 }
 static class Entry{String type,key,label;Entry(String t,String k,String l){type=t;key=k;label=l;}}
 static class Snapshot{
  ArrayList<Entry> entries=new ArrayList<>();boolean running,dormant;
  JSONObject anchor()throws Exception{
   JSONArray rows=new JSONArray();for(Entry e:entries)rows.put(new JSONArray().put(e.type).put(e.key));rows.put(running).put(dormant);
   return new JSONObject().put("kind","pending_control066").put("snapshot066",TextWorkshop065.digest(rows.toString()));
  }
  boolean matches(JSONObject a)throws Exception{return a!=null&&"pending_control066".equals(a.optString("kind"))&&anchor().optString("snapshot066").equals(a.optString("snapshot066"));}
  String report(){
   ArrayList<String> lines=new ArrayList<>();lines.add(STATUS);for(Entry e:entries)lines.add("• "+e.label);
   if(running)lines.add("• GitHub: zadanie uruchomione albo w trakcie odzyskiwania; nie potwierdzam jego zakończenia.");
   if(dormant)lines.add("• Zapisana lokalna wersja robocza: możesz najpierw ją wznowić.");
   if(entries.isEmpty()&&!running&&!dormant)lines.add("Nie ma bieżących oczekujących propozycji.");
   lines.add("Samo sprawdzenie stanu niczego nie zapisuje ani nie uruchamia.");return String.join("\n",lines);
  }
 }
}
