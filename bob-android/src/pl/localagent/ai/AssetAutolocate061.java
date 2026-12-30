package pl.localagent.ai;
import java.util.regex.*;
final class AssetAutolocate061{
 static final String BAD="Nie przygotowałem poprawki. Potrzebuję jednego brakującego zasobu, jednej jawnej lokalizacji w skrypcie GDScript i jednej dostępnej ścieżki z tą samą nazwą. Nie zgaduję.";
 static final Pattern PAT=Pattern.compile("(?iu)(?:napraw\\s+(?:błąd|blad)\\s+Godot:\\s*(?:Failed loading resource:\\s*|(?:nie znaleziono|brakuje)\\s+(?:zasobu\\s+)?)|(?:napraw|popraw)\\s+brak(?:ujący|ujacy)?\\s+zas(?:ób|ob|obu)\\s+Godot\\s+)(?:res://)([A-Za-z0-9_./-]{1,160}\\.(?:png|jpg|jpeg|webp|glb|gltf|wav|ogg|tscn|tres))[?!]?");
 static String request(String text){Matcher m=PAT.matcher(text.trim());if(!m.matches())return null;return AssetRepair061.validRel(m.group(1))?m.group(1):"";}
 static boolean valid(AssetUsage061.Details d){return !d.present&&!d.limited&&d.matches==1&&d.file!=null&&d.file.toLowerCase(java.util.Locale.ROOT).endsWith(".gd")&&!d.uid;}
}
