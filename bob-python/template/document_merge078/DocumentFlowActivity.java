package pl.localagent.ai;
import android.app.Activity;import android.os.Bundle;import android.content.*;import android.database.Cursor;import android.net.Uri;import android.provider.DocumentsContract;import android.widget.*;
import java.util.*;import java.io.*;import java.util.concurrent.*;import org.json.*;
import pl.bob.docxviewer.DocxReader;
/** No internet, no persistent picker grants, no model code, no automatic export. */
public final class DocumentFlowActivity extends Activity{
 private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private DocumentFlow.Spec spec;private LinearLayout root,results;private TextView status;private Button run;private final Map<String,Uri> selected=new LinkedHashMap<>();
 private final List<Button> selectors=new ArrayList<>();private List<DocumentFlow.Result> current=Collections.emptyList();private boolean busy=false;private volatile boolean destroyed=false;private long revision=0;
 private int pendingExport=-1;private long exportRevision=-1;
 private static final Set<String> LOCAL=new HashSet<>(Arrays.asList("com.android.externalstorage.documents","com.android.providers.downloads.documents"));
 private static boolean local(Uri u){return u!=null&&"content".equals(u.getScheme())&&LOCAL.contains(u.getAuthority());}
 private static String asset(InputStream in)throws Exception{ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] buf=new byte[2048];int n;while((n=in.read(buf))!=-1){if(n==0)continue;DocumentFlow.need(n<=8192-b.size());b.write(buf,0,n);}return b.toString("UTF-8");}
 @Override public void onCreate(Bundle b){
  super.onCreate(b);root=new LinearLayout(this);root.setOrientation(1);root.setPadding(20,20,20,20);setContentView(root);status=new TextView(this);root.addView(status);
  try(InputStream in=getAssets().open("goal.json")){spec=DocumentFlow.compile(new JSONObject(asset(in)));}
  catch(Exception e){status.setText("Niepotwierdzony program.");return;}
  setTitle(spec.graph.optString("title"));status.setText(spec.graph.optString("title")+" — lokalne łączenie dwóch CSV. Wybierz dwa różne pliki z Pamięci wewnętrznej.");
  for(int j=0;j<spec.inputs.size();j++){
   final int index=j;JSONObject f=spec.inputs.get(j);Button pick=new Button(this);pick.setText("Wybierz: "+f.optString("label"));pick.setOnClickListener(v->choose(index));root.addView(pick);selectors.add(pick);
  }
  run=new Button(this);run.setText("Przetwórz");run.setOnClickListener(v->process());root.addView(run);
  ScrollView scroll=new ScrollView(this);results=new LinearLayout(this);results.setOrientation(1);scroll.addView(results);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));refresh();
 }
 private void refresh(){if(run==null)return;run.setEnabled(!busy&&selected.size()==spec.inputs.size());for(Button s:selectors)s.setEnabled(!busy);for(int i=0;i<results.getChildCount();i++)if(results.getChildAt(i) instanceof Button)results.getChildAt(i).setEnabled(!busy);}
 private void clear(){revision++;current=Collections.emptyList();pendingExport=-1;exportRevision=-1;results.removeAllViews();}
 private void choose(int i){
  if(busy)return;
  String fmt=spec.inputs.get(i).optString("format");
  Intent request=new Intent(Intent.ACTION_OPEN_DOCUMENT);
  // Android's local provider historically labels CSV text/comma-separated-values.
  // Multiple precise MIME types require */* plus EXTRA_MIME_TYPES; neither a
  // general file-selector fallback nor new grants are introduced.
  if("csv".equals(fmt)){request.setType("*/*");request.putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"text/csv","text/comma-separated-values"});}
  else request.setType("docx".equals(fmt)?"application/vnd.openxmlformats-officedocument.wordprocessingml.document":"text/plain");
  request.addCategory(Intent.CATEGORY_OPENABLE);request.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivityForResult(request,100+i);
 }
 private String selectedInput(JSONObject f,Map<String,Uri> files)throws Exception{
  Uri u=files.get(f.getString("id"));DocumentFlow.need(local(u));
  if(!"docx".equals(f.getString("format")))try(InputStream in=getContentResolver().openInputStream(u)){return DocumentFlow.decode(in);}
  File tmp=null;try{
   tmp=File.createTempFile("document-flow-",".tmp",getCacheDir());
   try(InputStream in=getContentResolver().openInputStream(u);OutputStream out=new FileOutputStream(tmp)){DocumentFlow.need(in!=null);DocxReader.copy(in,out);}
   return DocxReader.extract(tmp);
  }finally{if(tmp!=null&&!tmp.delete())throw new IOException("Nie potwierdzono usunięcia kopii tymczasowej.");}
 }
 private void process(){
  if(busy||selected.size()!=spec.inputs.size())return;
  // Both sources must be independently identifiable local primary documents.
  // Never claim two independent files from an aliased downloads provider.
  Set<String> ids=new HashSet<>();
  for(Uri in:selected.values())if(!"com.android.externalstorage.documents".equals(in.getAuthority())||!DocumentsContract.isDocumentUri(this,in)||!canonicalPrimary(DocumentsContract.getDocumentId(in))||!ids.add(DocumentsContract.getDocumentId(in).toLowerCase(Locale.ROOT))){clear();status.setText("Wybierz dwa różne pliki CSV z Pamięci wewnętrznej.");refresh();return;}
  clear();busy=true;refresh();status.setText("Przetwarzam lokalnie…");final long rev=revision;final Map<String,Uri> files=new LinkedHashMap<>(selected);
  worker.submit(()->{List<DocumentFlow.Result> out=null;try{out=DocumentFlow.run(spec,f->selectedInput(f,files));}catch(Exception ignored){}
   final List<DocumentFlow.Result> done=out;runOnUiThread(()->{if(destroyed)return;busy=false;if(rev!=revision){refresh();return;}
    current=done==null?Collections.emptyList():done;status.setText(done==null?"Nie potwierdziłem danych lub formatu: sprawdź kolumny, niepuste unikalne klucze i identyczny zestaw kluczy w obu plikach.":"Wyniki przetworzone lokalnie. Eksport CSV neutralizuje komórki formuł apostrofem.");render();refresh();
   });
  });
 }
 private void render(){
  results.removeAllViews();for(int j=0;j<current.size();j++){
   int index=j;DocumentFlow.Result r=current.get(j);TextView title=new TextView(this);title.setText(r.label);title.setTextSize(20);results.addView(title);
   TextView body=new TextView(this);body.setTextIsSelectable(true);body.setText(r.preview);results.addView(body);
   if(r.output!=null){Button x=new Button(this);x.setText("Zapisz "+r.label+" ("+r.format.toUpperCase(Locale.ROOT)+")");x.setOnClickListener(v->export(index));results.addView(x);}
  }
 }
 private void export(int index){
  if(busy||index<0||index>=current.size()||current.get(index).output==null)return;
  for(Uri in:selected.values())if(!"com.android.externalstorage.documents".equals(in.getAuthority())||!DocumentsContract.isDocumentUri(this,in)||!canonicalPrimary(DocumentsContract.getDocumentId(in))){status.setText("Zapis wymaga wejść z Pamięci wewnętrznej. Odczyt Pobrane działa bez zapisu.");return;}
  DocumentFlow.Result r=current.get(index);pendingExport=index;exportRevision=revision;
  Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("csv".equals(r.format)?"text/csv":"text/plain");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_TITLE,"Bob-wynik."+r.format);
  startActivityForResult(i,200);
 }
 private static boolean canonicalPrimary(String id){
  if(id==null||!id.startsWith("primary:")||id.length()>1024||id.indexOf('\\')>=0||id.indexOf(0)>=0)return false;
  String tail=id.substring(8);for(String part:tail.split("/",-1))if(part.isEmpty()||part.equals(".")||part.equals("..")||part.contains(":"))return false;
  return true;
 }
 private boolean emptyNew(Uri u,Set<Uri> inputs,String format)throws Exception{
  if(!local(u)||inputs.contains(u)||!"com.android.externalstorage.documents".equals(u.getAuthority())||!DocumentsContract.isDocumentUri(this,u))return false;
  // Conservative first profile: only primary local external storage documents,
  // same provider and distinct canonical document IDs. Download-provider read
  // is supported but never export with a potentially aliased source provider.
  String dest=DocumentsContract.getDocumentId(u);
  if(!canonicalPrimary(dest))return false;
  for(Uri in:inputs){
   if(!u.getAuthority().equals(in.getAuthority())||!DocumentsContract.isDocumentUri(this,in))return false;
   String id=DocumentsContract.getDocumentId(in);if(!canonicalPrimary(id)||id.equalsIgnoreCase(dest))return false;
   try(Cursor c=getContentResolver().query(in,new String[]{DocumentsContract.Document.COLUMN_SIZE},null,null,null)){if(c==null||!c.moveToFirst()||c.isNull(0)||c.getLong(0)<=0)return false;}
  }
  try(Cursor c=getContentResolver().query(u,new String[]{DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_SIZE},null,null,null)){
   return c!=null&&c.moveToFirst()&&!c.isNull(1)&&c.getLong(1)==0&&c.getString(0)!=null&&c.getString(0).toLowerCase(Locale.ROOT).endsWith("."+format);
  }
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);if(spec==null)return;
  if(request>=100&&request<100+spec.inputs.size()){
   if(result!=RESULT_OK||data==null||busy)return;Uri u=data.getData();if(!local(u)){status.setText("Wybierz plik z lokalnego urządzenia.");return;}
   int i=request-100;clear();selected.put(spec.inputs.get(i).optString("id"),u);selectors.get(i).setText("Wybrano: "+spec.inputs.get(i).optString("label"));status.setText("Plik wybrany. Uruchom przetwarzanie.");refresh();return;
  }
  if(request!=200)return;
  int index=pendingExport;long rev=exportRevision;pendingExport=-1;exportRevision=-1;
  if(result!=RESULT_OK||data==null||busy||rev!=revision||index<0||index>=current.size())return;
  Uri u=data.getData();DocumentFlow.Result r=current.get(index);byte[] raw=r.output==null?null:r.output.clone();if(raw==null)return;
  Set<Uri> sources=new HashSet<>(selected.values());busy=true;refresh();
  worker.submit(()->{
   boolean ok=false;
   try{DocumentFlow.need(!destroyed&&emptyNew(u,sources,r.format)&&!destroyed);
    // Existing local DocumentsUI new-empty destination policy; no source URI
    // receives a write grant. Verify full saved bytes before reporting.
    try(OutputStream out=getContentResolver().openOutputStream(u,"wt")){DocumentFlow.need(out!=null);out.write(raw);}
    try(InputStream in=getContentResolver().openInputStream(u)){DocumentFlow.need(in!=null);byte[] b=new byte[8192];int n,pos=0;
     while((n=in.read(b))!=-1){DocumentFlow.need(n<=raw.length-pos);for(int i=0;i<n;i++)DocumentFlow.need(raw[pos+i]==b[i]);pos+=n;}ok=pos==raw.length;}
   }catch(Exception ignored){}
   final boolean saved=ok;runOnUiThread(()->{if(destroyed)return;busy=false;status.setText(saved?"Nowy lokalny plik zapisany i odczytany kontrolnie.":"Nie potwierdziłem zapisu nowego pustego pliku.");refresh();});
  });
 }
 @Override protected void onDestroy(){destroyed=true;worker.shutdownNow();current=Collections.emptyList();selected.clear();super.onDestroy();}
}
