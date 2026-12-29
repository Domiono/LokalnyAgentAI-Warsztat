package pl.localagent.ai;
import org.json.*;
/** Automatic mode is restricted to this reviewed public workshop snapshot,
 * only declarative photo/model recipe writes, never project code or a new main. */
final class AutoWorkshop {
    static final String REPO="domiono/lokalnyagentai-warsztat";
    static final String VERIFIED_BASE="76070ec5090ed82c16e0a907b1606f1c6737519d";
    static boolean allows(String repo,boolean isPrivate,String base,JSONObject plan){
        if(plan==null||isPrivate||!REPO.equalsIgnoreCase(repo)||!"main".equals(base))return false;
        String path=plan.optString("path");
        return "file".equals(plan.optString("kind"))&&VERIFIED_BASE.equals(plan.optString("base_sha"))&&("creative/photo.json".equals(path)||"creative/recipe.json".equals(path))&&plan.optString("branch").matches("local-agent/[0-9a-f]{16}");
    }
    static boolean nextMatches(JSONObject next,JSONObject result){
        return next!=null&&result!=null&&"dispatch".equals(next.optString("kind"))&&result.optString("branch").equals(next.optString("branch"))&&result.optString("commit").matches("[0-9a-f]{40}")&&result.optString("commit").equals(next.optString("head_sha"));
    }
}
