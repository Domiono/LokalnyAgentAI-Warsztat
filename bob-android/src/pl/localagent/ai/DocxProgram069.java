package pl.localagent.ai;
import android.content.Context;
import java.io.*;
import org.json.*;
/** Exact audited offline Android reader source; never compiles or installs on the phone. */
final class DocxProgram069 {
 static final String SHA="73968687e817c4301d95f4e7b514f9703ca66cbd2ed0b04329be325fb7a65337";
 static byte[] source(Context context)throws Exception{
  try(InputStream in=context.getAssets().open("docx-viewer069.zip")){
   byte[] raw=ArtifactPhoto.readBounded(in,65536);if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException("Niepotwierdzone źródła.");return raw;
  }
 }
 static JSONObject anchor(byte[] raw)throws Exception{
  if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException("Niepotwierdzone źródła.");
  return new JSONObject().put("kind","docx_program069").put("source_sha",SHA).put("archive_sha",SHA).put("build_state","source_ready");
 }
 static boolean verified(byte[] raw,JSONObject a){
  try{return raw!=null&&a!=null&&a.length()==4&&"docx_program069".equals(a.optString("kind"))&&SHA.equals(a.optString("source_sha"))&&SHA.equals(a.optString("archive_sha"))&&"source_ready".equals(a.optString("build_state"))&&SHA.equals(ArtifactPhoto.sha(raw));}catch(Exception e){return false;}
 }
 static String message(){return "Przygotowałem źródła prostego czytnika DOCX na Androida (ZIP). Otwiera wybrany dokument lokalnie, wyświetla tekst i akapity; bez edycji, dokładnego układu stron ani obrazów. Nie pobiera nic z internetu. APK to osobny wynik kompilacji, a instalacja wymaga Twojej decyzji.";}
 static String buildUnavailable(){return "Można przygotować APK, ale na telefonie nie mam potwierdzonego zestawu Android SDK i JDK. Źródła ZIP są gotowe. Do kompilacji użyj komputera z SDK lub osobno zatwierdzonego warsztatu. Niczego nie wysłałem i nie zainstalowałem.";}
}
