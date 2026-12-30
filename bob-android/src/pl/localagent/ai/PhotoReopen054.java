package pl.localagent.ai;
import java.io.*;
import java.nio.ByteBuffer;
import java.util.regex.*;
import org.json.*;
/** Reattach latest verified local generated photo by content-addressed file name. */
final class PhotoReopen054 {
 static boolean requested(String text){return Pattern.matches("(?:pokaz|otworz|wyswietl) (?:mi )?(?:ostatni|ostatnie) (?:wygenerowany |wygenerowane |zapisany |zapisane )?(?:obraz|zdjecie)[.!?]*",NaturalChat.fold(text));}
 static JSONObject latest(JSONArray history,File directory){
  for(int i=history.length()-1;i>=0;i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;
   if(!"assistant".equals(row.optString("role"))||ChatMedia.validArchiveName(row.optString("archive"))||row.has("material_id"))continue;
   String name=row.optString("image"),url=row.optString("result_url");
   if(!ChatMedia.validName(name)||!ChatMedia.validUrl(url))continue;
   File f=new File(directory,name);
   try(FileInputStream in=new FileInputStream(f)){
    byte[] p=ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_PNG);
    byte[] sig={(byte)137,80,78,71,13,10,26,10};
    if(p.length<24)return null;for(int j=0;j<8;j++)if(p[j]!=sig[j])return null;
    if(!new String(p,12,4,java.nio.charset.StandardCharsets.US_ASCII).equals("IHDR")||ByteBuffer.wrap(p,16,4).getInt()!=512||ByteBuffer.wrap(p,20,4).getInt()!=512||!(ArtifactPhoto.sha(p)+".png").equals(name))return null;
    return row;
   }catch(Exception e){return null;}
  }return null;
 }
}
