package pl.localagent.ai;
import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.os.*;
import android.view.View;
import android.widget.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.json.*;

/** Small chat attachment controller. Host owns foreground/task admission;
 * this controller never sends chat, writes history or opens provider by path. */
final class DocxAttachmentUi076 {
 interface Host{
  Activity activity();boolean available();boolean peerClear();boolean busy();boolean claim();void release();
  String project()throws Exception;String history()throws Exception;String draft();void worker(Runnable run);void ui(Runnable run);void status(String text);void hideKeyboard();
 }
 private final Host host;private final String activityId=DocxAttachment076.random(),owner=DocxAttachment076.random();
 private final ExecutorService cancelExecutor=Executors.newSingleThreadExecutor();
 private final AtomicReference<DocxAttachment076.Scope> current=new AtomicReference<>();
 private final DocxAttachment076 session=new DocxAttachment076(current::get,android.os.SystemClock::elapsedRealtime,cancelExecutor);
 private long generation=0;private boolean resumed=false,closed=false;
 private DocxAttachment076.Picker picker;private final DocxPickerIngress076<Intent> ingress=new DocxPickerIngress076<>();
 private Object operation;private boolean stopping;private DocxAttachment076.Work work;private CancellationSignal metadataCancel;private JSONObject view;
 private LinearLayout row;private Button ask,preview,discard,stop;private TextView label;private AlertDialog dialog;
 DocxAttachmentUi076(Host host){this.host=host;}
 void install(LinearLayout parent){
  Activity a=host.activity();row=new LinearLayout(a);row.setOrientation(LinearLayout.VERTICAL);row.setVisibility(View.GONE);
  label=new TextView(a);label.setTextColor(Color.WHITE);label.setTextSize(13);row.addView(label);
  LinearLayout controls=new LinearLayout(a);controls.setOrientation(LinearLayout.HORIZONTAL);row.addView(controls);
  ask=button(controls,"Pytanie do DOCX",this::ask);preview=button(controls,"Podgląd DOCX",this::preview);discard=button(controls,"Zakończ DOCX",this::discard);
  stop=button(controls,"Przerwij DOCX",this::stopWork);stop.setVisibility(View.GONE);parent.addView(row);
 }
 private Button button(LinearLayout into,String text,Runnable run){Button b=new Button(host.activity());b.setText(text);b.setAllCaps(false);b.setOnClickListener(v->run.run());into.addView(b,new LinearLayout.LayoutParams(0,-2,1));return b;}
 private DocxAttachment076.Scope state(boolean ready)throws Exception{return new DocxAttachment076.Scope(activityId,host.project(),host.history(),owner,generation,ready);}
 private void refresh()throws Exception{
  DocxAttachment076.Scope before=current.get();DocxAttachment076.Scope next=state(resumed&&!closed&&host.available()&&host.peerClear());
  if(before!=null&&(!host.peerClear()||!before.project.equals(next.project)||!before.history.equals(next.history)||before.generation!=next.generation)){retire();next=state(resumed&&!closed&&host.available()&&host.peerClear());}
  current.set(next);
 }
 void historyChanged(){if(current.get()==null)return;try{refresh();}catch(Exception e){retire();}}
 private boolean ready(){return resumed&&!closed&&host.available()&&host.peerClear()&&!host.busy();}
 private void dismiss(){AlertDialog old=dialog;dialog=null;if(old!=null)old.dismiss();}
 private void clearView(){view=null;draw();}
 private void draw(){
  if(row==null)return;boolean active=view!=null&&"accepted".equals(view.optString("phase"));boolean running=operation!=null;
  row.setVisibility(active||running?View.VISIBLE:View.GONE);label.setText(running?"Odczyt DOCX…":active?"DOCX: "+view.optString("selected_name")+" · zachowany odczyt":"");
  ask.setVisibility(active&&!running&&picker==null?View.VISIBLE:View.GONE);preview.setVisibility(active&&!running&&picker==null?View.VISIBLE:View.GONE);discard.setVisibility(active&&!running&&picker==null?View.VISIBLE:View.GONE);stop.setVisibility(running?View.VISIBLE:View.GONE);stop.setEnabled(running&&!stopping);
 }
 void retire(){
  generation++;if(operation!=null)stopping=true;current.set(null);session.retire();picker=null;ingress.clear();
  CancellationSignal signal=metadataCancel;if(signal!=null)try{cancelExecutor.execute(signal::cancel);}catch(RuntimeException ignored){}
  clearView();dismiss();
 }
 void pause(){resumed=false;if(picker==null||operation!=null)retire();else current.set(null);}
 void stop(){if(picker==null||operation!=null)retire();else current.set(null);}
 void resume(){
  resumed=true;try{refresh();}catch(Exception e){retire();return;}
  drainResult();
  if(view!=null&&picker==null&&"idle".equals(session.status()))clearView();
 }
 void close(){closed=true;retire();cancelExecutor.shutdown();}
 void open(){
  if(!ready()){host.status("Najpierw zakończ bieżące zadanie.");return;}
  try{refresh();picker=session.beginPicker(true);ingress.issue(picker.token,generation);host.hideKeyboard();
   Intent i=new Intent(host.activity(),DocxPickerBroker076.class);i.putExtra(DocxPickerBroker076.TOKEN,picker.token);
   host.activity().startActivityForResult(i,DocxPickerBroker076.HOST_REQUEST);draw();
  }catch(Exception e){if(picker!=null)session.cancelPicker(picker);picker=null;ingress.clear();host.status(DocxAttachment076.HOLD);}
 }
 void result(int code,Intent data){
  if(closed||picker==null||data==null||!ingress.offer(data.getStringExtra(DocxPickerBroker076.TOKEN),generation,code,data))return;
  drainResult();
 }
 private void drainResult(){
  if(!resumed||closed||picker==null)return;
  DocxPickerIngress076.Result<Intent> pending=ingress.take(generation,true);if(pending==null)return;
  if(!ready()){session.cancelPicker(picker);picker=null;draw();host.status(DocxAttachment076.HOLD);return;}
  deliver(pending.code,pending.data);
 }
 private void deliver(int code,Intent data){
  DocxAttachment076.Picker chosen=picker;
  if(chosen==null||!DocxAttachment076.token(data.getStringExtra(DocxPickerBroker076.TOKEN),chosen.token))return;
  picker=null;
  if(code!=Activity.RESULT_OK){session.cancelPicker(chosen);host.status("Anulowano wybór dokumentu.");draw();return;}
  if(!ready()){session.cancelPicker(chosen);host.status(DocxAttachment076.HOLD);return;}
  try{refresh();session.checkPicker(chosen);}catch(Exception e){session.cancelPicker(chosen);host.status(DocxAttachment076.HOLD);return;}
  if(!host.claim()){session.cancelPicker(chosen);return;}
  Object op=new Object();operation=op;stopping=false;CancellationSignal signal=new CancellationSignal();metadataCancel=signal;draw();
  host.worker(()->{
   JSONObject result=null;try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){result=AndroidDocxSaf076.acceptResult(session,chosen,host.activity(),code,data,signal);}catch(Exception ignored){}
   final JSONObject picked=result;host.ui(()->{
    if(operation!=op)return;operation=null;stopping=false;metadataCancel=null;host.release();
    try{refresh();}catch(Exception e){retire();return;}
    if(picked==null||!ready()||!"offered".equals(session.status())){if(view!=null&&"idle".equals(session.status()))clearView();draw();host.status(DocxAttachment076.HOLD);return;}
    clearView();draw();confirmRead(picked);
   });
  });
 }
 private void confirmRead(JSONObject picked){
  final String t=picked.optString("token");final AtomicBoolean used=new AtomicBoolean();
  dialog=new AlertDialog.Builder(host.activity()).setTitle("Odczytać dokument DOCX?")
   .setMessage(picked.optString("selected_name")+" · "+picked.optLong("size")+" B\nTylko ten plik, lokalnie. Bez modelu i internetu.")
   .setNegativeButton("Anuluj",(d,w)->{used.set(true);drop(t);}).setPositiveButton("Odczytaj dokument",(d,w)->{if(used.compareAndSet(false,true))read(t);}).create();
  dialog.setOnCancelListener(d->{if(used.compareAndSet(false,true))drop(t);});dialog.show();
 }
 private void drop(String t){try{session.discard(t,true);}catch(Exception ignored){}clearView();host.status("Zakończono lokalny podgląd DOCX.");}
 private void read(String t){
  if(!ready())return;
  try{refresh();work=session.beginRead(t,true);}catch(Exception e){host.status(DocxAttachment076.HOLD);return;}
  if(!host.claim()){session.fail(work);work=null;return;}
  final DocxAttachment076.Work w=work;Object op=new Object();operation=op;stopping=false;draw();
  host.worker(()->{
   DocxAttachment076.Proof p=null;try{p=session.read(w);}catch(Exception ignored){}
   final DocxAttachment076.Proof proof=p;host.ui(()->{
    if(operation!=op)return;operation=null;stopping=false;work=null;host.release();
    try{refresh();if(!ready()||proof==null)throw new java.io.IOException();JSONObject v=session.finish(w,proof);draw();review(v);}
    catch(Exception e){session.fail(w);clearView();host.status("Nie potwierdziłem bezpiecznego odczytu tego DOCX.");}
   });
  });
 }
 private void stopWork(){
  if(operation==null)return;retire();draw();host.status("Przerywam odczyt DOCX…");
 }
 private String body(JSONObject v)throws Exception{
  JSONObject r=v.getJSONObject("receipt");StringBuilder b=new StringBuilder(v.optString("selected_name")+"\nSHA-256: "+r.getString("source_sha")+"\n"+v.optString("notice")+"\n");
  if(v.has("question"))b.append("Pytanie: ").append(v.getString("question")).append("\n");
  JSONArray blocks=r.getJSONArray("blocks");for(int i=0;i<blocks.length();i++){JSONObject x=blocks.getJSONObject(i);b.append("\n").append(x.getString("location")).append(" [segment ").append(x.getInt("explicit_page_start")).append("–").append(x.getInt("explicit_page_end")).append("]\n").append(x.getString("text")).append("\n");}return b.toString();
 }
 private ScrollView textView(JSONObject v)throws Exception{Activity a=host.activity();ScrollView scroll=new ScrollView(a);TextView text=new TextView(a);text.setText(body(v));text.setTextSize(15);text.setPadding(16,12,16,12);text.setTextIsSelectable(true);scroll.addView(text);return scroll;}
 private void review(JSONObject v)throws Exception{
  String t=v.getString("token"),sha=v.getString("review_sha");AtomicBoolean used=new AtomicBoolean();
  dialog=new AlertDialog.Builder(host.activity()).setTitle("Podgląd dokumentu DOCX").setView(textView(v))
   .setNegativeButton("Odrzuć",(d,w)->{used.set(true);drop(t);}).setPositiveButton("Zachowaj kontekst",(d,w)->{
    if(!used.compareAndSet(false,true))return;
    try{if(!ready())throw new java.io.IOException();refresh();view=session.accept(t,sha,true);draw();host.status("Zachowano odczyt DOCX tylko w tej sesji.");}
    catch(Exception e){clearView();host.status(DocxAttachment076.HOLD);}
   }).create();dialog.setOnCancelListener(d->{if(used.compareAndSet(false,true))drop(t);});dialog.show();
 }
 private void preview(){if(!ready()||view==null)return;try{refresh();if(!"accepted".equals(session.status()))throw new java.io.IOException();dialog=new AlertDialog.Builder(host.activity()).setTitle("Zachowany odczyt DOCX").setView(textView(view)).setPositiveButton("Zamknij",null).create();dialog.show();}catch(Exception e){clearView();host.status(DocxAttachment076.HOLD);}}
 private void ask(){
  if(!ready()||view==null)return;
  try{refresh();String q=host.draft();if(!DocxAttachment076.question(q)){host.status("Napisz pytanie w polu rozmowy.");return;}
   view=session.bindQuestion(view.getString("token"),q,true);draw();preview();
  }catch(Exception e){clearView();host.status(DocxAttachment076.HOLD);}
 }
 private void discard(){if(view!=null)drop(view.optString("token"));}
}
