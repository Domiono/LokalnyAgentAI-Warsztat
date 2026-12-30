package pl.localagent.ai;
import android.app.ActivityManager;
import android.os.Debug;
import java.util.*;
final class RamLive061{
 static boolean requested(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","").replaceFirst("^(?:bob,? |prosze )+","");
  return Arrays.asList("ile ram zuzywa bob","ile ram zuzywasz","ile teraz zajmujesz ram","ile pamieci ram zuzywa bob","sprawdz zuzycie ram boba","pokaz zuzycie ram boba","ile ram teraz zuzywa bob").contains(t);
 }
 static String report(ActivityManager manager,boolean running){
  int pss=-1;long available=-1;boolean low=false;
  try{Debug.MemoryInfo info=new Debug.MemoryInfo();Debug.getMemoryInfo(info);pss=info.getTotalPss();}catch(Exception ignored){}
  try{ActivityManager.MemoryInfo info=new ActivityManager.MemoryInfo();manager.getMemoryInfo(info);available=info.availMem;low=info.lowMemory;}catch(Exception ignored){}
  String app=pss>0?String.format(Locale.ROOT,"Proces aplikacji Bob (PSS): %.1f MiB.",pss/1024.0):"Proces aplikacji Bob: odczyt niedostępny.";
  return "Rzeczywisty odczyt RAM · Android.\n"+app+"\n"
    +(running?"Oddzielny proces silnika modelu działa. Nie mam potwierdzonego pomiaru jego RAM-u; nie jest uwzględniony w PSS aplikacji.":"Własny proces modelu: nieuruchomiony.")+"\n"
    +(available>=0?String.format(Locale.ROOT,"RAM dostępny według systemu: %.2f GiB.%s",available/1073741824.0,low?" Android sygnalizuje mało pamięci.":""):"RAM dostępny według systemu: odczyt niedostępny.")+"\n"
    +"PSS to proporcjonalny udział pamięci procesu, nie rozmiar GGUF. Nie obejmuję osobnych procesów przeglądarki, modelu ani GPU. Niczego nie uruchamiam ani nie zatrzymuję.";
 }
}
