package pl.localagent.ai;
import java.util.Arrays;
import org.json.*;
final class GodotSummary053{
 static boolean request(String text){return Arrays.asList("sprawdz projekt godot","sprawdz ustawienia projektu godot","pokaz podsumowanie projektu godot","pokaz ustawienia godota").contains(NaturalChat.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$",""));}
 static String report(JSONObject data){
  JSONObject settings=data.optJSONObject("settings"),main=data.optJSONObject("main_scene"),counts=data.optJSONObject("asset_counts");if(settings==null)settings=new JSONObject();if(main==null)main=new JSONObject();if(counts==null)counts=new JSONObject();
  String renderer=settings.optString("rendering/renderer/rendering_method");if(!Arrays.asList("gl_compatibility","mobile","forward_plus").contains(renderer))renderer="niepotwierdzony";
  String status;switch(main.optString("status")){case "exists":status="istnieje";break;case "missing":status="brakuje pliku";break;case "uid_requires_engine":status="UID wymaga silnika";break;case "not_declared":status="nie wskazano";break;case "excluded_or_invalid":status="niepotwierdzona ścieżka";break;default:status="niepotwierdzony";}
  JSONArray autos=data.optJSONArray("autoload");int missing=0,len=autos==null?0:autos.length();for(int i=0;i<len;i++){JSONObject row=autos.optJSONObject(i),ref=row==null?null:row.optJSONObject("reference");if(ref!=null&&"missing".equals(ref.optString("status")))missing++;}
  return "Projekt Godot: renderer "+renderer+"; scena startowa: "+status+".\nRozpoznane skrypty GDScript: "+counts.optInt(".gd")+"; sceny TSCN: "+counts.optInt(".tscn")+"; modele GLB/GLTF: "+(counts.optInt(".glb")+counts.optInt(".gltf"))+".\nAutoload: "+len+" odczytanych; brakujące jawne pliki: "+missing+"."+(data.optBoolean("scan_limited")?"\nSpis ograniczony.":"")+"\nTo statyczny odczyt konfiguracji i plików, nie test działania gry. Nie uruchomiłem Godota i niczego nie zmieniłem.";
 }
}
