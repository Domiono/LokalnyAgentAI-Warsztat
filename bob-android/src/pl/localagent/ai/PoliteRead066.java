package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Normalize affirmative Polish speech-act envelopes only, not tool arguments. */
final class PoliteRead066{
 static final String HOLD="Rozpoznałem prośbę o odczyt połączoną z dodatkową zmianą lub uruchomieniem. Na razie niczego nie wykonuję. Podaj osobno sprawdzenie, a potem zmianę.";
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:(?:hej|cześć|czesc|bob|bobie|pracusiu|asystencie)[, ]+){0,3}(?:(?:czy\\s+)?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|dałbyś\\s+radę|dalbys\\s+rade|dasz\\s+radę|dasz\\s+rade|uda\\s+ci\\s+się|uda\\s+ci\\s+sie|dałoby\\s+się|daloby\\s+sie|da\\s+się|da\\s+sie)\\s+(?:(?:mi|dla\\s+mnie|proszę|prosze)\\s+){0,3}|(?:proszę|prosze)(?:\\s+cię|\\s+cie)?[, :]+|(?:mam\\s+prośbę|mam\\s+prosbe)[, :]+|(?:chciałbym|chcialbym|chciałabym|chcialabym|chcę|chce|zależy\\s+mi|zalezy\\s+mi|potrzebuję|potrzebuje)[, ]+(?:żebyś|zebys|abyś|abys|byś|bys)[, ]+|(?:byłbym\\s+wdzięczny|bylbym\\s+wdzieczny|byłabym\\s+wdzięczna|bylabym\\s+wdzieczna)[, ]+(?:gdybyś|gdybys)[, ]+)");
 static final Pattern WORD=Pattern.compile("(?iu)^([a-ząćęłńóśźż]+)(?=\\s|,|:|$)");
 static final Pattern MIXED=Pattern.compile("(?:[;,]|\\b(?:i|oraz|potem|nastepnie|a\\s+potem|pozniej)\\b)\\s*(?:od\\s+razu\\s+|tez\\s+|takze\\s+|prosze\\s+)*(?:zapisz|zapisac|zapisal|zapisala|zapisuj|zmien|zmienic|zmienil|zmienila|zmieniaj|napraw|naprawic|naprawil|naprawila|naprawiaj|popraw|poprawic|poprawil|poprawila|poprawiaj|usun|usunac|usunal|usunela|usuwaj|skasuj|skasowac|skasowal|skasowala|nadpisz|nadpisac|nadpisal|nadpisala|nadpisuj|dodaj|dodac|dodal|dodala|utworz|utworzyc|utworzyl|utworzyla|wygeneruj|wygenerowac|wygenerowal|wygenerowala|stworz|stworzyc|stworzyl|stworzyla|uruchom|uruchomic|uruchomil|uruchomila|uruchamiaj|wykonaj|wykonac|wykonal|wykonala|wyslij|wyslac|wyslal|wyslala|opublikuj|opublikowac|opublikowal|opublikowala|wdroz|wdrozyc|wdrozyl|wdrozyla|zrob|zrobic|zrobil|zrobila|zatwierdz|zatwierdzic|zatwierdzil|zatwierdzila|zacommituj|skomituj|commit|push)(?=\\s|$|[?!])");
 static final String[][] VERBS={{"Sprawdź","sprawdzić","sprawdził","sprawdziła","sprawdź"},{"Przeanalizuj","przeanalizować","przeanalizował","przeanalizowała","przeanalizuj"},{"Oceń","ocenić","ocenił","oceniła","oceń"},{"Porównaj","porównać","porównał","porównała","porównaj"},{"Zestaw","zestawić","zestawił","zestawiła","zestaw"},{"Podsumuj","podsumować","podsumował","podsumowała","podsumuj"},{"Pokaż","pokazać","pokazał","pokazała","pokaż"},{"Znajdź","znaleźć","znalazł","znalazła","znajdź"},{"Oblicz","obliczyć","obliczył","obliczyła","oblicz"},{"Policz","policzyć","policzył","policzyła","policz"},{"Przelicz","przeliczyć","przeliczył","przeliczyła","przelicz"}};
 static final Map<String,String> LOOKUP=new HashMap<>();static{for(String[] row:VERBS)for(int i=1;i<row.length;i++)LOOKUP.put(NaturalChat.fold(row[i]),row[0]);}
 static class Normalized{String text;boolean hold;Normalized(String t,boolean h){text=t;hold=h;}}
 static Normalized normalize(String text){
  if(text==null||text.length()>350||text.contains("\n")||text.contains("\r"))return new Normalized(text,false);
  String s=text.trim();Matcher m=PREFIX.matcher(s);if(!m.find())return new Normalized(PoliteRead063.canonical(text),false);
  String tail=s.substring(m.end());Matcher v=WORD.matcher(tail);if(!v.find())return new Normalized(text,false);
  String verb=NaturalChat.fold(v.group(1)),target=LOOKUP.get(verb);
  if(target==null){
   if(Arrays.asList("powiedziec","powiedzial","powiedziala","powiedz").contains(verb)){
    String rest=tail.substring(v.end()).replaceFirst("^[ ,:]+","");
    if(Pattern.compile("(?iu)^(?:mi\\s+)?(?:jaki[e]?|jaką|jaka|ile|czy)\\s+").matcher(rest).find()){
     rest=rest.replaceFirst("(?iu)^mi\\s+","");if(MIXED.matcher(NaturalChat.fold(rest)).find())return new Normalized(text,true);return new Normalized(rest,false);
    }
   }return new Normalized(text,false);
  }
  String rest=tail.substring(v.end());
  if(MIXED.matcher(NaturalChat.fold(rest)).find())return new Normalized(text,true);
  if(rest.contains(";")||Pattern.compile("(?iu)\\b(?:gdybym|gdyby|hipotetycznie|cytuję|cytuje|przykładowo|przykladowo)\\b").matcher(rest).find()||rest.trim().isEmpty())return new Normalized(text,false);
  String candidate=(target+rest).replaceFirst("(?iu),\\s*(?:proszę|prosze|jeśli możesz|jesli mozesz)\\s*[.!?]?$","").trim();
  return new Normalized(candidate,false);
 }
}
