package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.json.*;
public final class TestRemoteMedia067 {
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static final String PREFIX="/repos/Example/Workshop";
 static class Transport implements GitHubControl.Transport {
  byte[] archive;String kind="blender-model";int downloads;boolean corrupt;
  Transport(byte[] archive){this.archive=archive;}
  public JSONObject call(String method,String path,JSONObject data)throws Exception {
   check(method.equals("GET"),"non-read request");
   if(path.equals(PREFIX))return new JSONObject().put("full_name","Example/Workshop").put("default_branch","main").put("private",true);
   if(path.equals(PREFIX+"/actions/runs/733"))return new JSONObject().put("id",733).put("status","completed").put("conclusion","success").put("workflow_id",12);
   if(path.equals(PREFIX+"/actions/runs/733/artifacts?per_page=25"))return new JSONObject().put("artifacts",new JSONArray().put(new JSONObject().put("name",kind).put("id",52).put("expired",false).put("size_in_bytes",archive.length)));
   throw new AssertionError(path);
  }
  public byte[] artifactZip(String path){check(path.equals(PREFIX+"/actions/artifacts/52/zip"),path);downloads++;return corrupt?new byte[]{1,2,3}:archive;}
 }
 static class Store implements GitHubControl.Store {
  public JSONArray branches(String r){return new JSONArray();}
  public JSONArray runs(String r){return new JSONArray();}
  public void saveBranch(String r,JSONObject x){throw new AssertionError("branch write");}
  public void saveRun(String r,JSONObject x){check("733".equals(x.optString("run_id")),"run identity");}
 }
 static void verify(File dir,String name,byte[] expected)throws Exception {
  check(name.equals(ArtifactPhoto.sha(expected)+(name.endsWith(".zip")?".zip":".png")),"content address");
  check(Arrays.equals(Files.readAllBytes(new File(dir,name).toPath()),expected),"changed bytes");
 }
 public static void main(String[] args)throws Exception {
  File fixtures=new File(args[0]),out=Files.createTempDirectory(new File("/data/local/tmp").toPath(),"bob-remote067").toFile();
  byte[] archive=Files.readAllBytes(new File(fixtures,"model.zip").toPath()),preview=Files.readAllBytes(new File(fixtures,"preview.png").toPath());
  Transport tr=new Transport(archive);GitHubControl gh=new GitHubControl("Example","Workshop",tr,new Store());
  ChatFlow flow=new ChatFlow();flow.restore(gh,gh.info().getString("repo"),"733");
  try{
   // Old exact pipeline: validation inside modelArchive, second preview
   // extraction, then Base64 bridge+decode and ChatMedia.saveArchive validation.
   File oldDir=new File(out,"old");
   long before=System.nanoTime();byte[] beforeArchive=gh.modelArchive("733");byte[] beforePreview=ArtifactModel.preview(beforeArchive);
   String encoded=Base64.getEncoder().encodeToString(beforeArchive),encodedPng=Base64.getEncoder().encodeToString(beforePreview);
   JSONObject oldBridge=new JSONObject().put("preview",encodedPng).put("model_archive",encoded);
   String oldImage=ChatMedia.save(oldDir,Base64.getDecoder().decode(oldBridge.getString("preview")));
   String oldModel=ChatMedia.saveArchive(oldDir,Base64.getDecoder().decode(oldBridge.getString("model_archive")));long oldNs=System.nanoTime()-before;
   verify(oldDir,oldImage,preview);verify(oldDir,oldModel,archive);
   tr.corrupt=true;ChatFlow.Poll067 retry=flow.poll(gh,true);check(retry.media==null&&"retry_result".equals(retry.meta.optString("state"))&&flow.hasRun()&&flow.attempts()==1,"corrupt should retry");
   tr.corrupt=false;int oldDownloads=tr.downloads;File newDir=new File(out,"new");
   before=System.nanoTime();ChatFlow.Poll067 poll=flow.poll(gh,true);
   check(poll.media!=null&&"completed".equals(poll.meta.optString("state"))&&flow.hasRun(),"do not complete until save");
   check(!poll.meta.has("preview")&&!poll.meta.has("model_archive"),"binary in metadata");
   check(poll.media.payloadBytes()==archive.length+preview.length,"payload bytes");
   ChatMedia.Remote067.Saved files=poll.media.persist(newDir);long newNs=System.nanoTime()-before;
   check(tr.downloads==oldDownloads+1,"download count");
   verify(newDir,files.image,preview);verify(newDir,files.modelZip,archive);
   check(files.image.equals(oldImage)&&files.modelZip.equals(oldModel),"different file references");
   int oldChars=oldBridge.toString().length(),newChars=poll.meta.toString().length();
   check(oldChars>9_000_000&&newChars<2048,"expected metadata reduction");
   flow.complete("733");check(!flow.hasRun(),"run completion");
   System.out.println("PASS remote model binary transfer: archive="+archive.length+" preview="+preview.length+" old bridge chars="+oldChars+" new metadata chars="+newChars+" old_ms="+(oldNs/1000000.0)+" new_ms="+(newNs/1000000.0)+" exact content-addressed SHA; old/new time illustrative, no peak RAM claim");
   tr.archive=Files.readAllBytes(new File(fixtures,"photo.zip").toPath());tr.kind="ai-image";
   flow.restore(gh,gh.info().getString("repo"),"733");poll=flow.poll(gh,true);
   check(poll.media!=null&&!poll.meta.has("preview"),"photo binary path");
   files=poll.media.persist(newDir);
   check(files.modelZip==null,"photo unexpected archive");
   verify(newDir,files.image,Files.readAllBytes(new File(fixtures,"photo.png").toPath()));flow.complete("733");
   System.out.println("PASS photo bytes unchanged; one failure retried; same run exact; no writes to transport");
  }finally{try(java.util.stream.Stream<Path> paths=Files.walk(out.toPath())){paths.sorted(java.util.Comparator.reverseOrder()).forEach(p->{try{Files.delete(p);}catch(IOException ignored){}});}}
 }
}
