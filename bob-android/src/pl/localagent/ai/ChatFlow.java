package pl.localagent.ai;
import org.json.*;
import java.io.IOException;

final class ChatFlow {
    private String planId,workflowId,workflowPath,repo,runId;private int attempts;private boolean recovering;
    JSONObject stage(GitHubControl gh,String tool,JSONObject recipe)throws Exception{
        if(planId!=null||runId!=null||recovering||gh.hasPendingDispatch())throw new IOException("Najpierw zakończ poprzednie zadanie zdalne.");
        String path=WorkshopGenerator066.recipe(tool),flow=WorkshopGenerator066.workflow(tool),repository=gh.info().getString("repo");
        JSONObject named=gh.namedWorkflow066(flow);
        String old;try{old=gh.read(path);}catch(Exception e){throw WorkshopGenerator066.failure(repository,path,WorkshopGenerator066.status(e)+"; recepta jest niepotwierdzona");}
        JSONObject p;
        try{p=gh.planFile(path,recipe.toString(2)+"\n",old);}
        catch(Exception e){throw WorkshopGenerator066.failure(repository,path,"Nie potwierdzono przygotowania recepty: "+WorkshopGenerator066.status(e));}
        planId=p.getString("id");workflowId=named.getString("id");workflowPath=flow;repo=repository;return p;
    }
    boolean matchesPlan(String id){return planId!=null&&planId.equals(id);}
    JSONObject after(GitHubControl gh,String id,JSONObject result)throws Exception{
        if(!matchesPlan(id)||!gh.info().getString("repo").equals(repo))return null;
        planId=null;
        if(result.has("branch")&&result.has("commit")){JSONObject next=gh.planDispatch(workflowId,result.getString("branch"),workflowPath);planId=next.getString("id");return new JSONObject().put("next_plan",next);}
        if(result.has("run_id")){runId=result.getString("run_id");attempts=0;recovering=false;return new JSONObject().put("run_id",runId).put("repo",repo);}
        recovering=gh.hasPendingDispatch();return new JSONObject().put("unknown",true);
    }
    void discard(String id){if(matchesPlan(id))planId=null;}
    void disconnect(){planId=null;workflowId=null;workflowPath=null;repo=null;runId=null;attempts=0;recovering=false;}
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
    static final class Poll067{
        final JSONObject meta;final ChatMedia.Remote067 media;
        Poll067(JSONObject meta,ChatMedia.Remote067 media){this.meta=meta;this.media=media;}
    }
    Poll067 poll(GitHubControl gh)throws Exception{return poll(gh,false);}
    Poll067 poll(GitHubControl gh,boolean explicit)throws Exception{
        if(!gh.info().getString("repo").equals(repo))return null;
        if(runId==null&&recovering){
            JSONObject r=gh.recoverDispatch(explicit,null);
            return new Poll067(r.put("state",r.has("run_id")?"recovered_dispatch":"recover_dispatch").put("repo",repo),null);
        }
        if(runId==null)return null;
        JSONObject status;try{status=gh.check(runId);}catch(Exception e){return new Poll067(new JSONObject().put("state","read_pending").put("run_id",runId),null);}
        if(!"completed".equals(status.optString("status")))return new Poll067(new JSONObject().put("state",status.optString("status")).put("run_id",runId),null);
        JSONObject r=resultBase().put("conclusion",status.optString("conclusion"));
        if(!"success".equals(status.optString("conclusion")))return new Poll067(r,null);
        JSONObject artifact;try{artifact=gh.artifacts(runId);r.put("artifacts",artifact);}catch(Exception e){return new Poll067(retryResult(r),null);}
        JSONArray rows=artifact.optJSONArray("artifacts");if(rows==null)return new Poll067(retryResult(r),null);int valid=0;String kind=null;
        for(int i=0;i<rows.length();i++){JSONObject row=rows.optJSONObject(i);if(row==null)continue;String k=RemoteResultPolicy.kind(row.optString("name"),row.optBoolean("expired"),row.optLong("size_bytes"),row.optString("id"));if(k!=null){valid++;kind=k;}}
        String decision=artifact.optBoolean("snapshot_limited")?"fallback":RemoteResultPolicy.decide(rows.length(),valid,kind);if("retry".equals(decision))return new Poll067(retryResult(r),null);if("fallback".equals(decision))return new Poll067(r.put("fallback",true),null);
        try{
            ChatMedia.Remote067 media=gh.mediaFromSnapshot067(runId,artifact,decision);
            // Caller acknowledges completion only after a durable local save.
            return new Poll067(r,media);
        }catch(Exception e){return new Poll067(retryResult(r),null);}
    }
}
