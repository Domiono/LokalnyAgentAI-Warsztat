package pl.localagent.ai;
import android.app.*;
import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.os.*;
import android.provider.DocumentsContract;
import android.widget.*;
import java.io.*;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import org.json.*;
/** Proposed visible source-row tool, no persistence or automatic file reads. Native lifecycle qualification pending. */
final class SavedDocumentRunUi079 {
 static final int REQUEST=118;
 static final long TTL=120000;
 static final String AUTHORITY="com.android.externalstorage.documents";
 interface Host {
  Activity activity();
  boolean ready(); // !busy, visible, live; only permits fresh UI action
  boolean running(long epoch);
  long epoch();
  SavedDocumentRun079.Scope verify()throws Exception; // full source receipt + current owner/history
  void job(Runnable action,Runnable done);
  void status(String s);
 }
 final Host host; final String graph; final SavedDocumentRun079.Scope expected;
 final List<JSONObject> slots;final Map<String,Uri> uris=new LinkedHashMap<>();
 final Map<String,SavedDocumentRun079.Pick> picks=new LinkedHashMap<>();
 final long until=SystemClock.elapsedRealtime()+TTL;
 private volatile boolean closed,processing;private boolean waiting,returning;private int choice=-1;private Uri returned;private int returnedSlot=-1;
 private volatile SavedDocumentRun079.Session session;private AlertDialog dialog;
 SavedDocumentRunUi079(Host host,String exact,boolean explicit)throws Exception{
  this.host=host;graph=exact;SavedDocumentRun079.need(explicit&&host.ready());expected=host.verify();
  SavedDocumentRun079.need(expected.graph.equals(SavedDocumentRun079.hash(exact.getBytes(java.nio.charset.StandardCharsets.UTF_8))));
  slots=DocumentFlow.compile(new JSONObject(exact)).inputs;
 }
 boolean expired(){return SystemClock.elapsedRealtime()>until;}
 boolean active(){return !closed;}
 boolean awaiting(){return waiting;}
 void cancel(){closed=true;processing=false;returning=false;choice=-1;returned=null;returnedSlot=-1;uris.clear();picks.clear();SavedDocumentRun079.Session s=session;if(s!=null)s.cancel();if(dialog!=null){dialog.dismiss();dialog=null;}}
 // Picker foreground transition does not preserve execution authority. No input bytes read.
 void stop(){if(waiting&&!processing)return;cancel();}
 void destroy(){cancel();waiting=false;}
 void onStart(){if(returning&&!waiting&&!closed&&host.ready())acceptReturned();}
 boolean reviewed(){try{return !closed&&!expired()&&host.ready()&&expected.same(host.verify());}catch(Exception e){return false;}}
 void failed(){cancel();host.status(SavedDocumentRun079.HOLD);}
 void show(){
  if(!reviewed()){failed();return;}
  Activity a=host.activity();String[] labels=new String[slots.size()];
  for(int i=0;i<slots.size();i++){JSONObject f=slots.get(i);SavedDocumentRun079.Pick p=picks.get(f.optString("id"));labels[i]=f.optString("label")+" ("+f.optString("format")+")"+(p==null?" — wybierz plik":" — "+p.name);}
  dialog=new AlertDialog.Builder(a).setTitle("Uruchom lokalnie (bez APK)").setItems(labels,(d,w)->choose(w))
   .setNegativeButton("Anuluj",(d,w)->cancel()).setPositiveButton("Przetwórz",null).setOnCancelListener(d->cancel()).create();
  dialog.setOnShowListener(x->{dialog.getButton(-1).setEnabled(picks.size()==slots.size());dialog.getButton(-1).setOnClickListener(v->{if(dialog!=null){dialog.dismiss();dialog=null;}run();});});
  dialog.show();
 }
 void choose(int i){
  dialog=null;if(!reviewed()||waiting||i<0||i>=slots.size()){failed();return;}
  String fmt=slots.get(i).optString("format");Intent a=new Intent(Intent.ACTION_OPEN_DOCUMENT);
  if("csv".equals(fmt)){a.setType("*/*");a.putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"text/csv","text/comma-separated-values"});}
  else a.setType("docx".equals(fmt)?"application/vnd.openxmlformats-officedocument.wordprocessingml.document":"text/plain");
  a.addCategory(Intent.CATEGORY_OPENABLE);a.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);choice=i;waiting=true;
  try{host.activity().startActivityForResult(a,REQUEST);}catch(Exception e){waiting=false;failed();}
 }
 SavedDocumentRun079.Pick metadata(Uri u,JSONObject slot)throws Exception{
  Activity a=host.activity();SavedDocumentRun079.need(u!=null&&"content".equals(u.getScheme())&&AUTHORITY.equals(u.getAuthority())&&DocumentsContract.isDocumentUri(a,u));
  String id=DocumentsContract.getDocumentId(u);SavedDocumentRun079.need(SavedDocumentRun079.canonical(id)&&u.equals(DocumentsContract.buildDocumentUri(AUTHORITY,id)));
  String mime=a.getContentResolver().getType(u),fmt=slot.getString("format"),name;long size,modified;
  try(Cursor c=a.getContentResolver().query(u,new String[]{DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_MIME_TYPE,DocumentsContract.Document.COLUMN_SIZE,DocumentsContract.Document.COLUMN_LAST_MODIFIED},null,null,null)){
   SavedDocumentRun079.need(c!=null&&c.moveToFirst()&&!c.isNull(0)&&!c.isNull(1)&&!c.isNull(2)&&!c.isNull(3));name=c.getString(0);size=c.getLong(2);modified=c.getLong(3);SavedDocumentRun079.need(size>=0&&size<=("docx".equals(fmt)?pl.bob.docxviewer.DocxReader.FILE_LIMIT:SavedDocumentRun079.CAP)&&Objects.equals(mime,c.getString(1))&&!c.moveToNext());
  }
  return new SavedDocumentRun079.Pick(slot.getString("id"),id,fmt,name,mime,size,modified);
 }
 void result(int result,Intent data){
  int i=choice;choice=-1;boolean was=waiting;waiting=false;
  if(closed||!was||expired()||result!=Activity.RESULT_OK||data==null||data.getData()==null||i<0||i>=slots.size()||(data.getFlags()&Intent.FLAG_GRANT_READ_URI_PERMISSION)==0){cancel();return;}
  // No provider metadata query until fresh foreground + exact saved owner/source proof.
  returned=data.getData();returnedSlot=i;returning=true;if(host.ready())acceptReturned();
 }
 void acceptReturned(){
  Uri u=returned;int i=returnedSlot;returned=null;returnedSlot=-1;returning=false;
  try{
   SavedDocumentRun079.need(reviewed()&&i>=0&&i<slots.size());JSONObject slot=slots.get(i);SavedDocumentRun079.Pick p=metadata(u,slot);
   SavedDocumentRun079.need(reviewed());
   for(SavedDocumentRun079.Pick prior:picks.values())SavedDocumentRun079.need(prior.slot.equals(p.slot)||!prior.id.equalsIgnoreCase(p.id));
   picks.put(p.slot,p);uris.put(p.slot,u);show();
  }catch(Exception e){failed();}
 }
 SavedDocumentRun079.Scope uiVerify()throws Exception{
  if(Looper.myLooper()==Looper.getMainLooper())return host.verify();
  FutureTask<SavedDocumentRun079.Scope> f=new FutureTask<>(()->host.verify());host.activity().runOnUiThread(f);
  try{return f.get(3,TimeUnit.SECONDS);}finally{f.cancel(false);}
 }
 void run(){
  if(!reviewed()||waiting||picks.size()!=slots.size()){failed();return;}
  try{
   final long epoch=host.epoch();final Map<String,Uri> selected=new LinkedHashMap<>(uris);final Map<String,SavedDocumentRun079.Pick> bound=new LinkedHashMap<>(picks);
   processing=true;final SavedDocumentRun079.Current current=new SavedDocumentRun079.Current(){public boolean alive(){return !closed&&!expired()&&host.running(epoch);}public SavedDocumentRun079.Scope verify()throws Exception{return uiVerify();}};
   final SavedDocumentRun079.Session s=new SavedDocumentRun079.Session(expected,graph,current,true);session=s;
   final SavedDocumentRun079.Result[] out={null};
   host.job(()->{
    try{
     out[0]=s.run(bound,new SavedDocumentRun079.Reader(){
      public void verify(SavedDocumentRun079.Pick p)throws Exception{
       JSONObject slot=null;for(JSONObject f:slots)if(p.slot.equals(f.optString("id")))slot=f;
       SavedDocumentRun079.need(slot!=null&&p.same(metadata(selected.get(p.slot),slot)));
      }
      public InputStream open(SavedDocumentRun079.Pick p)throws Exception{return host.activity().getContentResolver().openInputStream(selected.get(p.slot));}
     },host.activity().getCacheDir().toPath(),true);
    }catch(Exception e){out[0]=null;}
   },()->{
    processing=false;
    try{SavedDocumentRun079.need(out[0]!=null&&reviewed()&&host.epoch()==epoch);s.verify();
     StringBuilder body=new StringBuilder("Odczyt lokalny; nie jest to APK. Nie zapisywałem zmian w plikach wejściowych. SHA dotyczy odczytanej kopii. Wynik nie zostanie zapisany.\n");
     for(SavedDocumentRun079.InputEvidence x:out[0].inputs)body.append("\nWejście ").append(bound.get(x.slot).name).append(" — ").append(x.bytes).append(" B; SHA-256 ").append(x.sha).append('\n');
     for(SavedDocumentRun079.Output x:out[0].outputs)body.append("\n").append(x.label).append(":\n").append(x.preview).append('\n');
     out[0]=null;
     ScrollView scroll=new ScrollView(host.activity());TextView text=new TextView(host.activity());text.setText(body.toString());text.setTextIsSelectable(false);scroll.addView(text);
     dialog=new AlertDialog.Builder(host.activity()).setTitle("Wynik lokalny (bez zapisu)").setView(scroll).setPositiveButton("Zamknij",(d,w)->cancel()).setOnCancelListener(d->cancel()).create();dialog.show();
    }catch(Exception e){out[0]=null;failed();}
   });
  }catch(Exception e){failed();}
 }
}
