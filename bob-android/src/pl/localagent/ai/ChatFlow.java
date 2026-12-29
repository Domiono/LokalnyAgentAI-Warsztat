package pl.localagent.ai;
import org.json.*;
import java.io.IOException;

final class ChatFlow {
    private String planId,workflowId,repo,runId;private int attempts;private boolean recovering;
    JSONObject stage(GitHubControl gh,String tool,JSONObject recipe)throws Exception{
        if(planId!=null||runId!=null||recovering||gh.hasPendingDispatch())throw new IOException("Najpierw zakończ poprzednie zadanie zdalne.");
        String path,flow;
        switch(tool){case "image":path="creative/photo.json";flow=".github/workflows/photo.yml";break;
        case "image_real":path="creative/photo.json";flow=".github/workflows/photo-real.yml";break;
        case "model3d":path="creative/recipe.json";flow=".github/workflows/creative.yml";break;
        default:throw new IOException("Brak zdalnego adaptera.");}
        JSONArray all=gh.workflows();String found=null;int n=0;for(int i=0;i<all.length();i++){JSONObject w=all.getJSONObject(i);if(flow.equals(w.optString("path"))){found=w.optString("id");n++;}}
        if(n!=1||found==null)throw new IOException("Brak właściwego workflow w wybranym GitHubie.");
        JSONObject p=gh.planFile(path,recipe.toString(2)+"\n",gh.read(path));
        planId=p.getString("id");workflowId=found;repo=gh.info().getString("repo");return p;
    }
    boolean matchesPlan(String id){return planId!=null&&planId.equals(id);}
    JSONObject after(GitHubControl gh,String id,JSONObject result)throws Exception{
        if(!matchesPlan(id)||!gh.info().getString("repo").equals(repo))return null;
        planId=null;
        if(result.has("branch")&&result.has("commit")){JSONObject next=gh.planDispatch(workflowId,result.getString("branch"));planId=next.getString("id");return new JSONObject().put("next_plan",next);}
        if(result.has("run_id")){runId=result.getString("run_id");attempts=0;recovering=false;return new JSONObject().put("run_id",runId).put("repo",repo);}
        recovering=gh.hasPendingDispatch();return new JSONObject().put("unknown",true);
    }
    void discard(String id){if(matchesPlan(id))planId=null;}
    void disconnect(){planId=null;workflowId=null;repo=null;runId=null;attempts=0;recovering=false;}
    void restore(GitHubControl gh,String savedRepo,String savedRun)throws Exception{restore(gh,savedRepo,savedRun,0);}
    void restore(GitHubControl gh,String savedRepo,String savedRun,int savedAttempts)throws Exception{if(gh.hasPendingDispatch()){repo=gh.info().getString("repo");recovering=true;}if(savedRun.matches("[1-9][0-9]{0,20}")&&gh.info().getString("repo").equals(savedRepo)){repo=savedRepo;runId=savedRun;attempts=Math.min(RemoteResultPolicy.MAX_ATTEMPTS,Math.max(0,savedAttempts));recovering=false;}}
    void complete(String id){if(runId!=null&&runId.equals(id)){runId=null;attempts=0;recovering=false;}}
    int attempts(){return attempts;}
    boolean hasRun(){return runId!=null||recovering;}
    boolean hasRecovery(){return recovering;}
    void stopRecovery(GitHubControl gh)throws Exception{if(!recovering)throw new IOException("Brak oczekującego odzyskiwania.");gh.abandonDispatch();recovering=false;planId=null;}
    JSONObject chooseRecovery(GitHubControl gh,String id)throws Exception{
        if(!recovering||!gh.info().getString("repo").equals(repo))throw new IOException("Brak właściwego oczekującego wykonania.");
        JSONObject r=gh.recoverDispatch(true,id);return r.put("state","recovered_dispatch").put("repo",repo);
    }
    void acceptRecovered(String id){runId=id;recovering=false;attempts=0;}
    private JSONObject resultBase()throws JSONException{return new JSONObject().put("run_id",runId).put("repo",repo).put("state","completed").put("conclusion","success").put("artifacts",new JSONObject().put("run_url","https://github.com/"+repo+"/actions/runs/"+runId).put("artifacts",new JSONArray()));}
    JSONObject retryResult(JSONObject result)throws JSONException{attempts=RemoteResultPolicy.nextAttempt(attempts);result.put("attempts",attempts);result.remove("preview");result.remove("model_archive");if(RemoteResultPolicy.exhausted(attempts))return result.put("state","completed").put("fallback",true);return result.put("state","retry_result");}
    JSONObject poll(GitHubControl gh)throws Exception{return poll(gh,false);}
    JSONObject poll(GitHubControl gh,boolean explicit)throws Exception{
        if(!gh.info().getString("repo").equals(repo))return null;
        if(runId==null&&recovering){
            JSONObject r=gh.recoverDispatch(explicit,null);
            return r.put("state",r.has("run_id")?"recovered_dispatch":"recover_dispatch").put("repo",repo);
        }
        if(runId==null)return null;
        JSONObject status;try{status=gh.check(runId);}catch(Exception e){return new JSONObject().put("state","read_pending").put("run_id",runId);}
        if(!"completed".equals(status.optString("status")))return new JSONObject().put("state",status.optString("status")).put("run_id",runId);
        JSONObject r=resultBase().put("conclusion",status.optString("conclusion"));
        if(!"success".equals(status.optString("conclusion")))return r;
        JSONObject artifact;try{artifact=gh.artifacts(runId);r.put("artifacts",artifact);}catch(Exception e){return retryResult(r);}
        JSONArray rows=artifact.optJSONArray("artifacts");if(rows==null)return retryResult(r);int valid=0;String kind=null;
        for(int i=0;i<rows.length();i++){JSONObject row=rows.optJSONObject(i);if(row==null)continue;String k=RemoteResultPolicy.kind(row.optString("name"),row.optBoolean("expired"),row.optLong("size_bytes"),row.optString("id"));if(k!=null){valid++;kind=k;}}
        String decision=RemoteResultPolicy.decide(rows.length(),valid,kind);if("retry".equals(decision))return retryResult(r);if("fallback".equals(decision))return r.put("fallback",true);
        try{if("photo".equals(decision)){r.put("preview",java.util.Base64.getEncoder().encodeToString(gh.previewPhoto(runId)));}else{byte[] archive=gh.modelArchive(runId);r.put("preview",java.util.Base64.getEncoder().encodeToString(ArtifactModel.preview(archive)));r.put("model_archive",java.util.Base64.getEncoder().encodeToString(archive));}}catch(Exception e){return retryResult(r);}
        // Caller acknowledges completion only after a durable local save.
        return r;
    }
}
