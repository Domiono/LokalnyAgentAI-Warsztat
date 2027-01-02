package pl.localagent.ai;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.text.InputType;
import android.view.View;
import android.widget.*;
import org.json.*;
import java.net.URI;
import java.util.*;
import java.util.concurrent.*;
/** In-app public text browser. Remote HTML is never executed or rendered raw. */
final class BrowserPanel extends LinearLayout {
 interface ToChat {void accept(String title,String answer,JSONObject anchor);}
 static final int VISUAL_REQUEST=110;
 static final class Entry {
  final String address,text;final JSONObject evidence;final List<String[]> links;
  Entry(String a,String t,JSONObject e,List<String[]> l){address=a;text=t;evidence=e;links=l;}
 }
 private final Activity host;private final ToChat callback;private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private final EditText field;private final TextView message,body;private final LinearLayout links;private final ScrollView scroll;
 private final Button share,external,back,forward066;private final ArrayDeque<Entry> history=new ArrayDeque<>(),future066=new ArrayDeque<>();
 private Entry current;private boolean loading=false,closed=false;
 interface VisualOwner076 {String stamp()throws Exception;}
 private VisualOwner076 visualOwner076;private final VisualHandoff076.Ticket visualTicket076=new VisualHandoff076.Ticket();
 // Optional audited host review, default OFF; ordinary browser unchanged.
 private NativeBrowserReview070 review070;private BrowserReviewUi071 reviewUi071;private BrowserReviewUi071.Owner owner071;private Button reviewButton071,scopeButton072;
 BrowserPanel(Activity a,ToChat callback){super(a);host=a;this.callback=callback;setOrientation(VERTICAL);setBackgroundColor(Color.rgb(20,21,24));setPadding(dp(12),dp(8),dp(12),dp(8));
  TextView heading=text("Internet Boba",20);heading.setTypeface(null,android.graphics.Typeface.BOLD);addView(heading);
  TextView hint=text("Publiczne strony i wyszukiwanie. Tryb tekstowy, bez logowania i skryptów.",13);addView(hint);
  LinearLayout row=new LinearLayout(a);row.setGravity(android.view.Gravity.CENTER_VERTICAL);addView(row);
  field=new EditText(a);field.setSingleLine(true);field.setTextColor(Color.WHITE);field.setHintTextColor(Color.LTGRAY);field.setTextSize(15);field.setHint("Adres lub hasło do wyszukania");field.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_URI);field.setSelectAllOnFocus(true);field.setSaveEnabled(false);row.addView(field,new LayoutParams(0,dp(52),1));
  Button open=button("Otwórz",v->submitInput());row.addView(open,new LayoutParams(-2,dp(48)));
  field.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_GO);field.setOnEditorActionListener((v,id,event)->{if(id==android.view.inputmethod.EditorInfo.IME_ACTION_GO){submitInput();return true;}return false;});
  LinearLayout src=new LinearLayout(a);addView(src);src.addView(button("Wikipedia",v->search("wiki")),new LayoutParams(0,-2,1));src.addView(button("GitHub",v->search("github")),new LayoutParams(0,-2,1));src.addView(button("Sieć",v->search("web")),new LayoutParams(0,-2,1));
  Button searchExternal=button("Otwórz wizualną przeglądarkę Boba",v->{String value=field.getText().toString().trim();try{openVisual(value.isEmpty()?"":VisualWebPolicy.input(value));}catch(Exception e){say(e.getMessage());}});addView(searchExternal);
  reviewButton071=button("Przegląd cytatów (test)",v->{if(!loading&&reviewUi071!=null)reviewUi071.menu();});reviewButton071.setVisibility(View.GONE);addView(reviewButton071);
  scopeButton072=button("WWW: standardowo",v->changeScope072());scopeButton072.setVisibility(View.GONE);addView(scopeButton072);
  message=text("Wpisz adres publicznej strony lub wybierz źródło wyszukiwania.",13);message.setTextColor(Color.rgb(166,198,189));addView(message);
  scroll=new ScrollView(a);scroll.setFillViewport(true);addView(scroll,new LayoutParams(-1,0,1));LinearLayout content=new LinearLayout(a);content.setOrientation(VERTICAL);scroll.addView(content);body=text("",16);body.setTextIsSelectable(true);content.addView(body);links=new LinearLayout(a);links.setOrientation(VERTICAL);content.addView(links);
  LinearLayout actions=new LinearLayout(a);addView(actions);back=button("Wstecz",v->goBack());forward066=button("Dalej",v->goForward066());share=button("Do rozmowy",v->{Entry e=current;if(!loading&&e!=null)callback.accept(e.address,e.text,e.evidence);});external=button("Pełna strona",v->{Entry e=current;if(!loading&&e!=null&&"web".equals(e.evidence.optString("kind")))try{openVisual(VisualWebPolicy.validate(e.address).toString());}catch(Exception ex){say(ex.getMessage());}});actions.addView(back,new LayoutParams(0,-2,1));actions.addView(forward066,new LayoutParams(0,-2,1));actions.addView(share,new LayoutParams(0,-2,1));actions.addView(external,new LayoutParams(0,-2,1));refresh();
 }
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private TextView text(String s,int size){TextView v=new TextView(host);v.setText(s);v.setTextColor(Color.WHITE);v.setTextSize(size);v.setPadding(dp(5),dp(6),dp(5),dp(6));return v;}
 private Button button(String s,View.OnClickListener fn){Button b=new Button(host);b.setText(s);b.setAllCaps(false);b.setOnClickListener(fn);return b;}
 private void say(String s){message.setText(s==null?"Nie udało się wykonać operacji.":s);}
 private void refresh(){refreshCeiling072();if(reviewButton071!=null)reviewButton071.setEnabled(!loading);back.setEnabled(!loading&&!history.isEmpty());forward066.setEnabled(!loading&&!future066.isEmpty());share.setEnabled(!loading&&current!=null);external.setEnabled(!loading&&current!=null&&"web".equals(current.evidence.optString("kind")));}
 void installVisualOwner076(VisualOwner076 owner){visualOwner076=owner;}
 void openVisual(String u){try(TurnCeiling071.Scope scoped=reviewScope071()){if(loading||closed||getVisibility()!=View.VISIBLE||visualTicket076.pending()||visualOwner076==null)return;if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){say(TurnCeiling071.MESSAGE);return;}try{
  final String stamp=visualOwner076.stamp();final String ticket=visualTicket076.issue(stamp);
  host.startActivityForResult(new Intent(host,VisualBrowserActivity.class).putExtra("address",u).putExtra(VisualHandoff076.EXTRA,ticket),VISUAL_REQUEST);
 }catch(Exception e){visualTicket076.cancel();say("Nie udało się otworzyć wizualnej przeglądarki.");}}}
 void cancelVisual076(String ticket){if(ticket==null)visualTicket076.cancel();else visualTicket076.cancel(ticket);}
 String acceptVisual076(String ticket,String address){try(TurnCeiling071.Scope scoped=reviewScope071()){
  String stamp=null,selected=null;boolean allowed=!loading&&!closed&&getVisibility()==View.VISIBLE&&visualOwner076!=null&&TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ);
  if(allowed)try{stamp=visualOwner076.stamp();selected=BrowserPolicy.address(address);}catch(Exception e){allowed=false;}
  if(!visualTicket076.accept(ticket,stamp,allowed)){say(TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)?"Nie potwierdzono bieżącego wybranego adresu.":TurnCeiling071.MESSAGE);return null;}
  return selected;
 }}
 void openFromVisual(String address){open(address);} // accepted address handoff is a fresh read, not visual DOM capture.
 // Host-only integration points. Expose exact returned preview in a review
 // dialog; never approve using an old token or a user/model-supplied URL.
 void configureReview070(NativeBrowserReview070 next)throws Exception{
  if(loading||closed||next==null||review070!=null)throw new IllegalStateException("Public review unavailable");
  next.guard();review070=next;if(current!=null)next.navigateDisplayed(current);
 }
 void installReview071(BrowserReviewUi071.Owner owner){owner071=owner;reviewUi071=new BrowserReviewUi071(host,this,owner);reviewButton071.setVisibility(View.VISIBLE);scopeButton072.setVisibility(View.VISIBLE);refreshCeiling072();}
 boolean scopeReady072(){return !loading&&!closed&&owner071!=null&&getVisibility()==View.VISIBLE;}
 void refreshCeiling072(){if(scopeButton072!=null&&owner071!=null){scopeButton072.setText(BrowserScope072.label(owner071.ceiling()));scopeButton072.setEnabled(!loading&&!closed);}}
 private void changeScope072(){if(!scopeReady072()){say("Trwa operacja lub przeglądarka jest niedostępna.");return;}try{
  TurnCeiling071.Mode expected=owner071.ceiling();owner071.changeCeiling072(expected,BrowserScope072.opposite(expected));refreshCeiling072();say(owner071.ceiling()==TurnCeiling071.Mode.LOCAL_ONLY?"Tryb lokalny WWW i następnej wiadomości. Zachowane cytaty pozostają dostępne.":"Zakres standardowy WWW i następnej wiadomości. Nie uruchomiłem połączenia.");
 }catch(Exception held){refreshCeiling072();say("Nie potwierdzono zmiany zakresu.");}}
 NativeBrowserReview070 currentReview071(){return review070;}
 private TurnCeiling071.Scope reviewScope071(){return TurnCeiling071.enter(owner071==null?TurnCeiling071.current():owner071.ceiling());}
 void reviewMessage071(String msg){say(msg);}
 void resetReview071(){if(review070!=null){review070.close();review070=null;loading=false;refresh();say("Przegląd zakończony. Zachowane cytaty usunięte z sesji.");}}
 JSONObject offerLinks071(String root)throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.offerLinks(current,root,true);}
 JSONObject prepareFollow071(String token,int i,String symbol,String phrase)throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.prepareFollow(token,i,symbol,phrase,true);}
 void executeFollow071(NativeBrowserReview070 owner,String token,String sha,java.util.function.Consumer<JSONObject> result)throws Exception{try(TurnCeiling071.Scope scoped=reviewScope071()){
  if(owner.followNeedsNetwork071(token,sha))TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);if(loading||closed||review070!=owner)throw new IllegalStateException();owner.guard();loading=true;refresh();say("Sprawdzam zatwierdzoną sekcję…");worker.submit(TurnCeiling071.bind(()->{try{JSONObject r=owner.executeFollow(token,sha,true,PublicWeb::readPage).getJSONObject("body");host.runOnUiThread(()->{if(closed||review070!=owner)return;loading=false;refresh();say("Sprawdzanie sekcji zakończone.");result.accept(r);});}catch(Exception e){host.runOnUiThread(()->{if(closed||review070!=owner)return;loading=false;refresh();say("Nie potwierdzono odczytu sekcji. Bez ponawiania.");});}}));
 }}
 JSONObject prepareTyped071(String question,List<TypedResearch071.Criterion> criteria)throws Exception{try(TurnCeiling071.Scope scoped=reviewScope071()){if(loading||closed||review070==null)throw new IllegalStateException();TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);return review070.prepareTyped071(question,criteria,true);}}
 void executeTyped071(NativeBrowserReview070 owner,String token,String sha,java.util.function.Consumer<JSONObject> result)throws Exception{try(TurnCeiling071.Scope scoped=reviewScope071()){
  if(loading||closed||review070!=owner)throw new IllegalStateException();TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);owner.guard();loading=true;refresh();say("Szukam zatwierdzonych publicznych pól…");worker.submit(TurnCeiling071.bind(()->{try{JSONObject r=owner.executeTyped071(token,sha,true,PublicSearch::general,PublicWeb::readPage).getJSONObject("body");host.runOnUiThread(()->{if(closed||review070!=owner)return;loading=false;refresh();say("Wyszukiwanie zakończone.");result.accept(r);});}catch(Exception e){host.runOnUiThread(()->{if(closed||review070!=owner)return;loading=false;refresh();say("Nie potwierdzono zakresu lub odczytu.");});}}));
 }}
 boolean canRevision071(){try{if(loading||closed||review070==null)return false;return review070.availableRevisionPin071(current)!=null;}catch(Exception held){return false;}}
 JSONObject offerRevision071(String question,List<PublicCaptureBridge070.Criterion> criteria)throws Exception{try(TurnCeiling071.Scope scoped=reviewScope071()){if(loading||closed||review070==null)throw new IllegalStateException();String pin=review070.availableRevisionPin071(current);if(pin==null)throw new IllegalStateException();return review070.offerRevision071(pin,current,question,criteria,true,true);}}
 JSONObject executeRevision071(String token,String sha)throws Exception{try(TurnCeiling071.Scope scoped=reviewScope071()){if(loading||closed||review070==null)throw new IllegalStateException();return review070.executeRevision071(token,sha,true,true);}}
 JSONObject offerPin070()throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.offerPin(current,true);}
 JSONArray approvePin070(String token,String sha)throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.approvePin(token,sha,true);}
 JSONObject offerCompare070(java.util.List<String> ids,String question,java.util.List<PublicCaptureBridge070.Criterion> criteria)throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.offerCompare(ids,question,criteria,true);}
 JSONObject executeCompare070(String token,String sha)throws Exception{if(loading||closed||review070==null)throw new IllegalStateException();return review070.executeCompare(token,sha,true);}
 private void notifyReview070(Entry entry){if(review070!=null)try{review070.navigateDisplayed(entry);}catch(Exception stale){say("Nie potwierdzono aktywnego przeglądu.");}}
 private void openReview070(String url){
  if(loading||closed||review070==null)return;NativeBrowserReview070 owner=review070;final NativeBrowserReview070.Open permit;
  try{permit=owner.prepareOpen(url,true);}catch(Exception e){say("Nie potwierdzono publicznego odczytu.");return;}
  hideKeyboard();loading=true;say("Odczytuję "+url+"…");refresh();
  worker.submit(TurnCeiling071.bind(()->{try{
   NativeBrowserReview070.Captured c=owner.read(permit,PublicWeb::readPage,true);
   host.runOnUiThread(()->{
    if(closed||review070!=owner){owner.abort(permit);return;}
    Entry previous=current;
    try{
     current=c.entry;loading=false;render();owner.acceptDisplayed(c,current,true);
     if(previous!=null){history.addLast(previous);while(history.size()>12)history.removeFirst();}future066.clear();refresh();say("Odczyt gotowy. Możesz jawnie przypiąć zachowane cytaty.");
    }catch(Exception e){owner.abort(permit);current=previous;loading=false;render();say("Nie potwierdzono odczytu; poprzedni wynik pozostaje bez zmian.");}
   });
  }catch(Exception e){owner.abort(permit);host.runOnUiThread(()->{if(closed||review070!=owner)return;loading=false;refresh();say("Nie potwierdzono odczytu: "+PublicWeb.issue(e)+". Nie pobieram ponownie ani innym sposobem.");});}}));
 }

 boolean openSavedSource067(JSONObject a,int number,String url){
  if(loading||closed)return false;Entry entry=BrowserSource067.snapshot(a,number,url);if(entry==null)return false;
  hideKeyboard();if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}future066.clear();current=entry;notifyReview070(current);render();say("Zachowany odczyt z rozmowy, bez ponownego połączenia.");return true;
 }

 private interface Fetch {Entry get()throws Exception;}
 private void fetch(String label,Fetch request){if(loading||closed)return;hideKeyboard();loading=true;say(label);refresh();worker.submit(TurnCeiling071.bind(()->{try{Entry result=request.get();host.runOnUiThread(()->{if(closed)return;if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}future066.clear();current=result;loading=false;notifyReview070(current);render();say("Odczyt gotowy. Możesz przenieść wynik do rozmowy.");});}catch(Exception e){String msg=PublicWeb.issue(e);host.runOnUiThread(()->{if(closed)return;loading=false;refresh();say("Nie potwierdzono odczytu: "+msg+". Poprzedni wynik, jeśli jest, pozostaje bez zmian.");});}}));}
 private void open(String text){try(TurnCeiling071.Scope scoped=reviewScope071()){if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){say(TurnCeiling071.MESSAGE);return;}final String url;try{url=BrowserPolicy.address(text);}catch(Exception e){say(e.getMessage());return;}if(review070!=null){openReview070(url);return;}fetch("Odczytuję "+url+"…",()->{PublicWeb.Page p=PublicWeb.readPage(url);JSONArray rows=new JSONArray();for(String[] l:p.links)rows.put(new JSONObject().put("url",l[0]).put("label",l[1]));JSONObject evidence=new JSONObject().put("kind","web").put("url",p.url).put("host",new URI(p.url).getHost()).put("links",rows).put("excerpts",new JSONArray(p.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(p)).put("read_at_epoch_ms",CaptureTime053.now());if(p.tableCapture!=null)evidence.put("table_capture",WebTables055.json(p.tableCapture));if(p.sourceDates065.length()>0)evidence.put("source_dates065",p.sourceDates065);if(p.sourceIdentity065.length()>0)evidence.put("source_identity065",p.sourceIdentity065);return new Entry(p.url,p.text,evidence,p.links);});}}
 private void submitInput(){String value=field.getText().toString().trim();if(value.contains("://")||value.matches("(?i)^[a-z0-9.-]+\\.[a-z][a-z0-9-]*(?:[/?:#].*)?$"))open(value);else search("web");}
 private void hideKeyboard(){((android.view.inputmethod.InputMethodManager)host.getSystemService(android.content.Context.INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(field.getWindowToken(),0);field.clearFocus();}
 private void search(String scope){try(TurnCeiling071.Scope scoped=reviewScope071()){if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){say(TurnCeiling071.MESSAGE);return;}final String q;try{if(review070!=null)review070.guard();q=PublicSearchPolicy.check(field.getText().toString());}catch(Exception e){say(e.getMessage());return;}fetch("Wyszukuję publiczne informacje…",()->{JSONObject r="web".equals(scope)?PublicSearch.search(q):PublicSearch.specialized(scope,q);JSONArray rows=r.getJSONArray("links");List<String[]> list=new ArrayList<>();for(int i=0;i<rows.length();i++){JSONObject l=rows.getJSONObject(i);list.add(new String[]{BrowserPolicy.address(l.getString("url")),l.getString("label")});}JSONObject evidence=new JSONObject().put("kind","search").put("query",q).put("links",rows);if(!"web".equals(scope))evidence.put("scope",scope);else if(Arrays.asList("wiki","github").contains(r.optString("scope")))evidence.put("scope",r.optString("scope"));return new Entry(q,PublicSearch.format(r),evidence,list);});}}
 private void render(){Entry e=current;if(e==null){body.setText("");links.removeAllViews();refresh();return;}field.setText(e.address);body.setText(e.text);links.removeAllViews();for(String[] l:e.links){final String u=l[0];Button b=button(l[1]+"\n"+u,v->open(u));b.setGravity(android.view.Gravity.START|android.view.Gravity.CENTER_VERTICAL);links.addView(b,new LayoutParams(-1,-2));}scroll.post(()->scroll.scrollTo(0,0));refresh();}
 boolean goBack(){if(loading||history.isEmpty())return false;if(current!=null){future066.addLast(current);while(future066.size()>12)future066.removeFirst();}current=history.removeLast();notifyReview070(current);render();say("Poprzedni odczyt, bez ponownego połączenia.");return true;}
 boolean goForward066(){if(loading||future066.isEmpty())return false;if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}current=future066.removeLast();notifyReview070(current);render();say("Następny zapisany odczyt, bez ponownego połączenia.");return true;}
 void close(){closed=true;visualTicket076.cancel();if(review070!=null)review070.close();worker.shutdownNow();}
}
