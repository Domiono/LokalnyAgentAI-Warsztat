package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class ModelContextMetrics066{
 static final String MISSING="Nie potwierdziłem modelu GLB z tej rozmowy. Najpierw utwórz lub otwórz jego wynik; nie zgaduję parametrów.";
 static final String RECIPE="To recepta albo szkic, a nie potwierdzony plik GLB. Najpierw utwórz model; nie zgaduję jego parametrów.";
 static final String LIMIT="To odczyt statycznej sceny GLB z rozmowy, nie test działania w grze, płynności ani fotorealizmu.";
 static final Set<String> KINDS=new HashSet<>(Arrays.asList("local_model","local_blender","local_blender_pbr","model_metrics066"));
 static String request(String text){
  if(text==null||text.length()>160)return null;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","").replaceFirst("^(?:(?:a|to|dobrze|ok)[, ]+)+","");
  String subj="(?:ten model(?: 3d)?|model|ten glb|ta siatka)";
  if(t.matches("(?:ile (?:ma|jest) (?:trojkatow|polygonow|poligonow)|ile (?:trojkatow|polygonow|poligonow) ma(?: "+subj+")?|ile (?:trojkatow|polygonow|poligonow) (?:w|ma) (?:tym modelu|ten model)|jaka (?:jest )?liczba trojkatow(?: tego modelu)?)"))return "tri";
  if(t.matches("(?:jakie (?:ma|sa) wymiary|jakie wymiary ma(?: "+subj+")?|jak duzy jest(?: "+subj+")?|podaj wymiary(?: tego modelu)?)"))return "dims";
  if(t.matches("(?:ile (?:ma|jest) (?:tekstur|materialow)|ile (?:tekstur|materialow) ma(?: "+subj+")?|ile (?:tekstur|materialow) (?:w|ma) (?:tym modelu|ten model))"))return "tex";
  if(t.matches("(?:ile (?:zajmuje|wazy)(?: miejsca)?(?: "+subj+")?|jaki jest rozmiar (?:pliku|tego modelu)(?: glb)?|ile (?:bajtow|kb|mb) ma(?: "+subj+")?)"))return "bytes";
  if(t.matches("(?:podaj|pokaz|sprawdz) (?:parametry|metadane|statystyki) (?:tego|ostatniego) modelu(?: 3d)?"))return "all";
  return null;
 }
 static boolean explicit(String t){return Pattern.compile("\\b(?:modelu?|glb|siatka|siatki)\\b").matcher(NaturalChat.fold(t)).find();}
 static String previous(JSONArray history,JSONObject a){
  if(a!=null&&"local_bundle069".equals(a.optString("kind")))return "";
  JSONObject row=history.optJSONObject(history.length()-1);if(row==null||!"assistant".equals(row.optString("role")))return null;
  String archive=row.optString("archive");
  if(a!=null&&("model_metrics066".equals(a.optString("kind"))||KINDS.contains(a.optString("kind"))&&a.has("status_archive067"))){
   archive="model_metrics066".equals(a.optString("kind"))?a.optString("archive"):a.optString("status_archive067");if(!ChatMedia.validArchiveName(archive))return null;
   boolean found=false;for(int i=history.length()-2;i>=Math.max(0,history.length()-40);i--){JSONObject p=history.optJSONObject(i);if(p==null)continue;if(p.optBoolean("context_reset",false))break;if("assistant".equals(p.optString("role"))&&archive.equals(p.optString("archive"))){found=true;break;}}
   if(!found)return null;
  }
  return ChatMedia.validArchiveName(archive)?archive:null;
 }
 static int count(JSONObject doc,String k){JSONArray a=doc.optJSONArray(k);return a==null?0:a.length();}
 static String report(String cmd,ProjectModelSave064.Result r)throws Exception{
  byte[] raw=r.raw;int n=ByteBuffer.wrap(raw,12,4).order(ByteOrder.LITTLE_ENDIAN).getInt();JSONObject doc=new JSONObject(new String(raw,20,n,StandardCharsets.UTF_8));GlbScene060.Metrics m=r.metrics;
  ArrayList<String> rows=new ArrayList<>();
  if(cmd.equals("tri")||cmd.equals("all"))rows.add("Liczba trójkątów: "+(m.triangleModes?Long.toString(m.triangles):"niepotwierdzona dla wszystkich trybów prymitywów")+".");
  if(cmd.equals("dims")||cmd.equals("all"))rows.add(String.format(Locale.ROOT,"Wymiary sceny XYZ: %.2f × %.2f × %.2f cm (statyczna scena).",m.dims[0]*100,m.dims[1]*100,m.dims[2]*100));
  if(cmd.equals("tex")||cmd.equals("all"))rows.add("Deklaracje materiałów: "+count(doc,"materials")+"; tekstur: "+count(doc,"textures")+"; obrazów: "+count(doc,"images")+".");
  if(cmd.equals("bytes")||cmd.equals("all"))rows.add(String.format(Locale.ROOT,"Rozmiar samego pliku GLB: %d B (%.2f KiB). To nie jest zużycie RAM.",raw.length,raw.length/1024.0));
  rows.add(LIMIT);return String.join("\n",rows);
 }
}
