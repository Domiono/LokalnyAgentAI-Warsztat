package pl.localagent.ai;
import java.util.*;import org.json.*;import javax.crypto.Mac;import javax.crypto.spec.SecretKeySpec;
/** Actual injected HTTP and conditional native owner route; JVM not UI. */
final class BrowserScopeProbe072{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  byte[] key=new byte[32];Arrays.fill(key,(byte)'s');Portable070.MacProvider signer=data->{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return m.doFinal(data);};long[] now={1000};NativeBrowserReview070 o=new NativeBrowserReview070(true,signer,scope->true,()->now[0]);String url="https://talver.example.org/manual";
  NativeBrowserReview070.Open p=o.prepareOpen(url,true);NativeBrowserReview070.Captured a=o.read(p,PublicWeb::readPage,true);o.acceptDisplayed(a,a.entry,true);check(o.availableRevisionPin071(a.entry)==null);JSONObject pin=o.offerPin(a.entry,true);JSONArray saved=o.approvePin(pin.getString("token"),pin.getString("display_sha"),true);check(o.availableRevisionPin071(a.entry)==null);now[0]=1100;p=o.prepareOpen(url,true);NativeBrowserReview070.Captured b=o.read(p,PublicWeb::readPage,true);o.acceptDisplayed(b,b.entry,true);String pinId=o.availableRevisionPin071(b.entry);check(pinId.equals(saved.getJSONObject(0).getString("receipt_id")));
  List<PublicCaptureBridge070.Criterion> criteria=Collections.singletonList(new PublicCaptureBridge070.Criterion("wartosc","measure","Masa obudowy Talver wynosi ","kg"," w konfiguracji lokalnej."));String q="Porownaj mase obudowy Talver.";
  TurnCeiling071.Mode standard=TurnCeiling071.Mode.STANDARD,local=TurnCeiling071.Mode.LOCAL_ONLY;
  JSONObject first=o.offerRevision071(pinId,b.entry,q,criteria,true,true);
  try{BrowserScope072.select(standard,standard,local,false,o);throw new AssertionError("busy/hidden accepted");}catch(java.io.IOException expected){}
  try{BrowserScope072.select(standard,local,standard,true,o);throw new AssertionError("stale scope accepted");}catch(java.io.IOException expected){}
  // Rejected events preserve the pending exact authorized plan.
  check(o.executeRevision071(first.getString("token"),first.getString("plan_sha"),true,true).getJSONObject("body").getJSONArray("criteria").getJSONObject(0).getString("state").equals("observed_measure_changed"));
  JSONObject stale=o.offerRevision071(pinId,b.entry,q,criteria,true,true);
  TurnCeiling071.Mode selected=BrowserScope072.select(standard,standard,local,true,o);check(selected==local&&o.availableRevisionPin071(b.entry).equals(pinId)&&GoalContract068.digest(o.pinned()).equals(GoalContract068.digest(saved)));
  try{o.executeRevision071(stale.getString("token"),stale.getString("plan_sha"),true,true);throw new AssertionError("old plan survived scope event");}catch(IllegalArgumentException expected){}
  JSONObject again;
  try(TurnCeiling071.Scope scoped=TurnCeiling071.enter(selected)){
   check(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ));
   // Lower read held before any HTTP. Do this before creating the next exact revision plan.
   NativeBrowserReview070.Open blocked=o.prepareOpen(url,true);try{o.read(blocked,PublicWeb::readPage,true);throw new AssertionError("local read escaped");}catch(TurnCeiling071.Blocked expected){}
   JSONObject plan=o.offerRevision071(pinId,b.entry,q,criteria,true,true),r=o.executeRevision071(plan.getString("token"),plan.getString("plan_sha"),true,true);JSONObject body=r.getJSONObject("body"),field=body.getJSONArray("criteria").getJSONObject(0);
   check(field.getString("state").equals("observed_measure_changed")&&field.getJSONArray("before").getJSONObject(0).getString("context").equals("Masa obudowy Talver wynosi 25 kg w konfiguracji lokalnej.")&&field.getJSONArray("after").getJSONObject(0).getString("context").equals("Masa obudowy Talver wynosi 40 kg w konfiguracji lokalnej.")&&!body.getBoolean("network_attempted")&&!body.getBoolean("truth_verified")&&!body.getBoolean("complete_page_verified"));
   again=o.offerRevision071(pinId,b.entry,q,criteria,true,true);
   try{BrowserScope072.select(local,local,standard,true,o);throw new AssertionError("nested ceiling widened");}catch(TurnCeiling071.Blocked expected){}
   check(o.availableRevisionPin071(b.entry).equals(pinId));
  }
  check(BrowserScope072.select(local,local,standard,true,o)==standard);
  try{o.executeRevision071(again.getString("token"),again.getString("plan_sha"),true,true);throw new AssertionError("old plan survived explicit widening");}catch(IllegalArgumentException expected){}
  check(GoalContract068.digest(o.pinned()).equals(GoalContract068.digest(saved)));o.navigateDisplayed(a.entry);check(o.availableRevisionPin071(a.entry)==null);

  o.close();System.out.println("PASS explicit same-owner local/standard selection, stale/busy/hidden denied, nested widening held, pending invalidated, old/new exact, local read blocked and cached history preserved (actual JVM loopback).");
 }
}
