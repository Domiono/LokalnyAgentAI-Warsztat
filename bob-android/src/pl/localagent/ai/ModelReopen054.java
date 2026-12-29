package pl.localagent.ai;
import java.io.*;
import java.util.Arrays;
import java.util.regex.*;
import org.json.*;
/** Reattach latest local verified model archive and its exact cached preview. */
final class ModelReopen054{
 static boolean requested(String text){return Pattern.matches("(?:pokaz|otworz|wyswietl) (?:mi )?(?:ostatni|ostatnie) (?:wygenerowany |zapisany )?model 3d[.!?]*",NaturalChat.fold(text));}
 static JSONObject latest(JSONArray history,File directory){
  for(int i=history.length()-1;i>=0;i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;
   if(!"assistant".equals(row.optString("role"))||row.has("material_id"))continue;
   String name=row.optString("image"),archive=row.optString("archive"),url=row.optString("result_url");
   if(!ChatMedia.validName(name)||!ChatMedia.validArchiveName(archive)||!ChatMedia.validUrl(url))continue;
   try(FileInputStream imageIn=new FileInputStream(new File(directory,name));FileInputStream archiveIn=new FileInputStream(new File(directory,archive))){
    byte[] image=ArtifactPhoto.readBounded(imageIn,ArtifactPhoto.MAX_PNG),data=ArtifactPhoto.readBounded(archiveIn,ArtifactPhoto.MAX_ZIP);
    if(!(ArtifactPhoto.sha(image)+".png").equals(name)||!(ArtifactPhoto.sha(data)+".zip").equals(archive)||!Arrays.equals(ArtifactModel.preview(data),image))return null;
    return row;
   }catch(Exception e){return null;}
  }return null;
 }
}
