package pl.localagent.ai;
import java.util.*;
import java.util.function.LongSupplier;
import java.security.*;
import org.json.*;
/** HOLD: optional explicit Android text-browser observation review. No UI mount. */
final class NativeBrowserReview070 {
 static final boolean DEFAULT_ENABLED=false;
 static final long TTL=600000L;
 static final String DOMAIN="BobAI/browser-visible-review070/1\u0000";
 interface Current{boolean accepted(String session)throws Exception;}
 interface Reader{PublicWeb.Page read(String address,PublicWeb.CaptureHtml070 capture)throws Exception;}
 static final class Open {
  final String url,token;final long revision;boolean used;
  private Open(String u,long r){url=u;revision=r;token=id();}
 }
 static final class Captured {
  final Open open;final BrowserPanel.Entry entry;final JSONObject receipt;final LinkedSection070.Source raw;
  private Captured(Open o,BrowserPanel.Entry e,JSONObject r,LinkedSection070.Source source){open=o;entry=e;receipt=r;raw=source;}
 }
 static final class Seen{
  final long id;final BrowserPanel.Entry entry;final JSONObject receipt;
  Seen(long i,BrowserPanel.Entry e,JSONObject r){id=i;entry=e;receipt=r;}
 }
 static final class Pending{
  final String kind,token,sha;final long revision;final JSONObject preview;final PublicCaptureBridge070.Goal goal;final List<String> ids;
  Pending(String k,long r,JSONObject p,PublicCaptureBridge070.Goal g,List<String> i)throws Exception{kind=k;revision=r;token=id();preview=p;sha=GoalContract068.digest(p);goal=g;ids=i;}
 }
 final boolean enabled;private final Portable070.MacProvider key;private final Current active;private final LongSupplier now;
 final String scope=id();private long revision,sequence;private boolean closed;
 private Open pendingOpen;private Pending pending;private BrowserPanel.Entry current;private LinkedSection070.Source raw;private BrowserPanel.Entry rawEntry;private JSONObject linkOffer;private LinkedSection070.Scope linkScope;private LinkedSection070.Follow follow;private String offerToken,followToken,followSha;private TypedResearch071.Review typedReview;private TypedResearch071.Goal lastTypedGoal;private JSONObject lastTypedReceipt;
 private final LinkedHashMap<BrowserPanel.Entry,Seen> observed=new LinkedHashMap<>();
 private final List<Seen> pins=new ArrayList<>();
 NativeBrowserReview070(boolean e,Portable070.MacProvider k,Current a,LongSupplier n){enabled=e;key=k;active=a;now=n;req(!e||(k!=null&&a!=null&&n!=null));}
 static void req(boolean b){if(!b)throw new IllegalArgumentException("Unverified browser review");}
 static String id(){return UUID.randomUUID().toString().replace("-","")+UUID.randomUUID().toString().replace("-","");}
 void guard()throws Exception{req(enabled&&!closed&&active.accepted(scope));ResearchStop059.check();}
 private JSONObject cloneJson(JSONObject j)throws Exception{return new JSONObject(GoalContract068.canonical(j));}
 private String tag(String purpose,JSONObject b)throws Exception{
  byte[] signed=key.sign(Portable070.utf8(DOMAIN+GoalContract068.canonical(new JSONObject().put("purpose",purpose).put("body",b))));req(signed!=null&&signed.length==32);return Portable070.hex(signed);
 }
 private JSONObject sign(String purpose,JSONObject b)throws Exception{return new JSONObject().put("body",b).put("mac",tag(purpose,b));}
 private JSONObject checked(JSONObject r)throws Exception{return checked(r,true);}
 private JSONObject checked(JSONObject r,boolean fresh)throws Exception{
  guard();JSONObject b=r.getJSONObject("body");req(r.length()==2&&MessageDigest.isEqual(Portable070.unhex(r.getString("mac")),Portable070.unhex(tag("source",b))));
  req(b.getInt("version")==1&&b.getString("scope").equals(scope)&&b.getString("capture_question_sha").equals(GoalContract068.digest("browser_public_selection070")));
  long at=b.getLong("captured_ms"),t=now.getAsLong();req(at>=0&&at<=t&&(!fresh||t<b.getLong("expires_ms"))&&b.getLong("expires_ms")-at==TTL);
  JSONArray sources=b.getJSONArray("sources");req(sources.length()==1);JSONObject s=sources.getJSONObject(0);String url=s.getString("url");PublicWeb.validate(new java.net.URI(url));
  req(b.getString("topic_sha").equals(GoalContract068.digest(url))&&s.getString("origin_sha").equals(GoalContract068.digest(new JSONObject().put("url",url).put("raw_sha",s.getString("raw_sha")))));
  JSONArray rows=s.getJSONArray("rows");req(rows.length()>0&&rows.length()<=24);return s;
 }
 synchronized void scopeChanged072()throws Exception{guard();change();}
 private void change(){revision++;pending=null;pendingOpen=null;linkOffer=null;linkScope=null;follow=null;offerToken=null;followToken=null;followSha=null;typedReview=null;}
 synchronized Open prepareOpen(String address,boolean explicitUser)throws Exception{
  guard();req(explicitUser);String url=BrowserPolicy.address(address);PublicWeb.validate(new java.net.URI(url));
  // Only a valid accepted address replaces the previous pending open. No GET.
  Open o=new Open(url,revision);pendingOpen=o;return o;
 }
 private synchronized void openOwned(Open o)throws Exception{guard();req(o!=null&&pendingOpen==o&&o.revision==revision);}
 Captured read(Open o,Reader reader,boolean explicitUser)throws Exception{
  synchronized(this){openOwned(o);req(explicitUser&&!o.used&&reader!=null);TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);o.used=true;}
  final PublicCaptureBridge070.Observation[] captured={null};final PublicWeb.Page[] observedPage={null};
  // This is the exact already user-requested browser GET; not fallback or refetch.
  PublicWeb.Page page=reader.read(o.url,(actual,raw,type,p)->{
   openOwned(o);req(captured[0]==null&&actual.equals(o.url)&&p.url.equals(o.url)&&type.split(";",2)[0].trim().equalsIgnoreCase("text/html"));
   captured[0]=new PublicCaptureBridge070.Observation(actual,type,raw,p.documentRows);observedPage[0]=p;
  });
  openOwned(o);req(captured[0]!=null&&page==observedPage[0]&&page.url.equals(o.url));
  PublicCaptureBridge070.Observation obs=captured[0];
  String base=PageCharset059.decode(obs.raw,"text/html");req(base.equals(PageCharset059.decode(obs.raw,obs.type)));
  List<String> rows=PublicCaptureBridge070.rows(base);rows.retainAll(obs.documentRows.subList(0,Math.min(128,obs.documentRows.size())));rows=new ArrayList<>(rows.subList(0,Math.min(24,rows.size())));req(!rows.isEmpty());
  long at=now.getAsLong();req(at>=0&&at<=Long.MAX_VALUE-TTL);
  JSONObject origin=new JSONObject().put("url",o.url).put("raw_sha",ArtifactPhoto.sha(obs.raw));
  JSONObject source=new JSONObject(origin.toString()).put("rows",new JSONArray(rows)).put("origin_sha",GoalContract068.digest(origin));
  JSONObject body=new JSONObject().put("version",1).put("scope",scope).put("topic_sha",GoalContract068.digest(o.url)).put("capture_question_sha",GoalContract068.digest("browser_public_selection070")).put("captured_ms",at).put("expires_ms",at+TTL).put("sources",new JSONArray().put(source));
  req(GoalContract068.bounded(body,60000));
  JSONArray links=new JSONArray();for(String[] l:page.links)links.put(new JSONObject().put("url",l[0]).put("label",l[1]));
  JSONObject evidence=new JSONObject().put("kind","web").put("url",page.url).put("host",new java.net.URI(page.url).getHost()).put("links",links).put("excerpts",new JSONArray(page.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(page)).put("read_at_epoch_ms",at);
  if(page.tableCapture!=null)evidence.put("table_capture",WebTables055.json(page.tableCapture));
  if(page.sourceDates065.length()>0)evidence.put("source_dates065",page.sourceDates065);
  if(page.sourceIdentity065.length()>0)evidence.put("source_identity065",page.sourceIdentity065);
  BrowserPanel.Entry entry=new BrowserPanel.Entry(page.url,page.text,evidence,page.links);
  openOwned(o);return new Captured(o,entry,sign("source",body),new LinkedSection070.Source(o.url,o.url,obs.raw));
 }
 synchronized void acceptDisplayed(Captured c,BrowserPanel.Entry shown,boolean renderSucceeded)throws Exception{
  guard();req(c!=null);openOwned(c.open);req(c.open.used&&renderSucceeded&&shown==c.entry);
  JSONObject source=checked(c.receipt);req(source.getString("url").equals(shown.address)&&shown.evidence.optString("url").equals(shown.address));
  observed.put(shown,new Seen(++sequence,shown,cloneJson(c.receipt)));while(observed.size()>25)observed.remove(observed.keySet().iterator().next());
  current=shown;rawEntry=shown;raw=c.raw;change();
 }
 synchronized void abort(Open o){if(pendingOpen==o)pendingOpen=null;}
 synchronized void navigateDisplayed(BrowserPanel.Entry e)throws Exception{guard();if(e!=current){raw=null;rawEntry=null;}current=e;change();}
 private Seen seenCurrent()throws Exception{guard();Seen s=observed.get(current);req(s!=null&&s.entry==current);checked(s.receipt);return s;}
 private JSONObject preview(Seen s)throws Exception{return preview(s,true);}
 private JSONObject preview(Seen s,boolean fresh)throws Exception{
  JSONObject src=checked(s.receipt,fresh);return new JSONObject().put("entry_id",s.id).put("url",src.getString("url")).put("receipt_id",GoalContract068.digest(s.receipt)).put("rows",src.getJSONArray("rows")).put("captured_ms",s.receipt.getJSONObject("body").getLong("captured_ms"));
 }
 synchronized JSONObject offerPin(BrowserPanel.Entry shown,boolean explicitEvent)throws Exception{
  req(explicitEvent&&shown==current&&pins.size()<3);Seen s=seenCurrent();JSONObject v=preview(s);for(Seen pin:pins)req(!pin.entry.address.equals(s.entry.address));
  pending=new Pending("pin",revision,v,null,null);linkOffer=null;follow=null;typedReview=null;return new JSONObject().put("token",pending.token).put("preview",cloneJson(v)).put("display_sha",pending.sha).put("network_attempted",false);
 }
 private Pending own(String kind,String token,String sha,boolean event)throws Exception{
  guard();Pending p=pending;req(event&&p!=null&&p.kind.equals(kind)&&p.revision==revision&&token!=null&&MessageDigest.isEqual(Portable070.utf8(p.token),Portable070.utf8(token))&&p.sha.equals(sha));return p;
 }
 synchronized JSONArray approvePin(String token,String sha,boolean explicitEvent)throws Exception{
  Pending p=own("pin",token,sha,explicitEvent);Seen s=seenCurrent();req(p.sha.equals(GoalContract068.digest(preview(s)))&&pins.size()<3);
  for(Seen pin:pins)req(!pin.entry.address.equals(s.entry.address));pins.add(s);change();return pinned();
 }
 synchronized JSONArray pinned()throws Exception{guard();JSONArray a=new JSONArray();for(Seen s:pins)a.put(preview(s,false));return cloneJson(new JSONObject().put("rows",a)).getJSONArray("rows");}
 synchronized boolean pinSelectable072(String receiptId)throws Exception{
  guard();for(Seen s:pins)if(GoalContract068.digest(s.receipt).equals(receiptId)){checked(s.receipt,false);return now.getAsLong()<s.receipt.getJSONObject("body").getLong("expires_ms");}return false;
 }
 synchronized JSONArray removePin072(String receiptId,boolean explicitEvent)throws Exception{
  guard();req(explicitEvent&&receiptId!=null);Seen target=null;
  for(Seen s:pins)if(GoalContract068.digest(s.receipt).equals(receiptId))target=s;
  req(target!=null);checked(target.receipt,false);guard();pins.remove(target);change();return pinned();
 }
 private List<Seen> selected(List<String> ids)throws Exception{
  req(ids!=null&&ids.size()>=2&&ids.size()<=3&&new HashSet<>(ids).size()==ids.size());List<Seen> chosen=new ArrayList<>();
  for(String id:ids){Seen match=null;for(Seen s:pins)if(GoalContract068.digest(s.receipt).equals(id)){checked(s.receipt);match=s;}req(match!=null);chosen.add(match);}return chosen;
 }
 synchronized JSONObject offerCompare(List<String> ids,String question,List<PublicCaptureBridge070.Criterion> criteria,boolean explicitEvent)throws Exception{
  guard();req(explicitEvent);List<Seen> chosen=selected(ids);List<String> urls=new ArrayList<>();for(Seen s:chosen)urls.add(s.entry.address);
  PublicCaptureBridge070.Goal goal=new PublicCaptureBridge070.Goal(scope,question,"browser_selected_sources070",criteria,urls,true);
  // Existing goalRecord expects precisely two direct URLs. Validate criteria
  // with two actual selected addresses, then bind all actual selected URLs.
  JSONObject g=PublicCaptureBridge070.goalRecord(new PublicCaptureBridge070.Goal(scope,question,goal.topic,criteria,urls.subList(0,2),true));g.put("urls",new JSONArray(urls));
  JSONObject plan=new JSONObject().put("goal",g).put("receipt_ids",new JSONArray(ids)).put("revision",revision);
  pending=new Pending("compare",revision,plan,goal,new ArrayList<>(ids));linkOffer=null;follow=null;typedReview=null;
  return new JSONObject().put("token",pending.token).put("plan",cloneJson(plan)).put("plan_sha",pending.sha).put("network_attempted",false);
 }
 synchronized JSONObject executeCompare(String token,String sha,boolean explicitEvent)throws Exception{
  Pending p=own("compare",token,sha,explicitEvent);List<Seen> chosen=selected(p.ids);JSONArray receipts=new JSONArray(),sources=new JSONArray();
  for(Seen s:chosen){checked(s.receipt);receipts.put(s.receipt);sources.put(new JSONObject().put("url",s.entry.address).put("receipt_id",GoalContract068.digest(s.receipt)).put("captured_ms",s.receipt.getJSONObject("body").getLong("captured_ms")));}
  JSONArray values=PublicCaptureBridge070.evaluate(p.goal,receipts);
  // Add captured time to the exact returned source refs without altering spans.
  for(int i=0;i<values.length();i++){JSONArray ev=values.getJSONObject(i).getJSONArray("evidence");for(int j=0;j<ev.length();j++){JSONObject e=ev.getJSONObject(j);for(int k=0;k<sources.length();k++){JSONObject src=sources.getJSONObject(k);if(src.getString("receipt_id").equals(e.getString("receipt_id")))e.put("captured_ms",src.getLong("captured_ms"));}}}
  JSONObject b=new JSONObject().put("kind","visible_browser_comparison070_HOLD").put("plan_sha",sha).put("sources",sources).put("criteria",values).put("truth_verified",false).put("network_attempted",false);
  req(GoalContract068.bounded(b,160000));guard();JSONObject out=sign("comparison",b);change();return out;
 }

 // Prototype-only additional same-URL observation operation; no new fetch or UI mount.
 private Seen[] revisionPair071(String pinId,BrowserPanel.Entry shown)throws Exception{
  guard();req(shown!=null&&shown==current&&pinId!=null);Seen fresh=seenCurrent(),old=null;for(Seen pin:pins)if(GoalContract068.digest(pin.receipt).equals(pinId))old=pin;req(old!=null);checked(old.receipt);checked(fresh.receipt);
  JSONObject a=BrowserRevision071.meta(old.receipt),b=BrowserRevision071.meta(fresh.receipt);req(old.id<fresh.id&&old.entry.address.equals(fresh.entry.address)&&a.getString("url").equals(b.getString("url"))&&a.getString("url").equals(shown.address)&&a.getLong("captured_ms")<b.getLong("captured_ms")&&!a.getString("receipt_id").equals(b.getString("receipt_id")));return new Seen[]{old,fresh};
 }
 synchronized String availableRevisionPin071(BrowserPanel.Entry shown)throws Exception{
  guard();if(shown==null||shown!=current)return null;for(Seen pin:pins){if(!pin.entry.address.equals(shown.address))continue;String id=GoalContract068.digest(pin.receipt);try{revisionPair071(id,shown);return id;}catch(IllegalArgumentException held){return null;}}return null;
 }
 private JSONObject revisionRecord071(Seen[] pair,PublicCaptureBridge070.Goal g,String pinId)throws Exception{
  return new JSONObject().put("scope",scope).put("revision",revision).put("old_pin_id",pinId).put("current_entry_id",pair[1].id).put("goal",BrowserRevision071.record(g)).put("before",BrowserRevision071.meta(pair[0].receipt)).put("after",BrowserRevision071.meta(pair[1].receipt)).put("network_required",false);
 }
 synchronized JSONObject offerRevision071(String pinId,BrowserPanel.Entry shown,String question,List<PublicCaptureBridge070.Criterion> criteria,boolean event,boolean pilot)throws Exception{
  req(pilot&&event);Seen[] pair=revisionPair071(pinId,shown);PublicCaptureBridge070.Goal g=new PublicCaptureBridge070.Goal(scope,question,BrowserRevision071.PURPOSE,criteria,Collections.singletonList(shown.address),true);BrowserRevision071.record(g);change();JSONObject record=revisionRecord071(pair,g,pinId);pending=new Pending("revision071",revision,record,g,Collections.singletonList(pinId));return new JSONObject().put("token",pending.token).put("plan",cloneJson(record)).put("plan_sha",pending.sha).put("network_attempted",false);
 }
 synchronized JSONObject executeRevision071(String token,String sha,boolean event,boolean pilot)throws Exception{
  req(pilot);Pending p=own("revision071",token,sha,event);Seen[] pair=revisionPair071(p.ids.get(0),current);req(p.sha.equals(GoalContract068.digest(revisionRecord071(pair,p.goal,p.ids.get(0)))));JSONObject b=BrowserRevision071.result(sha,p.goal,pair[0].receipt,pair[1].receipt);req(GoalContract068.bounded(b,60000));guard();req(pending==p);JSONObject out=sign(BrowserRevision071.PURPOSE,b);change();return out;
 }
 synchronized boolean verifyRevision071(JSONObject plan,JSONObject receipt,PublicCaptureBridge070.Goal g)throws Exception{
  req(plan.getString("scope").equals(scope)&&!plan.getBoolean("network_required")&&receipt.length()==2);Seen[] pair=revisionPair071(plan.getString("old_pin_id"),current);req(plan.getLong("current_entry_id")==pair[1].id&&GoalContract068.canonical(plan.getJSONObject("goal")).equals(GoalContract068.canonical(BrowserRevision071.record(g)))&&GoalContract068.canonical(plan.getJSONObject("before")).equals(GoalContract068.canonical(BrowserRevision071.meta(pair[0].receipt)))&&GoalContract068.canonical(plan.getJSONObject("after")).equals(GoalContract068.canonical(BrowserRevision071.meta(pair[1].receipt))));JSONObject expected=BrowserRevision071.result(GoalContract068.digest(plan),g,pair[0].receipt,pair[1].receipt);req(GoalContract068.canonical(expected).equals(GoalContract068.canonical(receipt.getJSONObject("body")))&&MessageDigest.isEqual(Portable070.unhex(receipt.getString("mac")),Portable070.unhex(tag(BrowserRevision071.PURPOSE,expected))));return true;
 }
 synchronized JSONObject offerLinks(BrowserPanel.Entry shown,String root,boolean event)throws Exception{
  guard();req(event&&shown==current&&shown==rawEntry&&raw!=null);Seen seen=seenCurrent();
  LinkedSection070.Scope s=new LinkedSection070.Scope(scope,seen.id,root,shown.address,true);final long rev=revision;final LinkedSection070.Source source=raw;
  String sha=GoalContract068.digest(s.record());LinkedSection070.Current activeScope=x->linkCurrent(sha,x,rev,source,shown);
  JSONObject proposal=LinkedSection070.offer(key,s,source,now.getAsLong(),activeScope,true,true);linkOffer=proposal;linkScope=s;offerToken=id();follow=null;pending=null;typedReview=null;
  return new JSONObject().put("offer_token",offerToken).put("links",cloneJson(proposal.getJSONObject("body")).getJSONArray("links")).put("network_attempted",false);
 }
 private synchronized boolean linkCurrent(String expected,String actual,long rev,LinkedSection070.Source source,BrowserPanel.Entry shown)throws Exception{guard();return expected.equals(actual)&&revision==rev&&raw==source&&current==shown&&rawEntry==shown;}
 synchronized JSONObject prepareFollow(String token,int index,String symbol,String phrase,boolean event)throws Exception{
  guard();req(event&&linkOffer!=null&&token!=null&&token.equals(offerToken)&&raw!=null&&current==rawEntry);
  final long rev=revision;final LinkedSection070.Source source=raw;final BrowserPanel.Entry shown=current;final String scopeSha=GoalContract068.digest(linkScope.record());
  List<PublicCaptureBridge070.Criterion> criteria=Arrays.asList(new PublicCaptureBridge070.Criterion("symbol","literal",symbol),new PublicCaptureBridge070.Criterion("fragment","literal",phrase));
  LinkedSection070.Follow f=new LinkedSection070.Follow(key,linkScope,source,linkOffer,index,"Jak działa "+symbol+"? Sprawdź: "+phrase,symbol,criteria,x->linkCurrent(scopeSha,x,rev,source,shown),now,true);
  JSONObject p=f.preview();follow=f;followToken=id();followSha=p.getString("plan_sha");return p.put("token",followToken);
 }
 JSONObject executeFollow(String token,String sha,boolean event,LinkedSection070.Reader reader)throws Exception{
  final LinkedSection070.Follow f; synchronized(this){guard();req(event&&follow!=null&&token!=null&&token.equals(followToken)&&sha.equals(followSha));f=follow;}
  if(f.preview().getBoolean("network_required"))TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);JSONObject out=f.run(sha,true,reader);synchronized(this){guard();req(follow==f);change();}return out;
 }
 synchronized boolean followNeedsNetwork071(String token,String sha)throws Exception{guard();req(follow!=null&&token!=null&&token.equals(followToken)&&sha.equals(followSha));return follow.preview().getBoolean("network_required");}
 synchronized JSONObject prepareTyped071(String question,List<TypedResearch071.Criterion> criteria,boolean event)throws Exception{
  guard();req(event);TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
  String query=CurrentResearch066.request(question),route=query==null?"natural":"current";if(query==null)query=ResearchPolicy.query(question);if(query==null){query=ResearchPolicy.explicitReadQuery(question);route="explicit";}
  TypedResearch071.Goal g=new TypedResearch071.Goal(scope,question,query,route,criteria,true);final long rev=revision;final TypedResearch071.Review[] holder={null};TypedResearch071.Review r=new TypedResearch071.Review(key,g,sha->typedCurrent071(rev,holder[0]),now,true);JSONObject p=r.preview();pending=null;linkOffer=null;follow=null;typedReview=r;holder[0]=r;return p;
 }
 private synchronized boolean typedCurrent071(long rev,TypedResearch071.Review owner)throws Exception{guard();return rev==revision&&(owner==null||typedReview==owner);}
 JSONObject executeTyped071(String token,String sha,boolean event,TypedResearch071.Searcher search,TypedResearch071.Reader reader)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);final TypedResearch071.Review r;synchronized(this){guard();req(event&&typedReview!=null);r=typedReview;}
  JSONObject out=r.run(token,sha,true,search,reader);synchronized(this){guard();req(typedReview==r&&TypedResearch071.verify(key,r.goal,out,now.getAsLong()));lastTypedGoal=r.goal;lastTypedReceipt=cloneJson(out);change();}return out;
 }
 synchronized JSONObject lastTyped071()throws Exception{guard();req(lastTypedGoal!=null&&lastTypedReceipt!=null&&TypedResearch071.verify(key,lastTypedGoal,lastTypedReceipt,now.getAsLong()));return cloneJson(lastTypedReceipt);}
 synchronized boolean canPin(BrowserPanel.Entry shown){try{guard();req(shown==current&&pins.size()<3);Seen s=seenCurrent();for(Seen pin:pins)req(!pin.entry.address.equals(s.entry.address));return true;}catch(Exception e){return false;}}
 synchronized boolean canLink(BrowserPanel.Entry shown){try{guard();req(shown==current&&shown==rawEntry&&raw!=null);seenCurrent();return true;}catch(Exception e){return false;}}
 synchronized void close(){closed=true;observed.clear();pins.clear();current=null;raw=null;rawEntry=null;lastTypedGoal=null;lastTypedReceipt=null;change();}
}
