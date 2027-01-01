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
 BrowserPanel(Activity a,ToChat callback){super(a);host=a;this.callback=callback;setOrientation(VERTICAL);setBackgroundColor(Color.rgb(20,21,24));setPadding(dp(12),dp(8),dp(12),dp(8));
  TextView heading=text("Internet Boba",20);heading.setTypeface(null,android.graphics.Typeface.BOLD);addView(heading);
  TextView hint=text("Publiczne strony i wyszukiwanie. Tryb tekstowy, bez logowania i skryptów.",13);addView(hint);
  LinearLayout row=new LinearLayout(a);row.setGravity(android.view.Gravity.CENTER_VERTICAL);addView(row);
  field=new EditText(a);field.setSingleLine(true);field.setTextColor(Color.WHITE);field.setHintTextColor(Color.LTGRAY);field.setTextSize(15);field.setHint("Adres lub hasło do wyszukania");field.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_URI);field.setSelectAllOnFocus(true);field.setSaveEnabled(false);row.addView(field,new LayoutParams(0,dp(52),1));
  Button open=button("Otwórz",v->submitInput());row.addView(open,new LayoutParams(-2,dp(48)));
  field.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_GO);field.setOnEditorActionListener((v,id,event)->{if(id==android.view.inputmethod.EditorInfo.IME_ACTION_GO){submitInput();return true;}return false;});
  LinearLayout src=new LinearLayout(a);addView(src);src.addView(button("Wikipedia",v->search("wiki")),new LayoutParams(0,-2,1));src.addView(button("GitHub",v->search("github")),new LayoutParams(0,-2,1));src.addView(button("Sieć",v->search("web")),new LayoutParams(0,-2,1));
  Button searchExternal=button("Otwórz wizualną przeglądarkę Boba",v->{String value=field.getText().toString().trim();try{openVisual(value.isEmpty()?"":VisualWebPolicy.input(value));}catch(Exception e){say(e.getMessage());}});addView(searchExternal);
  message=text("Wpisz adres publicznej strony lub wybierz źródło wyszukiwania.",13);message.setTextColor(Color.rgb(166,198,189));addView(message);
  scroll=new ScrollView(a);scroll.setFillViewport(true);addView(scroll,new LayoutParams(-1,0,1));LinearLayout content=new LinearLayout(a);content.setOrientation(VERTICAL);scroll.addView(content);body=text("",16);body.setTextIsSelectable(true);content.addView(body);links=new LinearLayout(a);links.setOrientation(VERTICAL);content.addView(links);
  LinearLayout actions=new LinearLayout(a);addView(actions);back=button("Wstecz",v->goBack());forward066=button("Dalej",v->goForward066());share=button("Do rozmowy",v->{Entry e=current;if(!loading&&e!=null)callback.accept(e.address,e.text,e.evidence);});external=button("Pełna strona",v->{Entry e=current;if(!loading&&e!=null&&"web".equals(e.evidence.optString("kind")))try{openVisual(VisualWebPolicy.validate(e.address).toString());}catch(Exception ex){say(ex.getMessage());}});actions.addView(back,new LayoutParams(0,-2,1));actions.addView(forward066,new LayoutParams(0,-2,1));actions.addView(share,new LayoutParams(0,-2,1));actions.addView(external,new LayoutParams(0,-2,1));refresh();
 }
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private TextView text(String s,int size){TextView v=new TextView(host);v.setText(s);v.setTextColor(Color.WHITE);v.setTextSize(size);v.setPadding(dp(5),dp(6),dp(5),dp(6));return v;}
 private Button button(String s,View.OnClickListener fn){Button b=new Button(host);b.setText(s);b.setAllCaps(false);b.setOnClickListener(fn);return b;}
 private void say(String s){message.setText(s==null?"Nie udało się wykonać operacji.":s);}
 private void refresh(){back.setEnabled(!loading&&!history.isEmpty());forward066.setEnabled(!loading&&!future066.isEmpty());share.setEnabled(!loading&&current!=null);external.setEnabled(!loading&&current!=null&&"web".equals(current.evidence.optString("kind")));}
 void openVisual(String u){if(loading)return;if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){say(TurnCeiling071.MESSAGE);return;}try{host.startActivityForResult(new Intent(host,VisualBrowserActivity.class).putExtra("address",u),VISUAL_REQUEST);}catch(Exception e){say("Nie udało się otworzyć wizualnej przeglądarki.");}}
 void openFromVisual(String address){open(address);}
 boolean openSavedSource067(JSONObject a,int number,String url){
  if(loading||closed)return false;Entry entry=BrowserSource067.snapshot(a,number,url);if(entry==null)return false;
  hideKeyboard();if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}future066.clear();current=entry;render();say("Zachowany odczyt z rozmowy, bez ponownego połączenia.");return true;
 }

 private interface Fetch {Entry get()throws Exception;}
 private void fetch(String label,Fetch request){if(loading||closed)return;hideKeyboard();loading=true;say(label);refresh();worker.submit(TurnCeiling071.bind(()->{try{Entry result=request.get();host.runOnUiThread(()->{if(closed)return;if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}future066.clear();current=result;loading=false;render();say("Odczyt gotowy. Możesz przenieść wynik do rozmowy.");});}catch(Exception e){String msg=PublicWeb.issue(e);host.runOnUiThread(()->{if(closed)return;loading=false;refresh();say("Nie potwierdzono odczytu: "+msg+". Poprzedni wynik, jeśli jest, pozostaje bez zmian.");});}}));}
 private void open(String text){final String url;try{url=BrowserPolicy.address(text);}catch(Exception e){say(e.getMessage());return;}fetch("Odczytuję "+url+"…",()->{PublicWeb.Page p=PublicWeb.readPage(url);JSONArray rows=new JSONArray();for(String[] l:p.links)rows.put(new JSONObject().put("url",l[0]).put("label",l[1]));JSONObject evidence=new JSONObject().put("kind","web").put("url",p.url).put("host",new URI(p.url).getHost()).put("links",rows).put("excerpts",new JSONArray(p.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(p)).put("read_at_epoch_ms",CaptureTime053.now());if(p.tableCapture!=null)evidence.put("table_capture",WebTables055.json(p.tableCapture));if(p.sourceDates065.length()>0)evidence.put("source_dates065",p.sourceDates065);if(p.sourceIdentity065.length()>0)evidence.put("source_identity065",p.sourceIdentity065);return new Entry(p.url,p.text,evidence,p.links);});}
 private void submitInput(){String value=field.getText().toString().trim();if(value.contains("://")||value.matches("(?i)^[a-z0-9.-]+\\.[a-z][a-z0-9-]*(?:[/?:#].*)?$"))open(value);else search("web");}
 private void hideKeyboard(){((android.view.inputmethod.InputMethodManager)host.getSystemService(android.content.Context.INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(field.getWindowToken(),0);field.clearFocus();}
 private void search(String scope){final String q;try{q=PublicSearchPolicy.check(field.getText().toString());}catch(Exception e){say(e.getMessage());return;}fetch("Wyszukuję publiczne informacje…",()->{JSONObject r="web".equals(scope)?PublicSearch.search(q):PublicSearch.specialized(scope,q);JSONArray rows=r.getJSONArray("links");List<String[]> list=new ArrayList<>();for(int i=0;i<rows.length();i++){JSONObject l=rows.getJSONObject(i);list.add(new String[]{BrowserPolicy.address(l.getString("url")),l.getString("label")});}JSONObject evidence=new JSONObject().put("kind","search").put("query",q).put("links",rows);if(!"web".equals(scope))evidence.put("scope",scope);else if(Arrays.asList("wiki","github").contains(r.optString("scope")))evidence.put("scope",r.optString("scope"));return new Entry(q,PublicSearch.format(r),evidence,list);});}
 private void render(){Entry e=current;if(e==null){body.setText("");links.removeAllViews();refresh();return;}field.setText(e.address);body.setText(e.text);links.removeAllViews();for(String[] l:e.links){final String u=l[0];Button b=button(l[1]+"\n"+u,v->open(u));b.setGravity(android.view.Gravity.START|android.view.Gravity.CENTER_VERTICAL);links.addView(b,new LayoutParams(-1,-2));}scroll.post(()->scroll.scrollTo(0,0));refresh();}
 boolean goBack(){if(loading||history.isEmpty())return false;if(current!=null){future066.addLast(current);while(future066.size()>12)future066.removeFirst();}current=history.removeLast();render();say("Poprzedni odczyt, bez ponownego połączenia.");return true;}
 boolean goForward066(){if(loading||future066.isEmpty())return false;if(current!=null){history.addLast(current);while(history.size()>12)history.removeFirst();}current=future066.removeLast();render();say("Następny zapisany odczyt, bez ponownego połączenia.");return true;}
 void close(){closed=true;worker.shutdownNow();}
}
