package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class SceneSummary053{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:zasoby\\s+sceny|scenę\\s+Godot|scene\\s+Godot)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:tscn|tres))[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean printable(String p){if(!p.matches("res://[A-Za-z0-9_./-]{1,150}"))return false;for(String s:p.substring(6).split("/",-1)){String t=s.toLowerCase(Locale.ROOT);if(t.isEmpty()||t.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(t))return false;for(String v:new String[]{"secret","credential","password","token","private_key"})if(t.contains(v))return false;}return true;}
 static String report(JSONObject d)throws Exception{
  JSONArray a=d.optJSONArray("external_resources");int n=a==null?0:a.length(),exists=0,missing=0,uid=0,other=0;List<String> names=new ArrayList<>();
  for(int i=0;i<n;i++){JSONObject x=a.getJSONObject(i);String s=x.optString("status"),p=x.optString("path");if((s.equals("exists")||s.equals("missing"))&&!printable(p))s="other";
   switch(s){case "exists":exists++;break;case "missing":missing++;if(names.size()<12)names.add(p);break;case "uid_requires_engine":uid++;break;default:other++;}}
  return "Scena Godot: deklaracje węzłów: "+d.optInt("node_declarations")+"; jawne odwołania: "+n+" (limit 100).\nIstniejące: "+exists+"; brakujące: "+missing+"; UID wymagające silnika: "+uid+"; pozostałe niepotwierdzone: "+other+"."+(names.isEmpty()?"":"\nBrakujące ścieżki (maks. 12): "+String.join(", ",names)+".")+"\nTo tylko jawne odwołania tekstowe; nie uruchomiłem sceny i niczego nie zmieniłem.";
 }
}
