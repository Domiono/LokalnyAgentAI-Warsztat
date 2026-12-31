package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;
/** Review-only workshop suggestion, never a dispatch or execution. */
final class WorkshopRoute066{
 static String label(String tool){
  switch(tool){case "chat":return "Rozmowa";case "research":return "Publiczny research";case "programming":return "Programowanie";case "analysis":return "Analiza projektu";case "model3d":return "Blender – model 3D";case "material":return "Materiały PBR";case "image":return "Obraz / ilustracja";default:return "Doprecyzuj zadanie";}
 }
 static JSONObject result(String tool,String task,String reason,String evidence,String destination)throws Exception{
  return new JSONObject().put("tool",tool).put("label",label(tool)).put("prompt",task).put("reason",reason).put("evidence",evidence).put("destination",destination);
 }
 static JSONObject known(String task)throws Exception{
  if(task==null||task.length()<2||task.length()>1200)throw new IOException("Wpisz zadanie 2–1200 znaków.");
  if(PersonalMemory.sensitive(task)||!ProjectReadPolicy.scrub(task).equals(task))return result("unclear","","Zadanie może zawierać dane poufne. Nie przekazuję go modelowi ani do narzędzia.","hold","none");
  if(IntentAudit066.combinedRisk(task)||NaturalChat.fold(task).matches("(?s).*\\b(?:i|oraz|nastepnie|potem)\\s+(?:usun|zapisz|nadpisz|uruchom|wyslij|opublikuj|zainstaluj|pobierz|przenies|zmien)\\b.*"))return result("unclear",task,"Połączono różne działania. Rozdziel odczyt i zmianę na osobne polecenia.","hold","none");
  ArtifactIntent065.Cmd art=ArtifactIntent065.request(task);
  if(art!=null&&art.ambiguous)return result("unclear",task,"Rozmiar modelu jest niejednoznaczny. W rozmowie wybierz, czy chodzi o wymiary, czy metadane.","hold","none");
  IntentAudit066.Result r=IntentAudit066.route(task);if(r.kind.equals("F"))return null;
  String tool,dest="chat";
  switch(r.kind){
   case "A":tool="chat";break;case "B":tool="research";break;case "C":tool="analysis";break;case "D":tool="programming";break;
   default:
    String intent=CreativeIntent.explicit(task);
    tool=Arrays.asList("image","image_real").contains(intent)?"image":intent;
    dest=tool.equals("image")||CreativeIntent.localOnly(task)||"conflict".equals(CreativeIntent.engineChoice(task))?"chat":tool;break;
  }
  return result(tool,task,"Rozpoznano istniejącą regułę: "+String.join(", ",r.evidence)+". Otworzę wyłącznie formularz lub pole rozmowy; niczego nie wykonam.","verified_parser",dest);
 }
 static JSONObject unavailable(String task)throws Exception{return result("unclear",task,"Nie potwierdziłem typu zadania istniejącą regułą. Doprecyzuj oczekiwany wynik; model nie jest gotowy do sugestii.","hold","none");}
 static JSONObject modelOnly(JSONObject choice,String task)throws Exception{
  String tool=choice.getString("tool");
  if(tool.equals("unclear"))return result("unclear",task,"Model nie wskazał jednoznacznego typu. Doprecyzuj zadanie.","model_unverified","none");
  return result(tool,task,"To sugestia modelu bez potwierdzenia regułą. Mogę tylko wstawić opis do rozmowy, nie uruchamiam narzędzia.","model_unverified","chat");
 }
 static boolean canOpen(JSONObject r,String typed){return r!=null&&typed!=null&&typed.trim().equals(r.optString("prompt"))&&!r.optString("destination").equals("none");}
}
