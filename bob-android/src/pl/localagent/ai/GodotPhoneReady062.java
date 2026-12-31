package pl.localagent.ai;
import java.util.*;
final class GodotPhoneReady062{
 static final String BAD="Nie potwierdziłem projektu Godot. Wybierz folder zawierający project.godot.";
 static boolean request(String t){return Arrays.asList("czy projekt godot jest gotowy na telefon","sprawdz gotowosc projektu godot na telefon","sprawdz projekt godot przed wydaniem na androida").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 interface Textures{String read()throws Exception;}
 static String run(GodotStartup062.Read read,GodotStartup062.Exists exists,Textures textures)throws Exception{
  if(!exists.exists("project.godot"))return BAD;
  StringBuilder out=new StringBuilder("Kontrola projektu Godot przed wydaniem na telefon (statyczna, nie test urządzenia).");
  try{GodotStartup062.Details d=new GodotStartup062.Details();GodotStartup062.run(read,exists,d);int n=d.paths.size();
   out.append("\n1. Start gry: ").append(n).append(" brakujących jawnych ścieżek.").append(n>0?" Najpierw przywróć te zasoby.":" Nie znaleziono braków w sprawdzonym zakresie.").append(d.partial?" Zakres niepełny.":"");
   for(int i=0;i<Math.min(5,n);i++)out.append("\n• ").append(d.paths.get(i)).append(d.uid.get(i)?" (UID wymaga potwierdzenia)":"");
  }catch(Exception e){out.append("\n1. Start gry: odczyt niepotwierdzony.");}
  try{Map<String,Map<String,String>> data=GodotAndroidExport061.parse(read.read("export_presets.cfg"));int total=0,yes=0,no=0;
   for(String k:data.keySet())if(!k.endsWith(".options")&&"\"Android\"".equals(data.get(k).get("platform"))){total++;String a=data.getOrDefault(k+".options",Collections.emptyMap()).get("architectures/arm64-v8a");if("true".equals(a))yes++;else if("false".equals(a))no++;}
   out.append("\n2. Eksport Android: presety ").append(total).append(", ARM64 włączone ").append(yes).append(", wyłączone ").append(no).append(", niepotwierdzone ").append(total-yes-no).append(".").append(yes==0?" Sprawdź preset ARM64 przed budową APK.":" Co najmniej jeden preset jawnie zawiera ARM64.");
  }catch(Exception e){out.append("\n2. Eksport Android: deklaracje niepotwierdzone; sprawdź export_presets.cfg.");}
  try{out.append("\n3. Tekstury: ").append(textures.read());}catch(Exception e){out.append("\n3. Tekstury: odczyt nagłówków niepotwierdzony.");}
  return out.append("\nWniosek: to lista kontroli przed eksportem, nie potwierdzenie gotowości. Sprawdź uruchomienie, rzeczywiste FPS, pamięć i temperaturę na telefonie po naprawie blokad. Niczego nie modyfikowałem ani nie budowałem APK.").toString();
 }
}
