package pl.localagent.ai;
import java.io.IOException;
import org.json.*;
/** One-use host render capture; only a no-effect sidecar is returned. */
final class UnmetChoice075 {
 static final String HOLD="Ten wybór nie jest już aktualny. Sprawdź najnowszą wiadomość.";
 static final class Offer{
  final String history,project,owner;
  final long epoch;
  boolean used;
  Offer(String history,String project,String owner,long epoch){this.history=history;this.project=project;this.owner=owner;this.epoch=epoch;}
 }
 static Offer offer(JSONArray history,String project,String owner,long epoch)throws Exception{
  if(owner==null||owner.isEmpty())return null;
  UnfulfilledGoal073.Bound b=UnfulfilledGoal073.verifiedContext(history,project);
  if(b==null||!UnfulfilledGoal073.CHOICE.equals(b.state)||b.lastAction!=null)return null;
  return new Offer(history.toString(),project,owner,epoch);
 }
 static JSONArray choose(Offer offer,JSONArray history,String project,String owner,long epoch,String action,String draft)throws Exception{
  if(offer==null||offer.used||draft==null||!draft.isEmpty()||!offer.history.equals(history.toString())||!offer.project.equals(project)||!offer.owner.equals(owner)||offer.epoch!=epoch)throw new IOException(HOLD);
  JSONObject marker=UnfulfilledGoal073.decide(history,project,action);if(marker==null)throw new IOException(HOLD);
  JSONArray next=new JSONArray(history.toString());
  next.getJSONObject(next.length()-1).put("anchor",marker);
  offer.used=true;
  return next;
 }
}
