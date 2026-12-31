package pl.localagent.ai;
import java.util.*;
public class LearnRoutine067Parity {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  check("Kontrola".equals(LearnRoutine067.request("Zapamiętaj ten plan jako Kontrola")));
  check(LearnRoutine067.request("Uruchom rutynę Kontrola")==null);
  List<String> rows=Arrays.asList("Podsumuj kolumne Cena w pliku Dane.csv","Sprawdz duplikaty kluczy w pliku Config.json");
  check(LearnRoutine067.eligible(rows).steps.size()==2);
  check(LearnRoutine067.eligible(Arrays.asList(rows.get(0),"Skasuj plik Config.json"))==null);
  check(LearnRoutine067.eligible(Arrays.asList(rows.get(0),"Oblicz SHA256 pliku Config.json z "+String.join("",Collections.nCopies(64,"a"))))==null);
  check(LearnRoutine067.eligible(Arrays.asList(rows.get(0),"Podsumuj kolumne Cena w pliku private_key.csv"))==null);
  System.out.println("PASS JVM actual plan parser: 2 valid local reads, mutation/expected hash/secret held");
 }
}
