package pl.localagent.ai;
import java.util.*;
public class PortableRoutines067Parity {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  check(Arrays.equals(PortableRoutines067.request("Wyeksportuj rutyny projektu do pliku BobRutyny.json"),new String[]{"export","BobRutyny.json"}));
  check(PortableRoutines067.request("Wyeksportuj odczyty projektu do pliku BobRutyny.json")==null);
  List<String> rows=Arrays.asList("Podsumuj kolumne Cena w pliku Dane.csv","Sprawdz duplikaty kluczy w pliku Config.json");
  check(PortableRoutines067.checked("Kontrola",rows).steps.size()==2);
  for(String blocked:Arrays.asList("Skasuj plik Config.json","Oblicz SHA256 pliku Config.json z "+String.join("",Collections.nCopies(64,"a")),"Podsumuj kolumne Cena w pliku private_key.csv")){
   try{PortableRoutines067.checked("Kontrola",Arrays.asList(rows.get(0),blocked));throw new AssertionError();}catch(java.io.IOException expected){}
  }
  System.out.println("PASS JVM actual portable routine preflight: exact request, 2 valid reads, writes/hash expectations/secret held");
 }
}
