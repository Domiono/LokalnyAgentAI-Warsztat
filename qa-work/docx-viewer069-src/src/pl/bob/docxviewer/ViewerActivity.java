package pl.bob.docxviewer;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.widget.*;
import android.view.ViewGroup;
import java.io.*;
import java.util.concurrent.*;
public final class ViewerActivity extends Activity {
 private final ExecutorService worker=Executors.newSingleThreadExecutor();
 private TextView body,status;private Button open;private volatile boolean destroyed=false;
 protected void onCreate(Bundle b){
  super.onCreate(b);LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setPadding(20,20,20,20);
  open=new Button(this);open.setText("Otwórz dokument DOCX");root.addView(open);
  status=new TextView(this);status.setText("Odczyt lokalny tekstu i akapitów. Bez edycji, obrazów i dokładnego układu stron.");root.addView(status);
  ScrollView scroll=new ScrollView(this);body=new TextView(this);body.setTextIsSelectable(true);body.setTextSize(18);scroll.addView(body);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
  open.setOnClickListener(v->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("application/vnd.openxmlformats-officedocument.wordprocessingml.document");i.addCategory(Intent.CATEGORY_OPENABLE);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivityForResult(i,1);});
 }
 protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);if(request!=1||result!=RESULT_OK||data==null||data.getData()==null)return;
  Uri uri=data.getData();if(!"content".equals(uri.getScheme()))return;
  open.setEnabled(false);body.setText("");status.setText("Odczytuję lokalnie…");
  worker.submit(()->{File tmp=null;String text=null;try{
   tmp=File.createTempFile("docx-",".tmp",getCacheDir());
   try(InputStream in=getContentResolver().openInputStream(uri);OutputStream out=new FileOutputStream(tmp)){if(in==null)throw new IOException();DocxReader.copy(in,out);}
   text=DocxReader.extract(tmp);
  }catch(Exception ignored){}finally{if(tmp!=null)tmp.delete();}
  final String output=text;runOnUiThread(()->{if(destroyed)return;status.setText(output==null?"Nie udało się otworzyć: plik uszkodzony, nieobsługiwany lub przekracza limit.":"DOCX odczytany lokalnie. Układ stron i obrazy nie są odwzorowane.");body.setText(output==null?"":output);open.setEnabled(true);});
  });
 }
 protected void onDestroy(){destroyed=true;worker.shutdownNow();super.onDestroy();}
}
