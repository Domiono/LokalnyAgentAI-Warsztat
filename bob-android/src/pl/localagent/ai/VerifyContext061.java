package pl.localagent.ai;
import java.util.regex.Pattern;
import org.json.JSONObject;
/** Explicit fact-check of the immediate public topic. No assistant content is sent. */
final class VerifyContext061 {
 static boolean requested(String text){
  return text!=null&&text.length()<=120&&Pattern.matches("(?:(?:prosze|to|teraz)[ ,:]+)*(?:sprawdz|zweryfikuj)(?: (?:to|te informacje|jeszcze raz))? (?:w internecie|w sieci)[.!?]*",ResearchPolicy.fold(text));
 }
 static final class Plan {
  final String mode,query; final JSONObject saved;
  Plan(String m,String q,JSONObject s){mode=m;query=q;saved=s;}
 }
 static Plan hold(){return new Plan("hold",null,null);}
 static Plan plan(JSONObject anchor,String prior){
  if(anchor!=null){
   String kind=anchor.optString("kind");
   if("web".equals(kind))return new Plan("page",null,null);
   if("search".equals(kind)){
    if(SourceSwitch058.query(anchor)==null)return hold();
    JSONObject saved=ResearchFollow054.saved(anchor);
    return saved==null?hold():new Plan("saved",saved.optString("query"),saved);
   }
   if("research".equals(kind)){
    if(anchor.has("research_site")||anchor.has("research_direct")||!"web".equals(anchor.optString("research_provider061","web")))return hold();
    String q=SourceSwitch058.query(anchor);return q==null?hold():new Plan("fresh",q,null);
   }
   return hold();
  }
  if(prior==null)return hold();
  if(PublicWeb.domain(prior)!=null&&"read".equals(PublicWeb.intent(prior)))return new Plan("page",null,null);
  String q=ResearchPolicy.query(prior);if(q==null)return hold();
  String safe=ResearchPolicy.explicitReadQuery("Przeszukaj internet "+q);
  return safe==null||safe.isEmpty()?hold():new Plan("fresh",q,null);
 }
}
