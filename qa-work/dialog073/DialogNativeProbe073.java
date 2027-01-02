package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import org.json.*;import javax.crypto.Mac;import javax.crypto.spec.SecretKeySpec;
/** Run ACTUAL native public-goal controller with exact synthetic lower socket injection. */
public class DialogNativeProbe073 {
 static void req(boolean x,String m){if(!x)throw new AssertionError(m);}
 static boolean has(Object value,String fragment){
  if(value instanceof String)return ((String)value).contains(fragment);
  if(value instanceof JSONArray){JSONArray a=(JSONArray)value;for(int i=0;i<a.length();i++)if(has(a.opt(i),fragment))return true;}
  if(value instanceof JSONObject){JSONObject o=(JSONObject)value;for(String k:o.keySet())if(has(o.opt(k),fragment))return true;}
  return false;
 }
 public static void main(String[] args)throws Exception{
  JSONArray fixtures=new JSONArray(Files.readString(Paths.get(args[0])));
  for(int i=0;i<fixtures.length();i++){
   JSONObject c=fixtures.getJSONObject(i);String id=c.getString("id"),q=c.getString("query"),url="https://dialog-fixture.example.org/"+id;
   String question="Przeszukaj internet o "+q;
   req(q.equals(ResearchPolicy.explicitReadQuery(question)),"exact native ingress");
   ResearchStop059 stop=new ResearchStop059();
   GoalPublicResearch068.Result result=stop.execute(()->GoalPublicResearch068.run(question,q,"explicit",null,m->{},(u,t,b)->{}));req(stop.finish(),"completed");
   JSONObject a=result.evidence,s=a.getJSONArray("read_sources").getJSONObject(0);
   req(a.getJSONArray("sources").length()==1&&a.getJSONArray("sources").getString(0).equals(url),"search source");
   req(a.getJSONObject("goal_public068").getJSONObject("last_step").getString("status").equals("verified"),"capture verification "+id);
   req(result.text.contains(c.getString("good"))&&has(s.getJSONArray("excerpts"),c.getString("good")),"visible row "+id+": "+result.text+" SOURCE "+s);
   if(!c.isNull("bad"))req(!result.text.contains(c.getString("bad"))&&!has(s,c.getString("bad")),"hidden row "+id);
   if(id.equals("certificate"))req(s.getJSONArray("links").length()==0&&(!s.has("table_capture")||s.getJSONObject("table_capture").getJSONArray("tables").length()==0),"closed link/table");
   if(id.equals("ordinary"))req(s.getJSONArray("links").length()==1,"ordinary research link");
   System.out.println("PASS JVM actual strict search, source and exact goal receipt "+id+" URL="+url);
  }
  // Generic research stores table evidence only when used; verify the true
  // direct captured page table and signed body receipt without pretending
  // the generic result stored unused tables.
  byte[] key=new byte[32];Arrays.fill(key,(byte)'s');
  Portable070.MacProvider signer=data->{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return m.doFinal(data);};
  NativeBrowserReview070 o=new NativeBrowserReview070(true,signer,scope->true,()->1000L);
  NativeBrowserReview070.Captured previous=null;
  for(String id:Arrays.asList("certificate","ordinary")){
   JSONObject c=null;for(int i=0;i<fixtures.length();i++)if(fixtures.getJSONObject(i).getString("id").equals(id))c=fixtures.getJSONObject(i);
   req(c!=null,"fixture scope");String url="https://dialog-fixture.example.org/"+id;
   NativeBrowserReview070.Open p=o.prepareOpen(url,true);NativeBrowserReview070.Captured cap=o.read(p,PublicWeb::readPage,true);o.acceptDisplayed(cap,cap.entry,true);
   JSONObject data=cap.entry.evidence,receipt=cap.receipt.getJSONObject("body").getJSONArray("sources").getJSONObject(0);
   req(receipt.getString("url").equals(url)&&receipt.getString("raw_sha").equals(ArtifactPhoto.sha(("<!doctype html><html><head><title>Dokumentacja publiczna</title></head><body><main>"+c.getString("body")+"</main></body></html>").getBytes(java.nio.charset.StandardCharsets.UTF_8))),"exact signed raw digest");
   req(has(receipt.getJSONArray("rows"),c.getString("good"))&&has(data.getJSONArray("excerpts"),c.getString("good")),"visible signed row");
   if(id.equals("certificate"))req(!has(receipt,"ART-661")&&!has(data,"ART-661")&&data.getJSONArray("links").length()==0&&data.getJSONObject("table_capture").getJSONArray("tables").length()==0,"closed signed link/table");
   else req(data.getJSONArray("links").length()==1&&data.getJSONObject("table_capture").getJSONArray("tables").length()==1,"ordinary direct signed link/table");
   JSONObject pin=o.offerPin(cap.entry,true);JSONArray pinned=o.approvePin(pin.getString("token"),pin.getString("display_sha"),true);req(pinned.length()==(id.equals("certificate")?1:2),"exact signed pin");
   previous=cap;System.out.println("PASS JVM actual signed direct source "+id+" exact visible rows/link/table");
   if(id.equals("certificate")){
    JSONArray excerpts=data.getJSONArray("excerpts");List<String> all=new ArrayList<>();for(int j=0;j<excerpts.length();j++)all.add(excerpts.getString(j));
    try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
     String missing=PageEvidence.result(url,all,PageEvidence.command("Znajdz na tej stronie \"ART-661\""),PageEvidence.actualRows(data));
     String retained=PageEvidence.result(url,all,PageEvidence.command("Znajdz na tej stronie \"Merdol nie\""),PageEvidence.actualRows(data));
     req(missing.startsWith(PageEvidence.LITERAL_HOLD)&&!missing.contains("ART-661"),"hidden literal hold");req(retained.startsWith(PageEvidence.LITERAL_OK)&&retained.contains(c.getString("good")),"visible retained literal");
    }
    System.out.println("PASS JVM local exact source retrieval: hidden literal held, visible literal retained.");
   }
  }
  TurnCeiling071.Mode selected=BrowserScope072.select(TurnCeiling071.Mode.STANDARD,TurnCeiling071.Mode.STANDARD,TurnCeiling071.Mode.LOCAL_ONLY,true,o);
  req(selected==TurnCeiling071.Mode.LOCAL_ONLY&&o.pinned().length()==2,"owner retained local");
  try(TurnCeiling071.Scope local=TurnCeiling071.enter(selected)){
   NativeBrowserReview070.Open p=o.prepareOpen("https://dialog-fixture.example.org/ordinary",true);
   try{o.read(p,PublicWeb::readPage,true);throw new AssertionError("owner read escaped local");}catch(TurnCeiling071.Blocked expected){}
  }
  o.close();try{o.offerPin(previous.entry,true);throw new AssertionError("old owner revived");}catch(IllegalArgumentException expected){}
  try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
   String q=fixtures.getJSONObject(0).getString("query");
   GoalPublicResearch068.Result held=GoalPublicResearch068.run("Przeszukaj internet o "+q,q,"explicit",null,m->{},(u,t,b)->{});
   req(held.evidence==null&&held.text.equals(TurnCeiling071.MESSAGE),"local goal");
   try{PublicSearch.general(q);throw new AssertionError("local search reached");}catch(TurnCeiling071.Blocked expected){}
   try{PublicWeb.readPage("https://dialog-fixture.example.org/opening");throw new AssertionError("local read reached");}catch(TurnCeiling071.Blocked expected){}
  }
  System.out.println("PASS JVM closed-dialog local-only lower cutoff.");
 }
}
