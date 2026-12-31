package pl.localagent.ai;
import android.app.*;
import android.content.SharedPreferences;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.function.*;
/** Advanced, default-off two-source capture, independent of automatic chat routing. */
final class PublicPilotUi070 {
 interface Host{
  boolean busy(); boolean visible(); String scope(); long epoch(); JSONArray history(); void replace(JSONArray h);
  void beforeTurn()throws Exception; void status(String s); void run(Callable<JSONObject> work,Consumer<JSONObject> done);
  void progress(String s); void preview(String url,String context);void open(String url);
 }
 final Activity a; final SharedPreferences p; final Host h;
 PublicPilotUi070(Activity a,SharedPreferences p,Host h){this.a=a;this.p=p;this.h=h;}
 void fail(){h.status(PublicUiScope070.HOLD);}
 void menu(){
  if(h.busy())return;
  if(!AndroidPublicState070.enabled(p)){new AlertDialog.Builder(a).setTitle("Włączyć test publicznego odczytu?").setMessage("Tylko dwa jawnie zatwierdzone publiczne adresy HTTPS i podane kryteria. Wynik przedstawia cytaty, nie dowód prawdziwości. Bez automatycznego wyszukiwania.").setNegativeButton("Nie",null).setPositiveButton("Włącz",(d,w)->{try{PublicUiScope070.enable(p);menu();}catch(Exception e){fail();}}).show();return;}
  final String seenScope=p.getString(PublicUiScope070.KEY,null),seenCheckpoint=p.getString(NativePublicState070.CHECKPOINT,null);
  new AlertDialog.Builder(a).setTitle("Plan publiczny").setItems(new String[]{"Nowy plan publiczny","Odczytaj zapisany wynik","Porzuć zapisany plan","Wyłącz test"},(d,i)->{
   if(i==0){if(PublicUiScope070.retained(p)){h.status("Najpierw odczytaj lub porzuć zapisany plan.");return;}draft();}
   else if(i==1)recover();
   else if(i==2){if(PublicUiScope070.revokeExact(p,seenScope,seenCheckpoint))h.status("Porzucono plan publiczny; niczego nie wysłano.");else fail();}
   else if(PublicUiScope070.revoke(p)&&AndroidPublicState070.disable(p))h.status("Wyłączono test publiczny.");else fail();
  }).setNegativeButton("Zamknij",null).show();
 }
 void draft(){
  if(h.busy()||!h.visible())return;
  final String scope=h.scope(),prior=h.history().toString();final long epoch=h.epoch();
  LinearLayout form=new LinearLayout(a);form.setOrientation(LinearLayout.VERTICAL);
  String[] labels={"Adres źródła A","Adres źródła B","Wspólny temat","Dosłowny fragment (opcjonalny)","Tekst przed liczbą (opcjonalny)","Jednostka (opcjonalna)","Tekst po jednostce (opcjonalny)"};
  EditText[] es=new EditText[labels.length];for(int i=0;i<es.length;i++){es[i]=new EditText(a);es[i].setSingleLine(true);es[i].setHint(labels[i]);es[i].setContentDescription(labels[i]);form.addView(es[i]);}
  ScrollView sc=new ScrollView(a);sc.addView(form);
  new AlertDialog.Builder(a).setTitle("Doprecyzuj publiczny plan").setView(sc).setNegativeButton("Anuluj",null).setPositiveButton("Pokaż plan",(d,w)->{
   try{
    String[] t=new String[7];for(int i=0;i<t.length;i++){t[i]=es[i].getText().toString().trim();}if(!t[4].isEmpty())t[4]+=" ";if(!t[6].isEmpty())t[6]=" "+t[6];
    PublicCaptureBridge070.Goal g=PublicUiScope070.goal(scope,t[0],t[1],t[2],t[3],t[4],t[5],t[6]);
    StringBuilder summary=new StringBuilder("Wyłącznie te adresy:\n"+g.urls.get(0)+"\n"+g.urls.get(1)+"\nTemat: "+g.topic);
    for(PublicCaptureBridge070.Criterion c:g.criteria)summary.append("\n").append(c.id).append(": ").append(c.text);
    AtomicBoolean used=new AtomicBoolean();long until=System.currentTimeMillis()+120000;
    new AlertDialog.Builder(a).setTitle("Zatwierdź dokładny publiczny odczyt").setMessage(summary.toString()).setNegativeButton("Anuluj",null).setPositiveButton("Odczytaj zatwierdzone adresy",(dd,ww)->{
     try{if(!used.compareAndSet(false,true)||h.busy()||!h.visible()||System.currentTimeMillis()>until||epoch!=h.epoch()||!scope.equals(h.scope())||!prior.equals(h.history().toString()))throw new Exception();
      h.beforeTurn();PublicUiScope070 s=new PublicUiScope070(p);h.replace(s.begin(h.history(),g));PublicUiScope070.Bound b=s.load(scope);AndroidPublicState070 x=s.open(b,h::scope);JSONObject plan=x.prepare(true,false);launch(s,b,x,plan);
     }catch(Exception e){fail();}
    }).show();
   }catch(Exception e){fail();}
  }).show();
 }
 void launch(PublicUiScope070 s,PublicUiScope070.Bound b,AndroidPublicState070 x,JSONObject plan)throws Exception{
  String token=plan.getString("token");h.run(()->x.select(token,true,(url,event,attempt)->h.progress("Publiczny odczyt: "+event+" · "+url)),r->{if(r==null||!s.current(b,h.scope())){fail();return;}show(s,b,r);});
 }
 void recover(){
  if(h.busy()||!h.visible())return;
  try{PublicUiScope070 s=new PublicUiScope070(p);PublicUiScope070.Bound b=s.load(h.scope());AndroidPublicState070 x=s.open(b,h::scope);show(s,b,x.recover(true));}catch(Exception e){fail();}
 }
 void show(PublicUiScope070 s,PublicUiScope070.Bound b,JSONObject r){
  if(!h.visible()||!s.current(b,h.scope()))return;
  try{
   JSONArray links=r.getJSONArray("source_cards");
   LinearLayout body=new LinearLayout(a);body.setOrientation(LinearLayout.VERTICAL);TextView msg=new TextView(a);msg.setText(r.getString("answer"));msg.setTextIsSelectable(true);body.addView(msg);
   java.util.LinkedHashSet<String> seen=new java.util.LinkedHashSet<>();for(int i=0;i<links.length();i++){JSONObject card=links.getJSONObject(i);String u=card.getString("url");h.preview(u,card.getString("context"));if(!seen.add(u))continue;Button link=new Button(a);link.setText("Otwórz odczytane źródło: "+u);link.setOnClickListener(v->{if(!h.busy()&&s.current(b,h.scope()))h.open(u);});body.addView(link);}
   ScrollView sc=new ScrollView(a);sc.addView(body);AlertDialog.Builder dialog=new AlertDialog.Builder(a).setTitle("Odczyt publiczny (nie werdykt)").setView(sc).setNegativeButton("Zamknij",null).setPositiveButton("Zapisz w rozmowie",(d,w)->{
    try{if(h.busy()||!h.visible())return;h.replace(s.publish(b,h.scope(),h.history(),r));h.status("Zapisano publiczne cytaty w rozmowie.");}catch(Exception e){fail();}
   });
   if(r.getJSONArray("retry_urls").length()>0)dialog.setNeutralButton("Ponów brakujące",(d,w)->retry(s,b));
   dialog.show();
  }catch(Exception e){fail();}
 }
 static String retryMessage(JSONArray urls)throws Exception{
  if(urls.length()<1||urls.length()>2)throw new IllegalArgumentException("Invalid retry addresses");
  java.util.List<String> addresses=new java.util.ArrayList<>();for(int i=0;i<urls.length();i++){String u=urls.getString(i);PublicWeb.validate(new java.net.URI(u));addresses.add(u);}
  if(new java.util.HashSet<>(addresses).size()!=addresses.size())throw new IllegalArgumentException("Duplicate retry addresses");
  return String.join("\n",addresses);
 }
 void retry(PublicUiScope070 s,PublicUiScope070.Bound b){
  if(h.busy()||!h.visible())return;
  try{AndroidPublicState070 x=s.open(b,h::scope);JSONObject plan=x.prepare(true,true);String display=retryMessage(plan.getJSONArray("urls"));AtomicBoolean used=new AtomicBoolean();new AlertDialog.Builder(a).setTitle("Ponowić tylko brakujące adresy?").setMessage(display).setNegativeButton("Anuluj",null).setPositiveButton("Ponów odczyt",(d,w)->{try{if(!used.compareAndSet(false,true)||h.busy()||!h.visible()||!s.current(b,h.scope()))throw new Exception();launch(s,b,x,plan);}catch(Exception e){fail();}}).show();}catch(Exception e){fail();}
 }
}
