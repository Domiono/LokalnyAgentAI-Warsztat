package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.json.*;
public final class TestArtifactSnapshot067{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static final String PREFIX="/repos/Example/Workshop";
 static class Transport implements GitHubControl.Transport {
  byte[] a,b;int list,zip;String mode="race",lastId;
  Transport(byte[] a,byte[] b){this.a=a;this.b=b;}
  JSONObject row(int id)throws Exception{return new JSONObject().put("name","ai-image").put("id",id).put("expired",false).put("size_in_bytes",(id==52?a:b).length);}
  public JSONObject call(String method,String path,JSONObject data)throws Exception{
   check(method.equals("GET"),"non-read");
   if(path.equals(PREFIX))return new JSONObject().put("full_name","Example/Workshop").put("default_branch","main").put("private",true);
   if(path.equals(PREFIX+"/actions/runs/733"))return new JSONObject().put("id",733).put("status","completed").put("conclusion","success").put("workflow_id",12);
   if(path.equals(PREFIX+"/actions/runs/733/artifacts?per_page=25")){
    JSONArray rows=new JSONArray().put(row(++list==1?52:53));if(mode.equals("ambiguous"))rows.put(row(54));
    return new JSONObject().put("artifacts",rows).put("total_count",mode.equals("limited")?26:rows.length());
   }
   throw new AssertionError(path);
  }
  public byte[] artifactZip(String path)throws IOException{
   zip++;lastId=path;
   if(path.equals(PREFIX+"/actions/artifacts/52/zip")){
    if(mode.equals("expired"))throw new IOException("HTTP 404");
    return a;
   }
   if(path.equals(PREFIX+"/actions/artifacts/53/zip"))return b;
   throw new AssertionError(path);
  }
  void reset(String next){list=0;zip=0;lastId=null;mode=next;}
 }
 static class Store implements GitHubControl.Store{
  public JSONArray branches(String r){return new JSONArray();}public JSONArray runs(String r){return new JSONArray();}
  public void saveBranch(String r,JSONObject x){throw new AssertionError("branch write");}
  public void saveRun(String r,JSONObject x){check("733".equals(x.optString("run_id")),"run identity");}
 }
 public static void main(String[] args)throws Exception{
  File input=new File(args[0]),out=Files.createTempDirectory(new File("/data/local/tmp").toPath(),"bob-snapshot067").toFile();
  byte[] pngA=Files.readAllBytes(new File(input,"a.png").toPath()),pngB=Files.readAllBytes(new File(input,"b.png").toPath());
  Transport tr=new Transport(Files.readAllBytes(new File(input,"a.zip").toPath()),Files.readAllBytes(new File(input,"b.zip").toPath()));
  GitHubControl gh=new GitHubControl("Example","Workshop",tr,new Store());ChatFlow flow=new ChatFlow();
  String repo=gh.info().getString("repo");
  try{
   JSONObject first=gh.artifacts("733");check("52".equals(first.getJSONArray("artifacts").getJSONObject(0).getString("id")),"old first id");
   check(Arrays.equals(gh.previewPhoto("733"),pngB)&&tr.list==2&&tr.lastId.endsWith("/53/zip"),"old repeated-list race proof");
   tr.reset("race");flow.restore(gh,repo,"733");ChatFlow.Poll067 poll=flow.poll(gh,true);
   check(poll.media!=null&&"completed".equals(poll.meta.optString("state")),"valid result");
   ChatMedia.Remote067.Saved files=poll.media.persist(out);
   check(tr.list==1&&tr.zip==1&&tr.lastId.endsWith("/52/zip"),"exact first snapshot");
   check(Arrays.equals(Files.readAllBytes(new File(out,files.image).toPath()),pngA)&&files.modelZip==null,"exact PNG");
   flow.complete("733");
   for(String mode:new String[]{"limited","ambiguous"}){
    tr.reset(mode);flow.restore(gh,repo,"733");poll=flow.poll(gh,true);
    check(poll.media==null&&poll.meta.optBoolean("fallback")&&tr.list==1&&tr.zip==0,mode);flow.complete("733");
   }
   tr.reset("race");JSONObject snapshot=gh.artifacts("733");
   try{gh.mediaFromSnapshot067("734",snapshot,"photo");throw new AssertionError("wrong run accepted");}catch(IOException expected){}
   check(tr.zip==0,"wrong run fetch");
   tr.reset("expired");flow.restore(gh,repo,"733");poll=flow.poll(gh,true);
   check(poll.media==null&&"retry_result".equals(poll.meta.optString("state"))&&flow.hasRun()&&tr.list==1&&tr.zip==1,"expiry same run retry");
   System.out.println("PASS: prior 2 metadata GETs/alternate ID53; new one metadata GET original ID52 exact PNG; limited/ambiguous/wrong run no fetch, expiry same run retry");
  }finally{try(java.util.stream.Stream<Path> paths=Files.walk(out.toPath())){paths.sorted(java.util.Comparator.reverseOrder()).forEach(p->{try{Files.delete(p);}catch(IOException ignored){}});}}
 }
}
