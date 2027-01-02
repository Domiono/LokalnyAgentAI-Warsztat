package pl.bob.collection;
import android.app.Activity;import android.os.Bundle;import android.content.*;import android.net.Uri;import android.database.Cursor;import android.provider.DocumentsContract;import android.text.*;import android.widget.*;import android.util.AtomicFile;
import java.io.*;import java.util.*;import java.util.concurrent.*;import java.nio.charset.*;import java.nio.*;import java.security.*;import org.json.*;
/** Private append-only records, explicit typed views, new-empty local SAF exports. */
public final class CollectionActivity extends Activity {
 static final Object STORE_LOCK=new Object();final ExecutorService worker=Executors.newSingleThreadExecutor();
 final List<EditText> fields=new ArrayList<>(),parameters=new ArrayList<>();final List<Button> actions=new ArrayList<>();
 volatile boolean destroyed;boolean busy;long revision;CollectionRules.Spec spec;String schema;AtomicFile store;
 LinearLayout root,results;TextView status;List<CollectionRules.Result> current=Collections.emptyList();CollectionRules.Result pending;long pendingRev;
 static byte[] read(InputStream in,int max)throws Exception{CollectionRules.need(in!=null);ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){CollectionRules.need(n<=max-o.size());if(n>0)o.write(b,0,n);}return o.toByteArray();}
 static String decode(byte[] b)throws Exception{return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();}
 static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 void text(LinearLayout p,String value){TextView v=new TextView(this);v.setText(value);p.addView(v);}
 Button button(LinearLayout p,String label,Runnable run){Button b=new Button(this);b.setText(label);p.addView(b);b.setOnClickListener(v->run.run());actions.add(b);return b;}
 EditText input(CollectionRules.Field f,String prefix){EditText e=new EditText(this);e.setSingleLine(true);e.setFilters(new InputFilter[]{new InputFilter.LengthFilter(200)});e.setContentDescription(prefix+f.label);e.setHint("data".equals(f.type)?"RRRR-MM-DD":f.label);if("liczba".equals(f.type))e.setInputType(InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL|InputType.TYPE_NUMBER_FLAG_SIGNED);text(root,prefix+f.label);root.addView(e);return e;}
 @Override protected void onCreate(Bundle b){
  super.onCreate(b);ScrollView sc=new ScrollView(this);root=new LinearLayout(this);root.setOrientation(1);root.setPadding(20,20,20,20);sc.addView(root);setContentView(sc);status=new TextView(this);root.addView(status);
  try{byte[] raw;try(InputStream in=getAssets().open("goal.json")){raw=read(in,8192);}schema=sha(raw);spec=CollectionRules.compile(new JSONObject(decode(raw)));store=new AtomicFile(new File(getFilesDir(),"records.json"));}catch(Exception e){status.setText("Nie potwierdziłem programu. Nie zmieniam danych.");return;}
  text(root,spec.graph.optString("title"));text(root,"Nowe wpisy (do 1000), bez edycji/usuwania. Dane tylko w aplikacji.");
  for(CollectionRules.Field f:spec.inputs.values())fields.add(input(f,"Wpis: "));
  for(CollectionRules.Computed c:spec.computed)text(root,"Wyliczane automatycznie: "+c.field.label);
  button(root,"Dodaj wpis",()->append());
  text(root,"Parametry widoków");for(CollectionRules.Field p:spec.params.values())parameters.add(input(p,"Filtr: "));
  button(root,"Oblicz widoki",()->query());results=new LinearLayout(this);results.setOrientation(1);root.addView(results);
  for(EditText e:parameters)e.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int st,int c,int a){}public void onTextChanged(CharSequence s,int st,int before,int count){clear();}public void afterTextChanged(Editable s){}});
  load();
 }
 void refresh(){for(Button b:actions)b.setEnabled(!busy);for(EditText e:fields)e.setEnabled(!busy);for(EditText e:parameters)e.setEnabled(!busy);}
 void clear(){revision++;current=Collections.emptyList();pending=null;for(int j=0;j<results.getChildCount();j++)if(results.getChildAt(j) instanceof Button)actions.remove(results.getChildAt(j));results.removeAllViews();}
 interface Work{void run()throws Exception;}
 void job(Work work){if(busy||destroyed)return;busy=true;refresh();worker.submit(()->{try{work.run();}catch(Exception e){ui(()->{status.setText("Nie potwierdziłem operacji. Nie nadpisuję niepotwierdzonych danych.");});}finally{ui(()->{busy=false;refresh();});}});}
 void ui(Runnable r){runOnUiThread(()->{if(!destroyed)r.run();});}
 List<List<String>> rows()throws Exception{
  // Caller owns STORE_LOCK. Do not silently replace an interrupted/corrupt file.
  File base=store.getBaseFile();if(!base.exists()&&!new File(base.getPath()+".bak").exists()&&!new File(base.getPath()+".new").exists())return new ArrayList<>();
  try(InputStream in=store.openRead()){return CollectionRules.decodeRows(spec,decode(read(in,2000000)),schema);}
 }
 void load(){job(()->{int n;synchronized(STORE_LOCK){n=rows().size();}ui(()->status.setText("Liczba zapisanych wpisów: "+n));});}
 void append(){
  if(busy)return;List<String> input=new ArrayList<>();for(EditText e:fields)input.add(e.getText().toString());clear();
  job(()->{List<String> r=CollectionRules.row(spec,input);int count;
   synchronized(STORE_LOCK){
    CollectionRules.need(!destroyed);List<List<String>> old=rows();CollectionRules.need(old.size()<1000);List<List<String>> next=new ArrayList<>(old);next.add(r);byte[] raw=CollectionRules.encodeRows(spec,next,schema);
    FileOutputStream out=null;try{CollectionRules.need(!destroyed);out=store.startWrite();out.write(raw);store.finishWrite(out);out=null;}catch(Exception e){if(out!=null)store.failWrite(out);throw e;}
    try(InputStream in=store.openRead()){CollectionRules.need(Arrays.equals(raw,read(in,2000000)));}count=next.size();
   }ui(()->{for(EditText e:fields)e.setText("");status.setText("Wpis zapisany i odczytany kontrolnie. Liczba zapisanych wpisów: "+count);});
  });
 }
 void query(){
  if(busy)return;clear();long rev=revision;Map<String,String> p=new HashMap<>();int j=0;for(CollectionRules.Field f:spec.params.values())p.put(f.id,parameters.get(j++).getText().toString());
  job(()->{List<List<String>> old;synchronized(STORE_LOCK){old=rows();}List<CollectionRules.Result> out=CollectionRules.run(spec,old,p);ui(()->{if(rev!=revision)return;current=out;for(CollectionRules.Result r:out){text(results,r.label+":\n"+r.preview);if(r.export!=null){Button b=button(results,"Zapisz "+r.label+" ("+r.format.toUpperCase(Locale.ROOT)+")",()->choose(r));b.setEnabled(!busy);}}status.setText("Widoki obliczone z "+old.size()+" zapisanych wpisów.");});});
 }
 void choose(CollectionRules.Result r){if(busy||!current.contains(r)||r.export==null)return;pending=r;pendingRev=revision;Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("csv".equals(r.format)?"text/csv":"text/plain");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_TITLE,"Bob-wynik."+r.format);startActivityForResult(i,1);}
 static boolean canonicalPrimary(String id){if(id==null||!id.startsWith("primary:")||id.length()>1024||id.indexOf('\\')>=0||id.indexOf(0)>=0)return false;for(String p:id.substring(8).split("/",-1))if(p.isEmpty()||p.equals(".")||p.equals("..")||p.contains(":"))return false;return true;}
 boolean emptyNew(Uri u,String format)throws Exception{
  if(u==null||!"content".equals(u.getScheme())||!"com.android.externalstorage.documents".equals(u.getAuthority())||!DocumentsContract.isDocumentUri(this,u)||!canonicalPrimary(DocumentsContract.getDocumentId(u)))return false;
  try(Cursor c=getContentResolver().query(u,new String[]{DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_SIZE},null,null,null)){return c!=null&&c.moveToFirst()&&!c.isNull(1)&&c.getLong(1)==0&&c.getString(0)!=null&&c.getString(0).toLowerCase(Locale.ROOT).endsWith("."+format);}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);if(request!=1)return;CollectionRules.Result r=pending;long rev=pendingRev;pending=null;if(result!=RESULT_OK||data==null||r==null||rev!=revision||!current.contains(r)||busy)return;Uri u=data.getData();byte[] raw=r.export.clone();
  job(()->{CollectionRules.need(!destroyed&&emptyNew(u,r.format)&&!destroyed);try(OutputStream out=getContentResolver().openOutputStream(u,"wt")){CollectionRules.need(out!=null);out.write(raw);}try(InputStream in=getContentResolver().openInputStream(u)){CollectionRules.need(Arrays.equals(raw,read(in,4000000)));}ui(()->status.setText("Nowy lokalny plik zapisany i odczytany kontrolnie."));});
 }
 @Override protected void onDestroy(){destroyed=true;worker.shutdownNow();super.onDestroy();}
}
