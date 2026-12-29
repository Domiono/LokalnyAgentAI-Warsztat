package pl.localagent.ai;
public class TestRamReadiness052{
 public static void main(String[] args){
  if(!RamReadiness052.command("Sprawdź, co uruchomi się na tym telefonie")||!RamReadiness052.command("Sprawdź wolny RAM")||RamReadiness052.command("Napisz kod sprawdzający wolny RAM"))throw new AssertionError("intent");
  String out=RamReadiness052.format(5_000_000_000L,ModelProfiles.BIELIK_SMALL,ModelProfiles.BIELIK_SMALL.size,false,ModelProfiles.BIELIK_SMALL.size,-1,-1);
  if(!out.contains("5.00 GB (4.66 GiB)")||!out.contains("można spróbować uruchomić")||!out.contains("za mało RAM-u teraz")||!out.contains("Nie pobrałem"))throw new AssertionError(out);
  out=RamReadiness052.format(1_000_000_000L,ModelProfiles.BIELIK_SMALL,ModelProfiles.BIELIK_SMALL.size,true,ModelProfiles.BIELIK_SMALL.size,21,-1);
  if(!out.contains("silnik aktywny")||!out.contains("rozmiar pliku niezgodny")||!out.contains("sprawdź po zwolnieniu")||out.contains("za mało RAM-u teraz"))throw new AssertionError(out);
  System.out.println("PASS: real-byte thresholds, distinct storage/use states, conservative active-engine diagnostic; no startup or network.");
 }
}
