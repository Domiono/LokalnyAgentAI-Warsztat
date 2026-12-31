package pl.localagent.ai;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import org.json.*;
public final class TestWorkshopGenerator066{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static final String PREFIX="/repos/Example/Workshop",WF="/actions/workflows/creative.yml",SHA="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",BLOB="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
 static class Transport implements GitHubControl.Transport{
    String mode="active";String wid="733";List<String> calls=new ArrayList<>();
    public JSONObject call(String method,String path,JSONObject data)throws Exception{
        need("GET".equals(method),"unexpected write: "+method);calls.add(path);
        if(path.equals(PREFIX))return new JSONObject().put("full_name","Example/Workshop").put("default_branch","main").put("private",true);
        if(path.endsWith(WF)){
            if("missing".equals(mode))throw new GitHubControl.HttpFailure(404);
            if("limited".equals(mode))throw new GitHubControl.HttpFailure(403);
            return new JSONObject().put("id",wid).put("path","mismatch".equals(mode)?".github/workflows/other.yml":".github/workflows/creative.yml").put("state","disabled".equals(mode)?"disabled_manually":"active").put("name","Blender");
        }
        if(path.contains("/git/ref/heads/")){
            String ref=path.substring(path.indexOf("/git/ref/heads/")+15);
            return new JSONObject().put("ref","refs/heads/"+ref).put("object",new JSONObject().put("sha",SHA));
        }
        if(path.contains("/contents/creative/recipe.json?ref=")){
            byte[] raw="{}".getBytes("UTF-8");return new JSONObject().put("type","file").put("encoding","base64").put("size",raw.length).put("content",java.util.Base64.getEncoder().encodeToString(raw)).put("sha",BLOB);
        }
        throw new AssertionError("Unexpected endpoint "+path);
    }
 }
 static class Store implements GitHubControl.Store{
    public JSONArray branches(String r){return new JSONArray();}
    public JSONArray runs(String r){return new JSONArray();}
    public void saveBranch(String r,JSONObject x){throw new AssertionError("branch write");}
    public void saveRun(String r,JSONObject x){throw new AssertionError("run write");}
 }
 public static void main(String[] args)throws Exception{
    Transport http=new Transport();GitHubControl gh=new GitHubControl("Example","Workshop",http,new Store());
    for(String[] pair:new String[][]{{"missing","HTTP 404"},{"limited","HTTP 403"},{"disabled","nie jest aktywny"},{"mismatch","inną ścieżkę"}}){
        http.mode=pair[0];need(WorkshopGenerator066.check(gh,"model3d").contains(pair[1]),pair[0]);
    }
    http.mode="active";need(WorkshopGenerator066.check(gh,"model3d").contains("jest aktywny"),"active");
    http.mode="disabled";ChatFlow flow=new ChatFlow();JSONObject recipe=new JSONObject().put("QA","synthetic");
    try{flow.stage(gh,"model3d",recipe);throw new AssertionError("disabled staged");}catch(WorkshopGenerator066.Unavailable e){need(e.getMessage().contains("nie jest aktywny"),e.toString());}
    need(!flow.hasRun(),"stuck task");http.mode="active";
    JSONObject plan=flow.stage(gh,"model3d",recipe);need(flow.matchesPlan(plan.getString("id")),"no plan");
    for(String path:http.calls)need(!path.contains("per_page=30"),"list depended on first 30");
    int before=http.calls.size();try{gh.namedWorkflow066(".github/workflows/other.yml");throw new AssertionError("unknown called");}catch(IOException expected){}
    need(http.calls.size()==before,"unallowlisted read");
    System.out.println("PASS Android exact generator metadata: HTTP 404/403/disabled/path mismatch held, active retry creates plan, no list or mutation");
 }
}
