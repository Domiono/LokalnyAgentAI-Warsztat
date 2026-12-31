package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;
final class TriageRepair064{
 static final String BAD="Nie przygotowałem poprawki. Muszę nadal potwierdzić dokładnie ten brakujący zasób startowy, jedno odwołanie i jedną ścieżkę zastępczą. Sprawdź diagnozę ponownie.";
 static boolean request(String t,JSONObject a){return a!=null&&a.optString("kind").equals("project_read")&&a.optString("scope").equals("startup_triage064")&&Arrays.asList("napraw to","popraw to","zrob to","napraw ten blad","przygotuj poprawke").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static void recheck(String asset,GodotStartup062.Read read,GodotStartup062.Exists exists)throws Exception{String[] target={null};StartupTriage064.run("follow",read,exists,target);if(!AssetRepair061.validRel(asset)||!asset.equals(target[0]))throw new IOException(BAD);}
}
